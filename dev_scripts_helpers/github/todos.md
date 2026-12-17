# BACKLOG

## PR Flow (BACKLOG)

### [ ] Document testing workflow

/github.get_pr_to_pass_ci

gh pr ready
i gh_watch

/github.get_pr_to_pass_local_tests

pytest_multi_build.py --target .
pytest_failed_multi_build.py --daemon

/github.get_pr_to_commit_state

### [ ] Improve the daemon refreshing strategy

pytest_failed_multi_build --daemon

i gh_watch

We want to buffer the output so that you see only the updated version instead of the
flickering one

// ### [x] Document the manual flow to for peeling off a PR from gp

// /github.find_name_for_pr

// more pr_commit_msg.txt

// i git_branch_copy --new-branch-name=UmdTask1346_Infrastructure_and_Developer_Experience_Improvements

// > rm -rf tmp.precommit_output.txt

// > i git_add_all_untracked

// /github.get_pr_to_pass_ci
// /github.get_pr_to_pass_local_tests
// /github.get_pr_to_commit_state

// gh pr merge -s --admin --delete-branch

// Moved to how_to.manual_flow.md

// ### [ ] Be able to create a new branch and worktree for an existing issue

// - The concept is that each issue has a "base branch / PR" and multiple sub-branch
//   / sub-PR

// - Create the "base one"
//   ```
//   > git_create_issue_and_branch.py --issue-id 1328
//   ```

// - One to force creating the next branch?
//   ```
//   > i git_branch_create -i 1331 --suffix 1
//   ```
//   - I don't like that it moves directly to that branch

// - If the branch already exists
//   ```
//   Branch 'HelpersTask1331_Implement_TODOs_1' already exists
//   ```

// - How to create the next one automatically?

// - `i git_branch_next_name` doesn't work

//   ```
//   > i git_branch_next_name
//   13:56:18 - INFO  hdbg.py init_logger:1177                               > cmd='/Users/saggese/src/venv/client_venv.helpers/bin/invoke git_branch_next_name'
//   # git_branch_next_name: branch_name=None, method='auto'
//   13:56:18 - INFO  hgit.py get_branch_next_name:293                       curr_branch_name='gp_scratch_37'
//   branch_next_name='gp_scratch_37_1'
//   ```

//   ```
//   > i git_branch_next_name -b HelpersTask1331_Implement_TODOs
//   13:57:06 - INFO  hdbg.py init_logger:1177                               > cmd='/Users/saggese/src/venv/client_venv.helpers/bin/invoke git_branch_next_name -b HelpersTask1331_Implement_TODOs'
//   # git_branch_next_name: branch_name='HelpersTask1331_Implement_TODOs', method='auto'
//   13:57:06 - INFO  hgit.py get_branch_next_name:293                       curr_branch_name='HelpersTask1331_Implement_TODOs'
//   13:57:06 - INFO  hgit.py _get_branch_next_name_via_github_api:125       Found highest number '1' in all branches, next is '2'
//   branch_next_name='HelpersTask1331_Implement_TODOs_2'
//   ```

### [ ] Add Claude Review to the GH flow

### [ ] Improve sw_project flow

docs/planning/todos.md
- [ ] HelpersTask1451_Implement_tools_to_automate_PR_review_2
- [ ] Merged HelpersTask1451_Implement_tools_to_automate_PR_review_1 (helpers,
  research)

### [ ] Automate PR flow

- /Users/saggese/src/umd_classes3 -> HelpersTask1451_Implement_tools_to_automate_PR_review_1
dev_scripts_helpers/repo_checks/todos.md

### [ ] Kill UmdTask1018_Improve_LaTeX_flow_1

### [ ] Create script to merge and delete automatically

> gh pr merge -s --admin --delete-branch
✓ Squashed and merged pull request gpsaggese/helpers#1469 (UmdTask1018_Improve_LaTeX_flow_1_1)
! Branch UmdTask1018_Improve_LaTeX_flow_1_1 is checked out in the main worktree (/Users/saggese/src/umd_classes1/.git/modules/helpers_root); skipping local delete
  To finish cleanup, switch the main worktree off UmdTask1018_Improve_LaTeX_flow_1_1, then run:
  git branch -D UmdTask1018_Improve_LaTeX_flow_1_1
✓ Deleted remote branch UmdTask1018_Improve_LaTeX_flow_1_1

### [ ] Split the code from helpers_root/helpers/lib_tasks/lib_tasks_gh.py

### [ ] Find and describe an author's open PRs and branches

- **Type**: feature
- **Importance**: medium
- **Fix complexity**: medium
- **Ready**: no
- **Description**:
  - No tool lists an author's open PRs and local / remote branches in `helpers`,
    `notes`, and `umd_classes` (TBD: its GitHub repo), and their diff vs `master`
- **Solution**:
  - Add `github/gh_author_branches.py` + skill to list them, flag those that differ
    from `master`, and run `/github_pr.describe` on them (TBD: branches with no PR)

## sync_gh_issue_labels.py (BACKLOG)

### [ ] Clean up documentation

In readme and docstring

./dev_scripts_helpers/github/sync_gh_issue_labels.py

->

sync_gh_issue_labels.py

Remove the . and ./ since the Python scripts are executables

## gh_watch (BACKLOG)

### [ ] Extend gh_watch to terminate

i gh_watch

Make it i gh_workflow_list --daemon and make it exit when all the builds are done
and exit with error or not, and send a message

### [ ] Improve gh_watch output

In gh_watch add a "how long ago" besides the age

completed   | status  | workflow           | branch                                           | event        | id          | elapsed | age                  |
----------- | ------- | ------------------ | ------------------------------------------------ | ------------ | ----------- | ------- | -------------------- |
in_progress |         | Claude Code Review | HelpersTask1419_Fix_bug_in_formatting_docstrings | pull_request | 35106466385 | 5m17s   | 2026-09-16T14:08:10Z |
completed   | success | Claude Code Review | HelpersTask1419_Fix_bug_in_formatting_docstrings | pull_request | 35105695911 | 1m26s   | 2026-09-16T14:01:15Z |
completed   | success | Claude Code Review | HelpersTask1419_Fix_bug_in_formatting_docstrings | pull_request | 35105652470 | 50s     | 2026-09-16T14:00:53Z |
completed   | success | Claude Code Review | HelpersTask1419_Fix_bug_in_formatting_docstrings | pull_request | 35102034601 | 1m3s    | 2026-09-16T13:27:30Z |

## run_local_ci.py (BACKLOG)

> run_local_ci.py --pytest_target . --no_master_check

### [ ] Print better the output
- In terms of pytest_failed_multi_build.py by having a
  way to save the output in one place and then read it back
- Print the final result
- Send a message or email?

### [ ] Improve print_master_ci_state.py

### [ ] Improve logging output

Remove the -

12:03:25 - INFO  hdbg.py init_logger:1166                               Saving log to file '/Users/saggese/src/umd_classes1/helpers_root/dev_scripts_helpers/github/run_local_ci.py.log'

Abbreviate INFO -> I
Use an entire line red for ERROR and WARNING

Use only the last part of `hdbg.py init_logger:1166` if it's too long so that the
text is aligned

# DONE
