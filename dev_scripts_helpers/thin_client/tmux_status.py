#!/usr/bin/env python

"""
Print the program running in every tmux pane and its state.

The program (e.g., `claude code`, `pytest`, `vim`) is found from the processes
attached to the pane's TTY. The state is inferred from the program and from the
last lines shown in the pane:
- `running` (blue): the program is working
- `blocked` (red): the program waits for the user to continue its task
- `done` (green): Claude Code completed the previous prompt
- `-`: there is no state, e.g., for an idle shell or an editor

By default the tmux windows are renamed to match their program (e.g., `cc` for
Claude Code). A window with only idle shells keeps its name, unless the name
refers to a program that is not running anymore.

# Usage Example

- List the panes of the current tmux session and rename its windows:
> tmux_status.py

- List the panes of a specific tmux session:
> tmux_status.py --session notes1

- List the panes of all the tmux sessions:
> tmux_status.py --all_sessions

- List the panes without renaming the windows:
> tmux_status.py --no_update

- Show which windows would be renamed:
> tmux_status.py --dry_run

Import as:

import dev_scripts_helpers.thin_client.tmux_status as dsthctmst
"""

import argparse
import logging
import os
import re
import shlex
import sys
from typing import Dict, List, NamedTuple, Tuple

import helpers.hdbg as hdbg
import helpers.hparser as hparser
import helpers.hprint as hprint
import helpers.hsystem as hsystem

_LOG = logging.getLogger(__name__)

# #############################################################################
# Constants
# #############################################################################

_SHELLS = {"bash", "zsh", "sh", "fish", "csh", "tcsh", "ksh"}

_EDITORS = {"vi", "vim", "nvim", "emacs", "nano"}

_PAGERS = {"less", "more", "man"}

_PYTESTS = {"pytest", "py.test"}

# Programs that can run `pytest` in a container, where `ps` can't see it.
_PYTEST_WRAPPERS = {"docker", "docker-compose", "i", "invoke"}

# Window names referring to a program, which are stale for an idle window.
# `*CC*` is the name set by the `cc` script.
_PROGRAM_WINDOW_NAMES = {"cc", "*CC*", "pytest"} | _EDITORS

# Last line of a pane showing that a program is blocked on the user.
_PROMPT_RE = re.compile(
    r"""
    (
        \(Pdb\+*\)                  # `pdb` and `pdb++` debuggers.
      | ipdb>                       # `ipdb` debugger.
      | >>>                         # Python REPL.
      | In\ \[\d+\]:                # IPython REPL.
      | [\[(][yY](es)?/[nN]o?[\])]\??  # Yes / no question.
      | [Pp]assword[^:]*:           # Password request.
      | [Pp]ress\ .*\ to\ continue.*  # Pause.
      | (^|\s)[$\#>]                # Shell-like prompt.
    )
    \s*$
    """,
    re.VERBOSE,
)

# #############################################################################
# Data types
# #############################################################################


class _Process(NamedTuple):
    pid: int
    pgid: int
    stat: str
    args: str


class _Pane(NamedTuple):
    pane_id: str
    session: str
    window_index: str
    pane_index: str
    window_name: str
    pane_pid: int
    tty: str
    is_dead: bool
    title: str


class _PaneStatus(NamedTuple):
    program: str
    state: str
    detail: str


# #############################################################################
# Query `tmux` and `ps`
# #############################################################################


def _get_current_session() -> str:
    """
    Get the name of the tmux session running this script.

    :return: session name, e.g., `notes1`
    """
    hdbg.dassert_in(
        "TMUX",
        os.environ,
        "Outside tmux use `--session` or `--all_sessions`",
    )
    # Target the pane of this script, since another client can be active.
    pane_id = os.environ.get("TMUX_PANE", "")
    target = f"-t '{pane_id}'" if pane_id else ""
    cmd = f"tmux display-message -p {target} '#{{session_name}}'"
    _, session = hsystem.system_to_string(cmd)
    session = session.strip()
    _LOG.debug("return=%s", session)
    return session


def _get_panes() -> List[_Pane]:
    """
    Get all the panes of all the tmux sessions.

    :return: list of panes, in the order reported by tmux
    """
    separator = "<|>"
    fields = [
        "pane_id",
        "session_name",
        "window_index",
        "pane_index",
        "window_name",
        "pane_pid",
        "pane_tty",
        "pane_dead",
        # The title is last since it is free text.
        "pane_title",
    ]
    fmt = separator.join(f"#{{{field}}}" for field in fields)
    cmd = f"tmux list-panes -a -F '{fmt}'"
    _, output = hsystem.system_to_string(cmd)
    panes = []
    for line in output.splitlines():
        values = line.split(separator, len(fields) - 1)
        hdbg.dassert_eq(len(values), len(fields), "Invalid line: '%s'", line)
        pane = _Pane(
            pane_id=values[0],
            session=values[1],
            window_index=values[2],
            pane_index=values[3],
            window_name=values[4],
            pane_pid=int(values[5]),
            tty=values[6],
            is_dead=values[7] == "1",
            title=values[8],
        )
        panes.append(pane)
    return panes


def _get_processes_by_tty() -> Dict[str, List[_Process]]:
    """
    Get all the processes of the system, grouped by TTY.

    :return: map from TTY name (e.g., `ttys001`, `pts/1`) to its processes
    """
    # `-ww` avoids truncating the command lines.
    cmd = "ps -A -ww -o tty=,pid=,pgid=,stat=,args="
    _, output = hsystem.system_to_string(cmd)
    processes: Dict[str, List[_Process]] = {}
    for line in output.splitlines():
        values = line.split(None, 4)
        if len(values) < 5:
            continue
        tty, pid, pgid, stat, args = values
        process = _Process(int(pid), int(pgid), stat, args)
        processes.setdefault(tty, []).append(process)
    return processes


def _capture_pane(pane_id: str) -> List[str]:
    """
    Get the lines visible in a pane.

    :param pane_id: tmux pane id, e.g., `%12`
    :return: lines, from top to bottom, including the empty ones
    """
    cmd = f"tmux capture-pane -p -t '{pane_id}'"
    _, output = hsystem.system_to_string(cmd)
    lines = [line.rstrip() for line in output.splitlines()]
    return lines


# #############################################################################
# Classify program and state
# #############################################################################


def _get_program_name(args: str) -> str:
    """
    Get a short program name from a command line.

    For interpreters the name of the script or module is returned, e.g.,
    - `/bin/bash -e /a/b/cc` -> `cc`
    - `python -m pytest test.py` -> `pytest`
    - `-bash` -> `bash`

    :param args: command line of a process
    :return: program name
    """
    tokens = args.split()
    hdbg.dassert_lt(0, len(tokens), "Empty command line")
    # A login shell is reported with a leading `-`.
    name = os.path.basename(tokens[0].lstrip("-"))
    is_interpreter = re.match(
        r"^([Pp]ython[\d.]*|node|uv|env|bash|sh|zsh)$", name
    )
    if is_interpreter:
        rest = tokens[1:]
        for idx, token in enumerate(rest):
            if token == "-c":
                # Inline code: there is no script name to report.
                break
            if token == "-m" and idx + 1 < len(rest):
                name = rest[idx + 1]
                break
            if token.startswith("-") or (name == "uv" and token == "run"):
                continue
            name = os.path.basename(token)
            break
    return name


def _is_claude_menu_open(lines: List[str]) -> bool:
    """
    Check whether Claude Code shows options for the user to choose from.

    This is the case for a question or a permission request, e.g.,
    ```
    │ Create the task?
    ❯ 1. Apply
      2. Skip
    ```

    :param lines: non-empty lines visible in the pane
    :return: True if a menu is open
    """
    footer = "\n".join(lines[-5:])
    has_footer = bool(
        re.search(r"Enter to (select|confirm)|Esc to cancel", footer)
    )
    # The footer can be out of sight, so look for the selected option too.
    selected = [
        idx
        for idx, line in enumerate(lines)
        if re.match(r"❯ \d+\. ", line.strip())
    ]
    has_options = False
    if selected:
        below = lines[selected[-1] + 1 :]
        # An open menu replaces the input box, so neither its prompt nor its
        # status bar can be below the selected option.
        input_box_re = re.compile(r"^❯|-- INSERT --|shift\+tab|\? for shortcuts")
        has_options = any(
            re.match(r"\s+\d+\. ", line) for line in below
        ) and not any(map(input_box_re.search, below))
        # The last option can be the selected one.
        has_options |= "Chat about this" in lines[selected[-1]]
    return has_footer or has_options


def _get_claude_question(lines: List[str], default: str) -> str:
    """
    Get the question asked by an open menu of Claude Code.

    :param lines: non-empty lines visible in the pane
    :param default: value to return if no question is found
    :return: question text
    """
    # The question is typically in a box with a left border, wrapped on several
    # lines.
    boxed = [line.lstrip("│ ") for line in lines[-30:] if line.startswith("│")]
    questions = [line.strip(" │") for line in lines[-30:] if line.endswith("?")]
    if boxed:
        question = " ".join(boxed)
    elif questions:
        question = questions[-1]
    else:
        question = default
    return question


def _is_claude_blocked(screen: List[str]) -> bool:
    """
    Check whether the last turn of Claude Code needs the user to continue.

    This happens when the turn was interrupted, or when the last paragraph of
    the reply asks a question.

    :param screen: lines visible in the pane, including the empty ones
    :return: True if Claude Code waits for the user to continue its task
    """
    # E.g., `✻ Brewed for 54s · done 8:55 AM` closes a reply.
    ends = [
        idx for idx, line in enumerate(screen) if re.match(r"✻ \S+ for \d", line)
    ]
    end = ends[-1] if ends else -1
    is_interrupted = any(
        re.search(r"⎿\s+Interrupted", line) for line in screen[end + 1 :]
    )
    # Walk back over the last paragraph of the reply.
    paragraph: List[str] = []
    for line in reversed(screen[: max(end, 0)]):
        if line:
            paragraph.append(line)
        elif paragraph:
            break
    is_asking = any(re.search(r"\?(\s|$)", line) for line in paragraph)
    return is_interrupted or is_asking


def _classify_claude(screen: List[str], title: str) -> _PaneStatus:
    """
    Infer the state of a pane running Claude Code.

    :param screen: lines visible in the pane, including the empty ones
    :param title: pane title, which Claude Code sets to the task name
    :return: status of the pane
    """
    lines = [line for line in screen if line]
    # Drop the status glyph in front of the task name.
    task = re.sub(r"^[^\w/]+", "", title)
    detail = task
    footer = "\n".join(lines[-5:])
    # E.g., `· Bootstrapping… (11s · ↓ 1.6k tokens)`.
    spinner_re = re.compile(r"^[·✢✣✳✶✻✽∗*+] \S.*…( \(.*)?$")
    is_spinning = any(spinner_re.match(line) for line in lines[-30:])
    if _is_claude_menu_open(lines):
        # Report the question of the menu.
        detail = _get_claude_question(lines, task)
        state = "blocked"
    elif is_spinning or "esc to interrupt" in footer:
        state = "running"
    elif _is_claude_blocked(screen):
        state = "blocked"
    else:
        state = "done"
    status = _PaneStatus("claude code", state, detail)
    return status


def _classify_empty(lines: List[str], processes: List[_Process]) -> _PaneStatus:
    """
    Describe a pane with only an idle shell in the foreground.

    :param lines: non-empty lines visible in the pane
    :param processes: processes attached to the pane's TTY
    :return: status of the pane, reporting suspended jobs and last failure
    """
    details = []
    # A job is suspended when the leader of its process group is stopped.
    suspended = [
        _get_program_name(process.args)
        for process in processes
        if process.stat.startswith("T") and process.pid == process.pgid
    ]
    if suspended:
        details.append("suspended: " + ", ".join(suspended))
    # Some shell prompts show the exit code of a failed command.
    match = re.search(r"RC: (\d+)", "\n".join(lines[-2:]))
    if match:
        details.append(f"last command RC={match.group(1)}")
    status = _PaneStatus("-", "-", "; ".join(details))
    return status


def _classify_pane(
    pane: _Pane, processes: List[_Process], screen: List[str]
) -> _PaneStatus:
    """
    Infer program and state of a pane.

    :param pane: pane to classify
    :param processes: processes attached to the pane's TTY
    :param screen: lines visible in the pane, including the empty ones
    :return: status of the pane
    """
    _LOG.debug(hprint.to_str("pane processes"))
    if pane.is_dead:
        return _PaneStatus("-", "dead", "")
    lines = [line for line in screen if line]
    # Keep the foreground processes, besides the idle shell of the pane.
    foreground = [
        (process, _get_program_name(process.args))
        for process in processes
        if "+" in process.stat
    ]
    foreground = [
        (process, name)
        for process, name in foreground
        if not (process.pid == pane.pane_pid and name in _SHELLS)
    ]
    if not foreground:
        return _classify_empty(lines, processes)
    names = [name for _, name in foreground]
    last_line = lines[-1] if lines else ""
    is_at_prompt = bool(_PROMPT_RE.search(last_line))
    state = "blocked" if is_at_prompt else "running"
    # Check the programs from the most to the least informative, since a pane
    # typically runs a chain of processes (e.g., wrapper script and program).
    if "claude" in names:
        status = _classify_claude(screen, pane.title)
    elif _PYTESTS.intersection(names):
        args = next(p.args for p, n in foreground if n in _PYTESTS)
        status = _PaneStatus("pytest", state, args)
    elif _EDITORS.intersection(names):
        process, name = next(x for x in foreground if x[1] in _EDITORS)
        files = [t for t in process.args.split()[1:] if not t.startswith("-")]
        detail = " ".join(os.path.basename(f) for f in files)
        status = _PaneStatus(name, "-", detail)
    elif _PAGERS.intersection(names):
        name = next(name for name in names if name in _PAGERS)
        status = _PaneStatus(name, "blocked", "")
    else:
        # Report the leader of the foreground process group.
        leaders = [n for p, n in foreground if p.pid == p.pgid]
        name = leaders[0] if leaders else names[0]
        # Rely on the output to recognize `pytest` run through a wrapper.
        pytest_re = re.compile(r"test session starts|::\S+.* (PASSED|FAILED)")
        if name in _PYTEST_WRAPPERS and any(map(pytest_re.search, lines)):
            name = f"pytest (via {name})"
        status = _PaneStatus(name, state, last_line.strip())
    _LOG.debug("return=%s", status)
    return status


# #############################################################################
# Window names
# #############################################################################


def _get_window_name(window_name: str, programs: List[str]) -> str:
    """
    Compute the name of a window from the programs running in its panes.

    :param window_name: current name of the window
    :param programs: program of each pane of the window, `-` for an idle pane
    :return: new name of the window, e.g., `cc` for Claude Code
    """
    running = [program for program in programs if program != "-"]
    if not running:
        # Keep a name chosen by the user, but drop a stale program name.
        name = "" if window_name in _PROGRAM_WINDOW_NAMES else window_name
    elif running[0] == "claude code":
        name = "cc"
    elif running[0].startswith("pytest"):
        name = "pytest"
    else:
        name = running[0]
    return name


def _update_window_names(
    pane_statuses: List[Tuple[_Pane, _PaneStatus]], *, dry_run: bool
) -> List[Tuple[_Pane, _PaneStatus]]:
    """
    Rename the tmux windows to match the programs running in them.

    :param pane_statuses: panes with their status
    :param dry_run: if True, only show what would be done without doing it
    :return: panes with the up-to-date window names, with their status
    """
    # A window can have several panes.
    windows: Dict[Tuple[str, str], List[Tuple[_Pane, _PaneStatus]]] = {}
    for pane, status in pane_statuses:
        key = (pane.session, pane.window_index)
        windows.setdefault(key, []).append((pane, status))
    updated = []
    for (session, window_index), window in windows.items():
        pane = window[0][0]
        old_name = pane.window_name
        new_name = _get_window_name(
            old_name, [status.program for _, status in window]
        )
        if new_name != old_name:
            target = f"{session}:{window_index}"
            if dry_run:
                _LOG.warning(
                    "[DRY_RUN] Would rename window '%s' from '%s' to '%s'",
                    target,
                    old_name,
                    new_name,
                )
                new_name = old_name
            else:
                _LOG.debug(
                    "Renaming window '%s' from '%s' to '%s'",
                    target,
                    old_name,
                    new_name,
                )
                # The pane id identifies its window without ambiguity.
                cmd = (
                    f"tmux rename-window -t '{pane.pane_id}' "
                    f"-- {shlex.quote(new_name)}"
                )
                hsystem.system(cmd)
        updated.extend(
            (pane._replace(window_name=new_name), status)
            for pane, status in window
        )
    return updated


# #############################################################################
# Report
# #############################################################################


def _get_pane_statuses(
    session: str, *, all_sessions: bool
) -> List[Tuple[_Pane, _PaneStatus]]:
    """
    Get the status of the panes of one or all the tmux sessions.

    :param session: session to list, or empty string for the current one
    :param all_sessions: if True, list the panes of all the sessions
    :return: panes with their status
    """
    panes = _get_panes()
    if not all_sessions:
        session = session or _get_current_session()
        sessions = sorted({pane.session for pane in panes})
        hdbg.dassert_in(session, sessions, "Unknown tmux session")
        panes = [pane for pane in panes if pane.session == session]
    processes_by_tty = _get_processes_by_tty()
    # Ignore this script, so that its own pane is not reported as busy.
    own_pgid = os.getpgrp()
    pane_statuses = []
    for pane in panes:
        tty = pane.tty.replace("/dev/", "", 1)
        processes = [
            process
            for process in processes_by_tty.get(tty, [])
            if process.pgid != own_pgid
        ]
        status = _classify_pane(pane, processes, _capture_pane(pane.pane_id))
        pane_statuses.append((pane, status))
    return pane_statuses


def _format_table(rows: List[Tuple[str, ...]], *, use_color: bool) -> str:
    """
    Format rows as a table with left-aligned columns.

    :param rows: rows of cells, including the header
    :param use_color: if True, color the cells storing a state
    :return: table, one row per line
    """
    state_colors = {"running": "blue", "blocked": "red", "done": "green"}
    widths = [max(len(cell) for cell in column) for column in zip(*rows)]
    state_idx = rows[0].index("STATE")
    lines = []
    for row in rows:
        cells = [cell.ljust(width) for cell, width in zip(row, widths)]
        state = row[state_idx]
        if use_color and state in state_colors:
            # Color after padding, since color codes would break the widths.
            cells[state_idx] = hprint.color_highlight(
                cells[state_idx], state_colors[state]
            )
        lines.append("  ".join(cells).rstrip())
    return "\n".join(lines)


def _format_report(
    pane_statuses: List[Tuple[_Pane, _PaneStatus]],
    *,
    max_detail_len: int,
    use_color: bool,
) -> str:
    """
    Build the table describing the panes.

    :param pane_statuses: panes with their status
    :param max_detail_len: maximum number of characters of the detail column
    :param use_color: if True, color the states
    :return: table describing the panes
    """
    rows: List[Tuple[str, ...]] = [
        ("PANE", "WINDOW", "PROGRAM", "STATE", "DETAIL")
    ]
    for pane, status in pane_statuses:
        detail = status.detail
        if len(detail) > max_detail_len:
            detail = detail[: max_detail_len - 3] + "..."
        target = f"{pane.session}:{pane.window_index}.{pane.pane_index}"
        rows.append(
            (target, pane.window_name, status.program, status.state, detail)
        )
    return _format_table(rows, use_color=use_color)


# #############################################################################
# CLI
# #############################################################################


def _parse() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=hparser.CustomHelpFormatter,
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "-s",
        "--session",
        action="store",
        default="",
        help="tmux session to list (empty means the current one)",
    )
    group.add_argument(
        "-a",
        "--all_sessions",
        action="store_true",
        help="List the panes of all the tmux sessions",
    )
    hparser.add_bool_arg(
        parser,
        "update",
        default_value=True,
        help_="Rename the windows to match their programs",
    )
    parser.add_argument(
        "--dry_run",
        action="store_true",
        help="Show what would be done without actually doing it",
    )
    parser.add_argument(
        "--max_detail_len",
        type=int,
        default=60,
        help="Maximum number of characters of the detail column",
    )
    hparser.add_verbosity_arg(parser)
    return parser


def _main(parser: argparse.ArgumentParser) -> None:
    args = parser.parse_args()
    hdbg.init_logger(verbosity=args.log_level, use_exec_path=True)
    pane_statuses = _get_pane_statuses(
        args.session, all_sessions=args.all_sessions
    )
    if args.update:
        pane_statuses = _update_window_names(pane_statuses, dry_run=args.dry_run)
    report = _format_report(
        pane_statuses,
        max_detail_len=args.max_detail_len,
        # Avoid color codes when the output is redirected.
        use_color=sys.stdout.isatty(),
    )
    # Use `print` since the table is the output of the script.
    print(report)


if __name__ == "__main__":
    _main(_parse())
