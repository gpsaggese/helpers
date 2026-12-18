# Thin Client

- Scripts for setting up and managing thin client repositories using
  `helpers_root` as a submodule
- Automates configuration linking, environment setup, and testing workflows

## Structure of the Dir

This directory has no subdirectories.

## Description of Files

- `build.py`
  - Install required dependencies for thin environment
- `create_all_helpers_links.py`
  - Create symbolic links to configuration files in helpers_root
- `setenv.sh`
  - Set up environment variables for thin client development
- `sync_super_repo.sh`
  - Synchronize files between super-repo and helpers_root
- `test_helpers.sh`
  - Test helpers setup in thin environment
- `test_super_repo.sh`
  - Test super-repo setup in thin environment
- `tmux.py`
  - Create and manage tmux sessions for development
- `tmux_status.py`
  - Print the program running in every tmux pane and its state

# Description of Executables

## `create_all_helpers_links.py`

### What It Does

- Automates creation of symbolic links to `helpers_root` configuration files
- Links standard config files to enable repository configuration sharing
- Reduces duplication and ensures consistency across thin client repos
- Supports force recreation and dry-run modes

### Examples

- Create all missing configuration links:
  ```bash
  > create_all_helpers_links.py
  ```

- Force recreate all links (overwrite existing):
  ```bash
  > create_all_helpers_links.py --force
  ```

- Preview changes without executing:
  ```bash
  > create_all_helpers_links.py --dry_run
  ```

## `build.py`

### What It Does

- Installs required dependencies for thin environment setup
- Configures Python packages and system requirements
- Prepares development environment for thin client workflows
- Builds the virtual environment with `pip` (default) or with `uv`
- Uses the Python version in `.python-version` in the root of `helpers`
  - The CI workflows read the same file, so changing it is the only edit needed
    to move the thin env and the CI to a new version
  - Fails if the virtual environment does not use this version
  - With `pip` the interpreter `python<major>.<minor>` must be in `PATH`
  - With `uv` the interpreter is downloaded if missing

### Examples

- Build thin environment with `pip`:
  ```bash
  > build.py
  ```

- Build thin environment with `uv` (needs `uv` installed, e.g., via `brew`):
  ```bash
  > build.py --installer uv
  ```

## `setenv.sh`

### What It Does

- Configures environment variables for thin client development
- Sets up paths and development configuration
- Activates thin client environment settings

### Examples

- Source environment configuration:
  ```bash
  > source setenv.sh
  ```

## `sync_super_repo.sh`

### What It Does

- Synchronizes files between super-repo and helpers_root submodule
- Ensures consistency across multiple repositories
- Updates linked configurations and shared utilities

### Examples

- Sync super-repo configuration:
  ```bash
  > sync_super_repo.sh
  ```

## `tmux.py`

### What It Does

- Creates and manages tmux sessions for development workflows
- Configures terminal multiplexing for parallel development
- Sets up project-specific session layouts

### Examples

- Create tmux session:
  ```bash
  > tmux.py
  ```

## `tmux_status.py`

### What It Does

- Prints the program running in every tmux pane (e.g., `claude code`, `pytest`,
  `vim`, empty for an idle shell)
- Infers the state of each pane from its processes and last output:
  `running` (blue), `blocked` on the user (red), `done` (green), `dead`, or `-`
- Reports the last return code of each pane in the `RC` column, when it is
  known: read from the shell prompt (`RC: N`) for an idle shell, or from tmux
  for a dead pane, and `-` otherwise. A non-zero code is shown in red
- Renames the windows to match their programs (e.g., `cc.run`, `cc.blocked`, or
  `cc.done` for Claude Code, empty for an idle shell without a user-chosen
  name), unless `--no_update` is passed
- Sets each pane title to its window name, except for Claude Code panes
- With `--reset`, empties the names of the idle windows (naming `helpers` the
  first one in a `helpers_root` dir) and runs `clear` only in the panes where an
  interactive shell waits for a command and the screen shows more than a prompt
- With `--reset`, also names the terminal window (e.g., iTerm2) after the
  outermost Git repo of the active pane and the first 10 chars of its branch,
  e.g., `umd_classes1 (master)`, by setting the tmux options `set-titles` and
  `set-titles-string` of the session
- On macOS, renames the attached iTerm2 tabs with AppleScript too, which works
  even if the profile disables "Applications in terminal may change the title".
  To drop the `(tmux)` suffix, uncheck "Job Name" in the profile title settings
- Draws the report as a table using `tabulate`, unless `--no_tabulate` is passed
- With `--daemon`, clears the screen and refreshes the report every 5 seconds
  (see `--interval`)

### Examples

- List the panes of the current tmux session:
  ```bash
  > tmux_status.py
  ```

- List the panes of a specific tmux session:
  ```bash
  > tmux_status.py --session notes1
  ```

- List the panes of all the tmux sessions:
  ```bash
  > tmux_status.py --all_sessions
  ```

- List the panes without renaming the windows:
  ```bash
  > tmux_status.py --no_update
  ```

- Show which windows would be renamed:
  ```bash
  > tmux_status.py --dry_run
  ```

- Reset the window names, clear the idle shells, and rename the terminal
  window:
  ```bash
  > tmux_status.py --reset
  ```

- Refresh the report every 5 seconds:
  ```bash
  > tmux_status.py --daemon
  ```

- Print a plain report, without the table borders:
  ```bash
  > tmux_status.py --no_tabulate
  ```

## `test_helpers.sh`

### What It Does

- Validates helpers setup in thin environment
- Runs sanity checks on helper module installation
- Verifies thin environment configuration

### Examples

- Test helpers installation:
  ```bash
  > test_helpers.sh
  ```

## `test_super_repo.sh`

### What It Does

- Validates super-repo setup in thin environment
- Runs integration tests for super-repo configuration
- Verifies submodule and symlink integrity

### Examples

- Test super-repo setup:
  ```bash
  > test_super_repo.sh
  ```
