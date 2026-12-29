# Goals

- Create small PRs
  - Allow agents to work in parallel with minimal overlap
  - Make it easy for humans to review the code and merge
- Automate the workflow
  - Specs -> Branch -> Work -> PR -> Checks -> Review -> Merge

# Tools

## Script Location

- All GitHub workflow automation tools are provided via:
  - **Invoke tasks**:
    - Defined in `helpers_root/helpers/lib_tasks/lib_tasks_git.py` and
      `helpers_root/helpers/lib_tasks/lib_tasks_gh.py`
    - Run via `invoke <task_name>` from the repository root
  - **Script files**:
    - Defined in `helpers_root/dev_scripts_helpers/git`
  - **Agent skills**:
    - Defined in `.claude/skills/github_issue.*/SKILL.md`,
      `.claude/skills/github_pr.*/SKILL.md`, and
      `.claude/skills/github_project.*/SKILL.md`
    - Run via `/<skill_name>` from Claude Code
- Invoke, scripts, and skills related to Git start with `git_`, while ones related to
  GitHub start with `gh_`

## Summary

| Category               | Task                                     | Type   | Description                                               |
| ---------------------- | ---------------------------------------- | ------ | --------------------------------------------------------- |
| Git Branch Create      | `git_create_issue_and_branch`            | Script | Create GitHub issue and corresponding branch and draft PR |
|                        | `git_branch_create`                      | Invoke | Create and push upstream branch with optional draft PR    |
| Git Branch Copy/Rename | `git_branch_copy`                        | Invoke | Copy branch content to new auto-generated name            |
|                        | `git_branch_rename`                      | Invoke | Rename branch locally and remotely, recreate PR if exists |
| Git Branch Query       | `git_branch_next_name`                   | Invoke | Generate unique branch name to avoid conflicts            |
|                        | `git_branch_is_merged`                   | Invoke | Check if branch was merged into master                    |
| Git Branch Merge       | `git_pr_merge.py`                        | Script | Squash-merge a PR as admin, delete its branch everywhere  |
| Git Branch Cleanup     | `git_branch_delete.py`                   | Script | Delete branch locally and remotely, and close its PR      |
|                        | `git_branch_delete_merged`               | Invoke | Delete local and remote merged branches                   |
| Git Branch Review      | `git_branch_diff`                        | Invoke | Diff branch against base, master, HEAD, or hash           |
|                        | `git_branch_files`                       | Invoke | Show detailed status of changed files                     |
| GitHub Auth            | `gh_login`                               | Invoke | Login to GitHub with SSH key and auth token               |
| GitHub Issues          | `gh_issue_create`                        | Invoke | Create new GitHub issue with labels and assignees         |
|                        | `gh_issue_title`                         | Invoke | Print branch-name-compatible issue title                  |
| GitHub PRs             | `gh_create_pr`                           | Invoke | Create draft PR for current branch                        |
| GitHub Workflows       | `gh_workflow_list`                       | Invoke | Report GitHub workflow status with filtering              |
|                        | `gh_workflow_run`                        | Invoke | Manually trigger workflows on specified branch            |
|                        | `gh_delete_workflow_runs`                | Invoke | Delete workflow runs with optional age filtering          |
| GitHub Skills          | `/github_pr.split_branch`                | Skill  | Split current changes into small, cohesive PRs            |
|                        | `/github_pr.create_child`                | Skill  | Build a child PR from the current branch                  |
|                        | `/github_pr.write_title_and_description` | Skill  | Find a title and description for the current PR           |
|                        | `/github_pr.get_ready_to_merge`          | Skill  | Get the current PR ready to be reviewed and merged        |
|                        | `/github_pr.pass_local_tests`            | Skill  | Make local unit tests pass for the current PR             |
|                        | `/github_pr.pass_ci_tests`               | Skill  | Make the CI pass for the current PR                       |
|                        | `/github_pr.audit_open`                  | Skill  | List the open PRs of the repos in a markdown table        |

## Git Branch Management

### Create and Initialize Branches

#### `git_create_issue_and_branch.py`

- Creates a GitHub issue, a git branch, and a draft PR in one operation
- Does not create a worktree or a tmux session
  - It prints the `git_worktree_tmux.py --branch_name <BRANCH>` command to run
    next
  - See
    [Issue to tmux Workflow](/docs/tools/git/all.issue_to_tmux_workflow.how_to_guide.md)
- Create issue and its initial branch

  ```bash
  > git_create_issue_and_branch.py --title "Fix bug in parser"
  ```

- Create with body, labels, and assignees

  ```bash
  > git_create_issue_and_branch.py \
    --title "Feature" \
    --body "Details" \
    --labels "enhancement" \
    --assignees "user1"
  ```

- Create stacked branches (e.g., `_1`, `_2`) for splitting one issue across multiple
  PRs

  ```bash
  > git_create_issue_and_branch.py --title "Large feature" --suffix 1
  ```

- Add the new issue to a GitHub project, given by title or by URL (by default the
  issue is not added to any project)

  ```bash
  > git_create_issue_and_branch.py \
    --gh_issue_title "Add a baseline" \
    --gh_project Optimal_strategy_for_racket_sports

  > git_create_issue_and_branch.py \
    --gh_issue_title "Add a baseline" \
    --gh_project https://github.com/users/gpsaggese/projects/4
  ```

  - A title is looked up among the projects owned by the repo's owner; use the URL
    for a project of another owner
  - The project is resolved before the issue is created, so a wrong project aborts
    without leaving an orphan issue
  - Requires the `project` scope of `gh`: run `gh auth refresh -s project`

#### `git_branch_create`

- Create and push upstream branch, optionally creating a draft PR
- Create branch from GitHub issue

  ```bash
  > invoke git_branch_create --issue-id 123
  ```

- Create branch with explicit name

  ```bash
  > invoke git_branch_create --branch-name "MyTask456_Feature_description"
  ```

- Create branch without auto-creating draft PR

  ```bash
  > invoke git_branch_create --branch-name "MyTask456_Feature" --no-create-pr
  ```

### Copy and Rename Branches

#### `git_branch_copy`

- Create a new branch with the same content as the current branch (squash merge)
- `master` is always merged into the current branch first (unless
  `--skip-git-merge-master`), and only then the new branch is created
- Copy current branch to new auto-generated name

  ```bash
  > invoke git_branch_copy
  ```

- Copy with explicit new name

  ```bash
  > invoke git_branch_copy --new-branch-name "MyTask456_Feature_v2"
  ```

- Copy without merging master first

  ```bash
  > invoke git_branch_copy --skip-git-merge-master
  ```

#### `git_branch_rename`

- Rename current branch locally and remotely. If a PR exists, recreates it under the
  new name
- Runs `git_branch_rename.py`, which requires a clean repo and a branch name that
  follows the conventions
- The new PR keeps the base, draft state, labels, reviewers, assignees, and custom
  title of the old one
- Rename current branch

  ```bash
  > invoke git_branch_rename --new-branch-name "MyTask456_Better_description"
  ```

### Query Branch Status

#### `git_branch_next_name`

- Generate a unique branch name derived from current branch to avoid conflicts
- Show next available name

  ```bash
  > invoke git_branch_next_name
  ```

- Generate name from specific branch

  ```bash
  > invoke git_branch_next_name --branch-name "MyTask456_Feature"
  ```

- Use GitHub API method (faster)

  ```bash
  > invoke git_branch_next_name --method github_api
  ```

#### `git_branch_is_merged`

- Check if current branch was merged into master using GitHub API and git
- Check merge status

  ```bash
  > invoke git_branch_is_merged
  ```

### Merge a PR

#### `git_pr_merge.py`

- Same as `gh pr merge --squash --admin --delete-branch`, and it also deletes the
  local branch when `gh` skips it (e.g., the branch is checked out in a worktree)
- Merge the PR of the current branch, after a confirmation that shows what is done

  ```bash
  > git_pr_merge.py
  ```

- Merge a PR by number, or by branch name

  ```bash
  > git_pr_merge.py --pr_number 1452
  > git_pr_merge.py --branch_name HelpersTask123_Fix_bug
  ```

- Show the commands without running them

  ```bash
  > git_pr_merge.py --dry_run
  ```

- Do not bypass the branch protection rules, or keep the branches

  ```bash
  > git_pr_merge.py --no_admin
  > git_pr_merge.py --no_delete_branch
  ```

- Draft PRs, closed PRs, and PRs from a fork are refused
- The local branch is kept, with the reason logged, when it is checked out in a
  worktree or has unpushed commits: finish with
  `git_worktree_tmux.py --branch_name <BRANCH> --action delete`, which removes the
  worktree, the tmux session, and the branch

### Clean Up Branches

#### `git_branch_delete.py`

- Inverse of `git_branch_create.py`: delete a branch locally and on the remote, and
  close its open PR
- GitHub can't delete a PR: the PR is closed and stays visible as closed
- Delete the current branch, after a confirmation that shows what is removed

  ```bash
  > git_branch_delete.py
  ```

- Delete a branch by name

  ```bash
  > git_branch_delete.py --branch_name HelpersTask123_Fix_bug
  ```

- Show the commands without running them

  ```bash
  > git_branch_delete.py --dry_run
  ```

- Keep the remote branch, delete the local one and close the PR

  ```bash
  > git_branch_delete.py --keep_remote
  ```

- Delete without confirmation

  ```bash
  > git_branch_delete.py --no_confirm
  ```

- A branch checked out in a worktree is refused: delete the worktree first with
  `git_worktree_tmux.py --action delete`
- Each step is skipped when its target is already gone, so a re-run finishes a
  cleanup that failed half-way

#### `git_branch_delete_merged`

- Remove (both local and remote) branches that have been merged into master
- Delete merged branches with user confirmation

  ```bash
  > invoke git_branch_delete_merged
  ```

- Delete without confirmation

  ```bash
  > invoke git_branch_delete_merged --no-confirm-delete
  ```

### Review Changes

#### `git_branch_diff`

- Diff files of current branch against a specified point (base, master, HEAD, or
  hash)
- An added or deleted file is diffed against `/dev/null`
- A file moved without changes is not diffed, but reported as
  `Move 'old_path' to 'new_path'`
- Diff against branch point

  ```bash
  > invoke git_branch_diff --target base
  ```

- Diff against origin/master

  ```bash
  > invoke git_branch_diff --target master
  ```

- Diff uncommitted changes

  ```bash
  > invoke git_branch_diff --target head
  ```

- Diff against specific hash

  ```bash
  > invoke git_branch_diff --target hash --hash-value abc123def
  ```

- Diff last commit

  ```bash
  > invoke git_branch_diff --target last_commit
  ```

- Only Python files

  ```bash
  > invoke git_branch_diff --target base --file-types py
  ```

- Skip documentation files

  ```bash
  > invoke git_branch_diff --target base --skip-file-types txt,md
  ```

- Show files without opening vimdiff

  ```bash
  > invoke git_branch_diff --target base --only-print-files
  ```

#### `git_branch_files`

- Report detailed status of files changed in current branch (added, modified,
  deleted)
- Show file changes with status

  ```bash
  > invoke git_branch_files
  ```

## GitHub Workflow Management

### Authentication

#### `gh_login`

- Login to GitHub with configured SSH key and authentication token
- Login with default account

  ```bash
  > invoke gh_login
  ```

- Login with specific account

  ```bash
  > invoke gh_login --account myorg
  ```

- Print auth status

  ```bash
  > invoke gh_login --print-status
  ```

### Issue Management

#### `gh_issue_create`

- Create a new GitHub issue with optional body, labels, assignees, and project
- Simple issue

  ```bash
  > invoke gh_issue_create --title "Fix bug in parser"
  ```

- Issue with details

  ```bash
  > invoke gh_issue_create \
    --title "Add new feature" \
    --body "Description here" \
    --labels "enhancement,priority-high" \
    --assignees "user1,user2"
  ```

- Create issue and first branch (with suffix for stacking)

  ```bash
  > invoke gh_issue_create --title "Large feature" --suffix 1
  ```

#### `gh_issue_title`

- Print the branch-name-compatible title of a GitHub issue
- Get and copy to clipboard

  ```bash
  > invoke gh_issue_title --issue-id 123
  ```

- Get without clipboard copy

  ```bash
  > invoke gh_issue_title --issue-id 123 --no-pbcopy
  ```

### Pull Request Management

#### `gh_create_pr`

- Create a draft PR for the current branch with optional body, labels, and reviewers
- Create draft PR with branch name as title

  ```bash
  > invoke gh_create_pr
  ```

- Create PR with custom title

  ```bash
  > invoke gh_create_pr --title "My Custom PR Title" --draft
  ```

- Create ready-to-review PR

  ```bash
  > invoke gh_create_pr --draft False
  ```

- Create PR with reviewers and labels

  ```bash
  > invoke gh_create_pr --reviewer user1,user2 --labels "needs-review,enhancement"
  ```

- Create PR with auto-merge enabled

  ```bash
  > invoke gh_create_pr --auto-merge
  ```

### Workflow Management

#### `gh_workflow_list`

- Report the status of GitHub workflows with filtering and optional daemon mode for
  continuous monitoring
- The verdict of a workflow comes from its latest completed run
  - A newer run still in progress is marked in the table
  - The task exits with code 1 if the latest completed run of any workflow has
    `conclusion == "failure"`, so a script can gate on it
  - The conclusions `cancelled`, `skipped` and `startup_failure` are shown but do
    not count as a failure
- Check current branch workflows

  ```bash
  > invoke gh_workflow_list
  ```

- Check master branch workflows

  ```bash
  > invoke gh_workflow_list --filter-by-branch master
  ```

- Check all branches

  ```bash
  > invoke gh_workflow_list --filter-by-branch all
  ```

- Keep only the workflows whose latest completed run has this status or conclusion

  ```bash
  > invoke gh_workflow_list --filter-by-completed failure
  ```

- Monitor workflows continuously (updates every 60s)

  ```bash
  > invoke gh_workflow_list --daemon
  ```

- Monitor with custom interval (every 30s)

  ```bash
  > invoke gh_workflow_list --daemon --interval 30
  ```

- `invoke gh_watch` is an alias of `invoke gh_workflow_list --daemon`

#### `gh_workflow_run`

- Manually trigger GitHub workflows for a branch
- Run all workflows on current branch

  ```bash
  > invoke gh_workflow_run --branch current_branch
  ```

- Run all workflows on master

  ```bash
  > invoke gh_workflow_run --branch master
  ```

- Run specific workflow

  ```bash
  > invoke gh_workflow_run --branch current_branch --workflows fast_tests
  ```

#### `gh_delete_workflow_runs`

- Delete workflow runs, optionally filtered by age
- Delete all runs for a workflow (with confirmation)

  ```bash
  > invoke gh_delete_workflow_runs --workflow-name "Fast tests"
  ```

- Delete runs older than 30 days

  ```bash
  > invoke gh_delete_workflow_runs --workflow-name "Slow tests" --older-than-days 30
  ```

- Preview what would be deleted

  ```bash
  > invoke gh_delete_workflow_runs --workflow-name "Fast tests" --dry-run
  ```

- Delete without confirmation prompt

  ```bash
  > invoke gh_delete_workflow_runs --workflow-name "Fast tests" --no-confirmation
  ```

## GitHub Agent Skills

- Higher-level automation skills that combine several invoke tasks and scripts into
  one command, run via `/<skill_name>` from Claude Code

### Splitting and Naming PRs

#### `github_pr.split_branch`

- Split current git changes into small, cohesive PRs to simplify merging
- Analyze current branch and generate a PR split plan
  (`tmp.github_pr.split_branch.<BRANCH>.md`)

  ```bash
  claude> /github_pr.split_branch
  ```

#### `github_pr.create_child`

- Write instructions to build a child PR from the current branch
- Create the next child PR from a split plan

  ```bash
  claude> /github_pr.create_child PR2
  ```

#### `github_pr.write_title_and_description`

- Find a title and a description for the current Pull Request
- Generate title and description for the current PR

  ```bash
  claude> /github_pr.write_title_and_description
  ```

- Generate them, and the `git_branch_rename.py` command that renames the branch
  and sets the description on the PR

  ```bash
  claude> /github_pr.write_title_and_description --in_place
  ```

### Preparing PRs for Merge

#### `github_pr.get_ready_to_merge`

- Get the current PR ready to be reviewed and merged
- Fix formatting, lint, pyright, local tests, and CI issues blocking a merge

  ```bash
  claude> /github_pr.get_ready_to_merge
  ```

#### `github_pr.pass_local_tests`

- Make the local unit tests pass for the current PR
- Fix failing local tests on the current PR

  ```bash
  claude> /github_pr.pass_local_tests
  ```

#### `github_pr.pass_ci_tests`

- Make the CI pass for the current PR
- Fix CI failures on the current PR

  ```bash
  claude> /github_pr.pass_ci_tests
  ```

### Auditing Open PRs

#### `github_pr.audit_open`

- List the open PRs of one or more repos in one markdown table
  (`tmp.github_pr.audit_open.<INPUT_REF>.md`)
- Show the author, issue, title, draft flag, last modification, base branch, and
  number of changed files of each PR

  ```bash
  claude> /github_pr.audit_open umd_classes helpers --author @me
  ```

# Workflows

### How to Split Large PRs

- When a single PR becomes too large or covers multiple independent features, split
  it into smaller PRs for easier review and faster merging
- This workflow uses Claude Code skills to plan the split and to write the commands
  that build each PR
- **Start with your large branch** containing multiple independent changes
- **Run the split skill** to analyze and plan PR divisions:

  ```bash
  claude> /github_pr.split_branch
  ```

  - This generates, where `<PREFIX>` is `tmp.github_pr.split_branch.<BRANCH>`:
    - `<PREFIX>.md`: the risk and description of each PR, in the proposed order
    - `<PREFIX>.pr<NUM>.files.txt`: the files of each PR
    - `<PREFIX>.pr<NUM>.pytest.sh`: the tests of each PR
- **Review and edit the plan**:
  - Adjust which files go into each PR
  - Reorder PRs if needed
  - Update descriptions
- **Write the instructions for one child PR**, from the large branch:

  ```bash
  claude> /github_pr.create_child PR1
  ```

  - This generates `<PREFIX>.merge.txt`, `<PREFIX>.title.txt`, and
    `<PREFIX>.commit_msg.txt`, where `<PREFIX>` is
    `tmp.github_pr.create_child.<BRANCH>`
  - It does not create the branch or the PR
- **Build the child PR** by running the commands in `<PREFIX>.merge.txt`
  - The commands create a branch from `origin/master`, copy the files, commit, run
    the tests, and open the PR
- **Repeat for the next PR**:
  - Switch back to the large branch first, since the skill copies the files from the
    current branch
  - Each run overwrites the `<PREFIX>.*` files
- **Review and merge in the order of the plan**
  - Each child branch starts from `origin/master`, so it does not include the changes
    of the other child PRs
  - If PR2 needs PR1, merge PR1, then run `invoke git_merge_master` on the large
    branch, and only then build PR2

### How to Peel Off a PR From a Personal Branch

- Use this flow when work has accumulated on a personal or scratch branch (e.g.,
  `gp`) and needs to become a proper, named PR ready for review and merge
- **Generate a PR title and description** for the current branch

  ```bash
  claude> /github_pr.write_title_and_description
  ```

  - Review the generated message

    ```bash
    > more tmp.github_pr.write_title_and_description.<INPUT_REF>.commit_msg.txt
    ```

- **Copy the branch to a task-named branch**, following the branch naming convention

  ```bash
  > invoke git_branch_copy --new-branch-name "UmdTask1346_Infrastructure_and_Developer_Experience_Improvements"
  ```

- **Clean up leftover tmp files** before staging

  ```bash
  > rm -rf tmp.precommit_output.txt
  ```

- **Stage all untracked files**

  ```bash
  > invoke git_add_all_untracked
  ```

- **Get the PR ready to merge**:
  - Fix CI failures

    ```bash
    /github_pr.pass_ci_tests
    ```

  - Fix failing local tests

    ```bash
    claude> /github_pr.pass_local_tests
    ```

  - Fix formatting, lint, and other commit-blocking issues

    ```bash
    claude> /github_pr.get_ready_to_merge
    ```

- **Merge and delete the branch**

  ```bash
  > gh pr merge -s --admin --delete-branch
  ```

### How to Create a Stacked Sub-Branch for an Existing Issue

- Use this flow when an issue already has a base branch/PR, and a new, independent
  chunk of work needs its own stacked sub-branch/sub-PR under the same issue
- **Create the base branch and PR** for a new issue

  ```bash
  > git_create_issue_and_branch.py --issue-id 1328
  ```

- **Force-create the next stacked sub-branch** for the issue

  ```bash
  > invoke git_branch_create --issue-id 1331 --suffix 1
  ```

  - Known limitation: this checks out the new branch immediately, with no option to
    create it without switching
- **Known limitation**: re-running the command for a suffix that already exists fails
  instead of finding the next free one

  ```text
  Branch 'HelpersTask1331_Implement_TODOs_1' already exists
  ```

- **Open question**: no command yet auto-detects and creates the next available
  suffix for an issue in one step
- **Known bug**: `invoke git_branch_next_name` does not return the expected name for
  an issue-based branch
  - Without `--branch-name`, it computes the next name from the current branch
    instead of the target task

    ```bash
    > invoke git_branch_next_name
    ...
    branch_next_name='gp_scratch_37_1'
    ```

  - With `--branch-name HelpersTask1331_Implement_TODOs`, it works via the GitHub API
    and finds the correct next free suffix

    ```bash
    > invoke git_branch_next_name --branch-name HelpersTask1331_Implement_TODOs
    ...
    branch_next_name='HelpersTask1331_Implement_TODOs_2'
    ```

# References

- `helpers_root/docs/work_organization/all.use_github.how_to_guide.md`