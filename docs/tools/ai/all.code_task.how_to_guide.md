# Code Task Workflow: From Task List to Merged PR

- This document explains the flow for running a `code_task`, an approach / framework
  to delegate work to agentic coding AIs

## What Is a Code Task

- A `code_task` is a unit of work an agent completes end to end with minimal
  supervision, made of:
  - A spec (a task list, or a GitHub issue)
  - One or more Git branches
  - One or more pull requests
- One GitHub issue is always the unit of work, even when the solution spans multiple
  branches, PRs, or repos
  - See `.claude/skills/code_task.rules.md` section "The Unit of Work"

## Prerequisite: Authorize Git Commits and Pushes

- In the interactive flows, we don't allow agents to commit or push since we want humans
  to review the code
- In the automated flows, we want agents to be independent

- A global Claude Code hook (`~/.claude/hooks/check_git_auth.sh`, wired in
  `~/.claude/settings.json`) blocks any `git commit` / `git push` Bash call from
  Claude until a flag file exists at `.claude/git_authorized` in the current project
  - Claude cannot create or remove this file itself: `~/.claude/settings.json`
    explicitly denies Claude any Bash command or Edit touching `git_authorized`, by
    design, so the user stays the one who decides when Claude is allowed to
    commit/push
  - Before starting a `code_task`, authorize the session from a normal terminal (not
    through Claude):
    ```bash
    > touch .claude/git_authorized
    ```
  - When the work is done, revoke authorization the same way:
    ```bash
    > rm .claude/git_authorized
    ```

- `/code_task.execute_interactively` commits at the end of each
  execute-review-commit iteration so it doesn't need permission to commit since
  user commits

- Every execution mode eventually runs `git commit` and `git push`:
  - `git_create_issue_and_branch.py` commits and pushes the new issue branch as
    its very first step, before any task work starts
  - `/code_task.execute_with_stacked_prs` pushes each branch in the stack

## Commands at a Glance

| Stage    | Command                                 | Purpose                                              |
| :------- | :-------------------------------------- | :--------------------------------------------------- |
| Create   | `/code_task.create_specs_from_todos`         | Turn a cfile of TODOs into a task list               |
| Review   | `/code_task.criticize`                       | Review a plan or GitHub issue before execution       |
| Execute  | `/code_task.execute_interactively`           | Run tasks in a local execute-review-commit loop      |
| Execute  | `/code_task.execute_with_stacked_prs`        | Run tasks as one stack of dependent branches/PRs     |
| Execute  | `/code_task.execute_remotely_with_single_pr` | Dispatch tasks to Claude on GitHub                   |
| Maintain | `/code_task.restack`                         | Propagate reviewed changes down an existing PR stack |

## Step 1: Create a Task List

- Two ways to get a task list:
  - Write it by hand from `.claude/templates/code_task.template.md`
  - Generate it from a list of TODOs with `/code_task.create_specs_from_todos`,
    which writes `code_task.create_specs_from_todos.<INPUT_REF>.md`
- See `.claude/skills/code_task.create_specs_from_todos/SKILL.md` for the
  TODO-to-plan skill

- One file holds the whole plan, including the specs
  - `#` for the feature
  - `##` for `Overview` and `Plan`
  - `###` for each PR, with its status marker: `### [ ] PR<NUM>: <Title>`
  - `####` for each section of a PR

## Step 2: Criticize the Plan

- Review the task list before execution:

  ```text
  claude> /code_task.criticize tasks.md
  ```

- The skill checks:
  - The problem and the solution are both clear and unambiguous
  - Every affected repo is identified, and multi-repo `PR<NUM>` blocks are labeled by
    repo
  - Any needed clarification is requested before execution starts
- See `.claude/skills/code_task.criticize/SKILL.md`

## Step 3: Choose an Execution Mode

- The three execution modes trade off supervision, review granularity, and PR shape
- **Interactively** (`/code_task.execute_interactively`):
  - Runs locally in a loop: execute, review, commit, one task at a time
  - By default, each task gets its own stacked branch and PR
  - Pass `--commits` to execute the tasks as commits in one branch and PR:

    ```text
    claude> /code_task.execute_interactively tasks.md --commits
    ```
  - Best for exploratory tasks that need a tight local feedback loop
  - See `.claude/skills/code_task.execute_interactively/SKILL.md`
- **Stacked PRs** (`/code_task.execute_with_stacked_prs`):
  - Builds a whole stack of dependent branches and PRs without stopping for review
    between them
  - Best when tasks form a real dependency chain and specs are already complete
  - See `.claude/skills/code_task.execute_with_stacked_prs/SKILL.md`
- **Remotely with a single PR** (`/code_task.execute_remotely_with_single_pr`):
  - Dispatches the task to Claude on GitHub (`claude-code-action`) and runs
    asynchronously, without a local checkout doing the work
  - Best for clearly specified tasks that do not need local interactivity, Docker, or
    hands-on debugging
  - See `.claude/skills/code_task.execute_remotely_with_single_pr/SKILL.md`

### Preview an Execution with `--only_plan`

- Pass `--only_plan` to an execution skill or to `/code_task.restack` to write what
  it would do to a file, without executing it:

  ```text
  claude> /code_task.execute_with_stacked_prs tasks.md --only_plan
  ```

- See `.claude/skills/code_task.rules.md` section "Create Only a Plan with
  `--only_plan`"

## Step 4: Propagate Changes Down a Stack (When Needed)

- After a PR in the middle (or bottom) of an existing stack gets reviewed and
  changed, the branches stacked on top of it still need those changes
- `/code_task.restack` propagates them down:

  ```text
  claude> /code_task.restack
  ```

- It discovers the full stack from `master` up through the top PR, prints it,
  and writes a `code_task.restack.md` propagation plan for the user to
  confirm before touching any branch
- It propagates strictly bottom-up by merging forward and committing, never by
  rebasing or force-pushing, so review history stays intact
- It never merges any PR itself: that decision stays with the user
- Do not use it to build a new stack from scratch; use
  `/code_task.execute_with_stacked_prs` for that instead
- See `.claude/skills/code_task.restack/SKILL.md`

## Creating the Issue and Branch Manually

- Every execution mode creates the GitHub issue, branch, and (draft) PR through
  `git_create_issue_and_branch.py`
  - E.g.,

    ```bash
    > git_create_issue_and_branch.py \
        --gh_issue_title "Replace pathlib.Path uses with os.path" \
        --gh_issue_body_file tasks.md
    ```

- Pass `--submodules` when the task also touches a submodule (e.g., `helpers_root`),
  and `--update_pr_links` to refresh the issue's companion PR links afterward
- See `.claude/skills/code_task.rules.md` section "Multi-Repo Issues, Branches, and
  PRs" for when and how to use `--submodules`

## Reference

- `.claude/skills/code_task.rules.md`: naming, multi-repo handling, task list format,
  and clarification conventions
- `.claude/skills/code_task.restack/SKILL.md`: propagating reviewed changes down an
  existing PR stack
- `.claude/templates/code_task.template.md`: template for a GitHub issue's
  problem/solution plan
