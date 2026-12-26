#!/usr/bin/env -S uv run

# /// script
# dependencies = ["iterm2", "tabulate"]
# ///

"""
Print the program running in every tmux pane and its state.

The program (e.g., `claude code`, `pytest`, `vim`) is found from the processes
attached to the pane's TTY. The state is inferred from the program and from the
last lines shown in the pane:
- `running` (blue): the program is working
- `blocked` (red): the program waits for the user to continue its task
- `done` (green): Claude Code completed the previous prompt
- `-`: there is no state, e.g., for an idle shell or an editor

The program of an idle shell is an empty string.

The `RC` column reports the last return code, when it is known:
- for an idle shell, it is read from the prompt, if the prompt shows it (e.g.,
  `RC: 1`)
- for a dead pane, it is the exit status stored by tmux
- otherwise it is `-`, since the code of a command is not visible while another
  program runs in the pane

By default the tmux windows are renamed to match their program (e.g., `vim`).
A window running Claude Code is named after its state: `cc.run`, `cc.blocked`,
or `cc.done`. A window with only idle shells keeps a name chosen by the user,
while the name of a shell or of a program that is not running anymore becomes
empty. The title of each pane is set to the name of its window, except for
Claude Code, which sets the title to the task name.

With `--reset` the session is also cleaned up:
- every window with only idle shells gets an empty name, except the first one of a
  session whose active pane is in a `helpers_root` dir, which is named `helpers`
- `clear` is run in the panes where an interactive shell waits for a command and
  the screen shows more than a prompt, and never in a pane running another program (e.g., `vim`, Claude Code), in copy
  mode, or running this script. Text typed at the prompt is deleted
- the terminal window (e.g., iTerm2) is named after the outermost Git repo of
  the active pane of each session and the first 10 chars of its branch, e.g.,
  `umd_classes1 (master)`. This sets the tmux options `set-titles` and
  `set-titles-string` of the session, so the name is updated only by the next
  reset. A session whose active pane is not in a Git repo is not renamed
- on macOS the iTerm2 tabs attached to the session are also renamed through the
  iTerm2 Python API, which works even when the profile ignores the titles sent
  by programs. The API must be enabled in iTerm2 (Settings > General > Magic >
  Enable Python API), otherwise a warning is reported. The tab title and the
  window title are both set to the name, without the job name (e.g., `(tmux)`)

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

- Reset the window names and clear the idle shells of the current session:
> tmux_status.py --reset

- Show what a reset would do:
> tmux_status.py --reset --dry_run

- Refresh the report every 5 seconds, clearing the screen each time:
> tmux_status.py --daemon

- Refresh every 10 seconds:
> tmux_status.py --daemon --interval 10

- Print a plain report, without the table borders:
> tmux_status.py --no_tabulate

Import as:

import dev_scripts_helpers.thin_client.tmux_status as dsthctmst
"""

import argparse
import asyncio
import logging
import os
import re
import shlex
import sys
from typing import Dict, List, NamedTuple, Set, Tuple

import iterm2
import tabulate

import helpers.hdaemon as hdaemon
import helpers.hdbg as hdbg
import helpers.hgit as hgit
import helpers.hparser as hparser
import helpers.hprint as hprint
import helpers.hsystem as hsystem

_LOG = logging.getLogger(__name__)

# #############################################################################
# Constants
# #############################################################################

_SHELLS = {"bash", "zsh", "sh", "fish", "csh", "tcsh", "ksh"}

# Maximum number of non-empty lines of a screen showing only a shell prompt.
_MAX_PROMPT_LINES = 2

# Maximum number of characters of the branch in the terminal window title.
_MAX_BRANCH_LEN = 10

# Flags that don't stop a shell from being interactive.
_INTERACTIVE_SHELL_FLAGS = {"-i", "-l", "--login"}

_EDITORS = {"vi", "vim", "nvim", "emacs", "nano"}

_PAGERS = {"less", "more", "man"}

_PYTESTS = {"pytest", "py.test"}

# Programs that can run `pytest` in a container, where `ps` can't see it.
_PYTEST_WRAPPERS = {"docker", "docker-compose", "i", "invoke"}

# Window name of Claude Code in each of its states.
_CLAUDE_WINDOW_NAMES = {
    "running": "cc.run",
    "blocked": "cc.blocked",
    "done": "cc.done",
}

# Window names referring to a program, which are stale for an idle window.
# `*CC*` is the name set by the `cc` script.
_PROGRAM_WINDOW_NAMES = (
    {"cc", "*CC*", "pytest"}
    | set(_CLAUDE_WINDOW_NAMES.values())
    | _EDITORS
    | _SHELLS
)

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
    current_path: str = ""
    is_active: bool = True
    is_in_mode: bool = False
    # Exit status of a dead pane, or empty string if unknown.
    dead_status: str = ""
    # True for the panes of the current window of the session.
    is_window_active: bool = True


class _PaneStatus(NamedTuple):
    program: str
    state: str
    detail: str
    # Last return code, or empty string if unknown.
    rc: str = ""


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
        "pane_current_path",
        "pane_active",
        "pane_in_mode",
        "pane_dead_status",
        "window_active",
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
            current_path=values[8],
            is_active=values[9] == "1",
            is_in_mode=values[10] == "1",
            dead_status=values[11],
            is_window_active=values[12] == "1",
            title=values[13],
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


def _get_pane_processes(
    pane: _Pane, processes_by_tty: Dict[str, List[_Process]]
) -> List[_Process]:
    """
    Get the processes attached to a pane, besides the ones of this script.

    :param pane: pane of interest
    :param processes_by_tty: map from TTY name to its processes
    :return: processes of the pane
    """
    tty = pane.tty.replace("/dev/", "", 1)
    # Ignore this script, so that its own pane is not reported as busy.
    own_pgid = os.getpgrp()
    processes = [
        process
        for process in processes_by_tty.get(tty, [])
        if process.pgid != own_pgid
    ]
    return processes


def _capture_pane(pane_id: str) -> List[str]:
    """
    Get the lines visible in a pane.

    :param pane_id: tmux pane id, e.g., `%12`
    :return: lines, from top to bottom, including the empty ones, or no lines
        if the pane doesn't exist anymore
    """
    cmd = f"tmux capture-pane -p -t '{pane_id}'"
    # The pane can be closed after being listed, which must not stop a daemon.
    rc, output = hsystem.system_to_string(cmd, abort_on_error=False)
    lines = [line.rstrip() for line in output.splitlines()] if rc == 0 else []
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


def _is_interactive_shell(args: str) -> bool:
    """
    Check whether a command line is a shell reading commands from the user.

    A shell running a script or inline code is not interactive, e.g.,
    - `-bash` -> True
    - `/bin/bash -e /a/b/cc` -> False

    :param args: command line of a process
    :return: True for an interactive shell
    """
    tokens = args.split()
    name = os.path.basename(tokens[0].lstrip("-"))
    return name in _SHELLS and set(tokens[1:]) <= _INTERACTIVE_SHELL_FLAGS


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
    :return: status of the pane, reporting suspended jobs and last return code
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
    # Some shell prompts show the return code of the last command.
    match = re.search(r"RC: (\d+)", "\n".join(lines[-2:]))
    rc = match.group(1) if match else ""
    status = _PaneStatus("", "-", "; ".join(details), rc)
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
        return _PaneStatus("", "dead", "", pane.dead_status)
    lines = [line for line in screen if line]
    # Keep the foreground processes, besides the idle shells.
    foreground = [
        (process, _get_program_name(process.args))
        for process in processes
        if "+" in process.stat
    ]
    foreground = [
        (process, name)
        for process, name in foreground
        if not (
            _is_interactive_shell(process.args)
            or (process.pid == pane.pane_pid and name in _SHELLS)
        )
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


def _get_window_name(window_name: str, statuses: List[_PaneStatus]) -> str:
    """
    Compute the name of a window from the programs running in its panes.

    :param window_name: current name of the window
    :param statuses: status of each pane of the window, with an empty program
        for an idle pane
    :return: new name of the window, e.g., `cc.done` for Claude Code
    """
    running = [status for status in statuses if status.program]
    if not running:
        # Keep a name chosen by the user, but drop a stale one.
        name = "" if window_name in _PROGRAM_WINDOW_NAMES else window_name
    elif running[0].program == "claude code":
        name = _CLAUDE_WINDOW_NAMES[running[0].state]
    elif running[0].program.startswith("pytest"):
        name = "pytest"
    else:
        name = running[0].program
    return name


def _compute_window_names(
    windows: Dict[Tuple[str, str], List[Tuple[_Pane, _PaneStatus]]],
    *,
    reset: bool = False,
) -> Dict[Tuple[str, str], str]:
    """
    Compute the new name of each window.

    :param windows: map from (session, window index) to the panes of the window
        with their status, ordered by window
    :param reset: if True, drop the name of the idle windows, naming `helpers`
        the first one of each session that is in a `helpers_root` dir
    :return: map from (session, window index) to the new window name
    """
    names = {}
    # Sessions that already have a `helpers` window.
    helpers_sessions = set()
    for key, window in windows.items():
        session = key[0]
        statuses = [status for _, status in window]
        if reset and not any(status.program for status in statuses):
            name = ""
            is_helpers_root = any(
                pane.is_active
                and os.path.basename(pane.current_path) == "helpers_root"
                for pane, _ in window
            )
            if is_helpers_root and session not in helpers_sessions:
                name = "helpers"
                helpers_sessions.add(session)
        else:
            name = _get_window_name(window[0][0].window_name, statuses)
        names[key] = name
    _LOG.debug("return=%s", names)
    return names


def _sync_pane_title(
    pane: _Pane, status: _PaneStatus, window_name: str, *, dry_run: bool = False
) -> _Pane:
    """
    Set the title of a pane to the name of its window.

    :param pane: pane to update
    :param status: status of the pane
    :param window_name: name of the window of the pane
    :param dry_run: if True, only show what would be done without doing it
    :return: pane with the up-to-date title
    """
    # Claude Code sets its title to the task name, which the report shows.
    if status.program == "claude code" or pane.title == window_name:
        return pane
    if dry_run:
        _LOG.warning(
            "[DRY_RUN] Would set the title of pane '%s' from '%s' to '%s'",
            pane.pane_id,
            pane.title,
            window_name,
        )
    else:
        _LOG.debug(
            "Setting the title of pane '%s' to '%s'", pane.pane_id, window_name
        )
        # `tmux` expands formats in the title, so `#` needs to be escaped.
        title = shlex.quote(window_name.replace("#", "##"))
        cmd = f"tmux select-pane -t '{pane.pane_id}' -T {title}"
        hsystem.system(cmd)
        pane = pane._replace(title=window_name)
    return pane


def _update_window_names(
    pane_statuses: List[Tuple[_Pane, _PaneStatus]],
    *,
    reset: bool = False,
    dry_run: bool = False,
) -> List[Tuple[_Pane, _PaneStatus]]:
    """
    Rename the tmux windows to match the programs running in them.

    The pane titles are kept in sync with the window names.

    :param pane_statuses: panes with their status
    :param reset: if True, also reset the name of the idle windows
    :param dry_run: if True, only show what would be done without doing it
    :return: panes with the up-to-date window names and titles, with their
        status
    """
    # A window can have several panes.
    windows: Dict[Tuple[str, str], List[Tuple[_Pane, _PaneStatus]]] = {}
    for pane, status in pane_statuses:
        key = (pane.session, pane.window_index)
        windows.setdefault(key, []).append((pane, status))
    new_names = _compute_window_names(windows, reset=reset)
    updated = []
    for (session, window_index), window in windows.items():
        pane = window[0][0]
        old_name = pane.window_name
        new_name = new_names[(session, window_index)]
        window = [
            (_sync_pane_title(p, status, new_name, dry_run=dry_run), status)
            for p, status in window
        ]
        if new_name != old_name:
            target = f"{session}:{window_index}"
            if dry_run:
                _LOG.warning(
                    "[DRY_RUN] Would rename window '%s': '%s' -> '%s'",
                    target,
                    old_name,
                    new_name,
                )
                new_name = old_name
            else:
                _LOG.info(
                    "Window '%s': '%s' -> '%s'",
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
# Terminal title
# #############################################################################


def _get_terminal_title(dir_name: str) -> str:
    """
    Build the title of the terminal window for a directory.

    The title refers to the outermost repo, e.g., for a dir in the submodule
    `helpers_root` it refers to the repo including it.

    :param dir_name: directory of interest
    :return: repo name and truncated branch, e.g., `umd_classes1 (master)`, or
        empty string if the directory is not in a Git repo
    """
    cmd = f"git -C {shlex.quote(dir_name)} rev-parse --is-inside-work-tree"
    rc, _ = hsystem.system_to_string(cmd, abort_on_error=False)
    title = ""
    if rc == 0:
        root_dir = hgit.find_git_root(dir_name)
        branch = hgit.get_branch_name(root_dir)[:_MAX_BRANCH_LEN]
        title = f"{os.path.basename(root_dir)} ({branch})"
    _LOG.debug("return=%s", title)
    return title


async def _rename_iterm_sessions_async(ttys: Set[str], title: str) -> None:
    """
    Name the iTerm2 tabs and windows showing a set of TTYs.

    :param ttys: TTYs of the iTerm2 sessions to rename, e.g., `/dev/ttys013`
    :param title: new name of the tabs and windows
    """
    connection = await iterm2.Connection.async_create()
    app = await iterm2.async_get_app(connection)
    # The title is an interpolated string, where `\(` starts an expression.
    value = title.replace("\\", "\\\\")
    # Show only the session name in the window title, dropping the job name
    # (e.g., `(tmux)`).
    profile = iterm2.LocalWriteOnlyProfile()
    profile.set_title_components([iterm2.TitleComponents.SESSION_NAME])
    for window in app.terminal_windows:
        for tab in window.tabs:
            for session in tab.sessions:
                tty = await session.async_get_variable("tty")
                if tty not in ttys:
                    continue
                _LOG.debug("Renaming the iTerm2 session on '%s'", tty)
                await session.async_set_name(title)
                await session.async_set_profile_properties(profile)
                # The tab bar shows the title of the tab, not the session name.
                await tab.async_set_title(value)


def _rename_iterm_tabs(pane_id: str, title: str) -> None:
    """
    Rename the iTerm2 tabs attached to the session of a pane.

    iTerm2 ignores the title sent by `tmux` when the profile disables
    "Applications in terminal may change the title", while it accepts a name
    set through its Python API.

    :param pane_id: tmux pane id identifying the session, e.g., `%12`
    :param title: new name of the tabs
    """
    if sys.platform != "darwin":
        return
    cmd = (
        f"tmux list-clients -t '{pane_id}' "
        "-F '#{client_tty}<|>#{client_termtype}'"
    )
    _, output = hsystem.system_to_string(cmd)
    ttys = set()
    for line in output.splitlines():
        tty, term_type = line.split("<|>")
        if term_type.startswith("iTerm2"):
            ttys.add(tty)
    if not ttys:
        return
    try:
        asyncio.run(_rename_iterm_sessions_async(ttys, title))
    except Exception as e:  # noqa: BLE001
        # E.g., the Python API is disabled or the permission to use it is
        # denied, which must not stop the script.
        _LOG.warning(
            "Can't rename the iTerm2 tabs: %s (enable Settings > General > "
            "Magic > Enable Python API)",
            repr(e),
        )


def _set_terminal_titles(panes: List[_Pane], *, dry_run: bool = False) -> None:
    """
    Rename the terminal window of each session after its repo and branch.

    `tmux` forwards the title to the terminals attached to the session, and
    the iTerm2 tabs are also renamed directly.

    :param panes: panes of the sessions to rename
    :param dry_run: if True, only show what would be done without doing it
    """
    for pane in panes:
        # Only the pane in focus decides the title of its session.
        if not (pane.is_active and pane.is_window_active):
            continue
        title = _get_terminal_title(pane.current_path)
        if not title:
            continue
        if dry_run:
            _LOG.warning(
                "[DRY_RUN] Would set the terminal title of session '%s' to '%s'",
                pane.session,
                title,
            )
        else:
            _LOG.info(
                "Terminal title of session '%s': '%s'", pane.session, title
            )
            # `tmux` expands formats and `strftime()` codes in the title, so
            # `#` and `%` need to be escaped.
            value = shlex.quote(title.replace("#", "##").replace("%", "%%"))
            # The pane id identifies its session without ambiguity.
            target = f"-t '{pane.pane_id}'"
            hsystem.system(f"tmux set-option {target} set-titles-string {value}")
            hsystem.system(f"tmux set-option {target} set-titles on")
            _rename_iterm_tabs(pane.pane_id, title)


# #############################################################################
# Clear panes
# #############################################################################


def _can_clear(pane: _Pane, processes: List[_Process]) -> bool:
    """
    Check whether it is safe to type `clear` in a pane.

    :param pane: pane of interest
    :param processes: processes of the pane, besides the ones of this script
    :return: True if only interactive shells are in the foreground
    """
    foreground = [process for process in processes if "+" in process.stat]
    # The pane running this script has no foreground process left, so it is
    # skipped, which also preserves the printed report.
    can_clear = (
        not pane.is_dead
        # In copy mode the keys are interpreted by `tmux`.
        and not pane.is_in_mode
        and bool(foreground)
        and all(_is_interactive_shell(process.args) for process in foreground)
    )
    _LOG.debug("return=%s", can_clear)
    return can_clear


def _is_screen_clear(screen: List[str]) -> bool:
    """
    Check whether running `clear` would not make a difference.

    :param screen: lines visible in a pane, including the empty ones
    :return: True if the screen shows at most a shell prompt
    """
    num_lines = len([line for line in screen if line])
    return num_lines <= _MAX_PROMPT_LINES


def _clear_idle_panes(panes: List[_Pane], *, dry_run: bool = False) -> None:
    """
    Run `clear` in every pane where a shell waits for a command and the screen
    is not clear already.

    :param panes: panes to consider
    :param dry_run: if True, only show what would be done without doing it
    """
    processes_by_tty = _get_processes_by_tty()
    for pane in panes:
        if not _can_clear(pane, _get_pane_processes(pane, processes_by_tty)):
            continue
        if _is_screen_clear(_capture_pane(pane.pane_id)):
            continue
        target = f"{pane.session}:{pane.window_index}.{pane.pane_index}"
        if dry_run:
            _LOG.warning("[DRY_RUN] Would clear pane '%s'", target)
        else:
            _LOG.debug("Clearing pane '%s'", target)
            # Delete any typed text first, so that it is not executed together
            # with `clear`.
            cmd = f"tmux send-keys -t '{pane.pane_id}' C-e C-u clear Enter"
            hsystem.system(cmd)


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
    pane_statuses = []
    for pane in panes:
        processes = _get_pane_processes(pane, processes_by_tty)
        status = _classify_pane(pane, processes, _capture_pane(pane.pane_id))
        pane_statuses.append((pane, status))
    return pane_statuses


def _format_table(
    rows: List[Tuple[str, ...]], *, use_color: bool, use_tabulate: bool = True
) -> str:
    """
    Format rows as a table with left-aligned columns.

    :param rows: rows of cells, including the header
    :param use_color: if True, color the cells storing a state and the
        non-zero return codes
    :param use_tabulate: if True, draw the table with borders using `tabulate`,
        otherwise separate the columns with spaces
    :return: table, one row per line
    """
    state_colors = {"running": "blue", "blocked": "red", "done": "green"}
    widths = [max(len(cell) for cell in column) for column in zip(*rows)]
    state_idx = rows[0].index("STATE")
    rc_idx = rows[0].index("RC") if "RC" in rows[0] else -1
    table_rows = []
    for row_idx, row in enumerate(rows):
        # `tabulate` takes care of the padding.
        if use_tabulate:
            cells = list(row)
        else:
            cells = [cell.ljust(width) for cell, width in zip(row, widths)]
        state = row[state_idx]
        if use_color and state in state_colors:
            # Color after padding, since color codes would break the widths.
            cells[state_idx] = hprint.color_highlight(
                cells[state_idx], state_colors[state]
            )
        # Highlight a failure, i.e., a known non-zero return code.
        is_failure = (
            row_idx > 0 and rc_idx >= 0 and row[rc_idx] not in ("-", "0")
        )
        if use_color and is_failure:
            cells[rc_idx] = hprint.color_highlight(cells[rc_idx], "red")
        table_rows.append(cells)
    if use_tabulate:
        table = tabulate.tabulate(
            table_rows[1:],
            headers=table_rows[0],
            tablefmt="rounded_outline",
            # Keep the cells as they are, e.g., a detail looking like a number.
            disable_numparse=True,
        )
    else:
        table = "\n".join("  ".join(cells).rstrip() for cells in table_rows)
    return table


def _format_report(
    pane_statuses: List[Tuple[_Pane, _PaneStatus]],
    *,
    max_detail_len: int,
    use_color: bool,
    use_tabulate: bool = True,
) -> str:
    """
    Build the table describing the panes.

    :param pane_statuses: panes with their status
    :param max_detail_len: maximum number of characters of the detail column
    :param use_color: if True, color the states
    :param use_tabulate: if True, draw the table using `tabulate`
    :return: table describing the panes
    """
    rows: List[Tuple[str, ...]] = [
        ("PANE", "WINDOW", "PROGRAM", "STATE", "RC", "DETAIL")
    ]
    for pane, status in pane_statuses:
        detail = status.detail
        if len(detail) > max_detail_len:
            detail = detail[: max_detail_len - 3] + "..."
        target = f"{pane.session}:{pane.window_index}.{pane.pane_index}"
        rows.append(
            (
                target,
                pane.window_name,
                status.program,
                status.state,
                # Show `-` when the return code is unknown.
                status.rc or "-",
                detail,
            )
        )
    return _format_table(rows, use_color=use_color, use_tabulate=use_tabulate)


def _report_panes(
    session: str,
    *,
    all_sessions: bool,
    update: bool,
    reset: bool,
    dry_run: bool,
    max_detail_len: int,
    use_tabulate: bool,
    clear_screen: bool,
) -> None:
    """
    Print the status of the panes, updating the windows and panes as requested.

    :param session: session to list, or empty string for the current one
    :param all_sessions: if True, list the panes of all the sessions
    :param update: if True, rename the windows and set the pane titles
    :param reset: if True, reset the idle windows, clear the idle shells, and
        rename the terminal window
    :param dry_run: if True, only show what would be done without doing it
    :param max_detail_len: maximum number of characters of the detail column
    :param use_tabulate: if True, draw the table using `tabulate`
    :param clear_screen: if True, clear the screen before printing
    """
    pane_statuses = _get_pane_statuses(session, all_sessions=all_sessions)
    # Clear after the slow query, to avoid a blank screen while it runs, and
    # before the update, to keep its messages visible.
    if clear_screen:
        hprint.clear_screen()
    if update:
        pane_statuses = _update_window_names(
            pane_statuses, reset=reset, dry_run=dry_run
        )
    report = _format_report(
        pane_statuses,
        max_detail_len=max_detail_len,
        # Avoid color codes when the output is redirected.
        use_color=sys.stdout.isatty(),
        use_tabulate=use_tabulate,
    )
    # Use `print` since the table is the output of the script.
    print(report)
    if reset:
        panes = [pane for pane, _ in pane_statuses]
        _clear_idle_panes(panes, dry_run=dry_run)
        if update:
            _set_terminal_titles(panes, dry_run=dry_run)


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
        help_="Rename the windows and pane titles to match their programs",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset the names of the idle windows, clear the idle shells, and "
        "rename the terminal window after the repo and branch",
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
    hparser.add_bool_arg(
        parser,
        "tabulate",
        default_value=True,
        help_="Draw the report as a table using the `tabulate` package",
    )
    hdaemon.add_periodic_daemon_args(parser, default_interval=5)
    hparser.add_verbosity_arg(parser)
    return parser


def _main(parser: argparse.ArgumentParser) -> None:
    args = parser.parse_args()
    hdbg.init_logger(verbosity=args.log_level, use_exec_path=True)

    def _run() -> None:
        _report_panes(
            args.session,
            all_sessions=args.all_sessions,
            update=args.update,
            reset=args.reset,
            dry_run=args.dry_run,
            max_detail_len=args.max_detail_len,
            use_tabulate=args.tabulate,
            # A daemon shows only the latest report.
            clear_screen=args.daemon,
        )

    if args.daemon:
        hdaemon.run_periodic_daemon_mode(_run, args.interval)
    else:
        _run()


if __name__ == "__main__":
    _main(_parse())
