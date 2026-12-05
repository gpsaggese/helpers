<!-- toc -->

- [Linter](#linter)
  * [Structure of a Linter script](#structure-of-a-linter-script)
  * [How to introduce a new Linter step](#how-to-introduce-a-new-linter-step)
  * [List of Linter steps](#list-of-linter-steps)

<!-- tocstop -->

# Linter

- Linter enforces coding rules we aim to follow
- `linters2/lint.py` selects the files to lint and runs one step per action on
  them; `invoke lint` runs it
  - Some steps wrap external tools (e.g., `pre-commit`, `pyright`)
  - The others are Python scripts in `linters2/` that check and possibly modify
    the code

## Structure of a Linter script

- A Linter script in `linters2/` (e.g., `linters2/add_class_frames.py`) defines a
  subclass of `linters2.action.Action`
  - `_execute(self, file_name: str, pedantic: int) -> List[str]` returns a list
    of lines where the script detected a failure, along with the failure
    description
  - `check_if_possible(self) -> bool` returns True if the action can run in the
    current environment
  - `run()` runs `_execute()` on all the files passed to it
- The `skip_if_not_*()` methods of `Action` skip the files of the wrong type
- `linters2/linter_utils.py` has the shared helpers (e.g., `is_py_file()`,
  `get_python_files_to_lint()`)

## How to introduce a new Linter step

- Create a Python script with the new functionality in `linters2/`, following an
  existing one (e.g., `linters2/add_class_frames.py`)
- Add the step to `linters2/lint.py`:
  - Add its name to `_VALID_ACTIONS`, and to `_DEFAULT_ACTIONS` if `invoke lint`
    should run it by default
  - Run the script on the files of the right type, like the `add_class_frames`
    step does
- Unit test the new code in `linters2/test/`, with one test file per script
- Add the new step with a short description to the list below

## List of Linter steps

- The actions of `linters2/lint.py`; `invoke lint` runs the default ones
- `add_class_frames` (default): adds frames with class names before the classes
  (`linters2/add_class_frames.py`)
- `coverage`: runs the coverage of the test files of the modified Python files
- `fix_comments` (default): converts single-line docstrings to the multi-line
  format (`linters2/fix_comments.py`)
- `fix_pyright`: fixes the `pyright` errors with Claude Code
- `normalize_import` (default): uses the canonical short imports and import
  docstrings (`linters2/normalize_import.py`)
- `pre-commit` (default): runs the hooks of `.pre-commit-config.yaml` (e.g.,
  Ruff, docformatter, jupytext)
- `pyright` (default): runs the `pyright` type checker
- `sync_jupytext`: keeps the paired `.ipynb` and `.py` files in sync
- The `amp_*.py` scripts of `linters/` were removed in HelpersTask1521;
  `linters2/open_issues.md` tracks the ones to port
