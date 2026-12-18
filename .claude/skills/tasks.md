# IN PROGRESS

### [.] Add a flow to run agents on GitHub

### [.] Switch task to gh stacked PR flow

https://docs.github.com/en/pull-requests/get-started/about-stacked-prs

- Create a little example

### [.] Improve the Stacked PR Document
- Update the instr.md as PRs are completed, with what was done, name of the PR

- Create a document summarizing the result of the stacked result
  - Branch title, url, base

│  #  │       Branch       │                            PR                            │  Base  │
├─────┼────────────────────┼──────────────────────────────────────────────────────────┼────────┤
│ 1   │ ..._invoke_tasks   │ #1423 — auto-pick suffix in git_branch_create            │ master │
├─────┼────────────────────┼──────────────────────────────────────────────────────────┼────────┤
│ 2   │ ..._invoke_tasks_2 │ #1424 — unit tests for git_*/gh_* tasks                  │ #1423  │
├─────┼────────────────────┼──────────────────────────────────────────────────────────┼────────┤
│ 3   │ ..._invoke_tasks_3 │ #1425 — factor 5 tasks into standalone scripts           │ #1424  │
├─────┼────────────────────┼──────────────────────────────────────────────────────────┼────────┤
│ 4   │ ..._invoke_tasks_4 │ #1426 — unify --repo-short-name/--dry-run, move gh_watch │ #1425  │
├─────┼────────────────────┼──────────────────────────────────────────────────────────┼────────┤
│ 5   │ ..._invoke_tasks_5 │ #1427 — naming audit doc only, no renames                │ #1426  │
├─────┼────────────────────┼──────────────────────────────────────────────────────────┼────────┤
│ 6   │ ..._invoke_tasks_6 │ #1428 — documentation updates                            │ #1427  │
└─────┴────────────────────┴──────────────────────────────────────────────────────────┴────────┘

### [.] /code_task.restack
- Have a mechanism to restack all the PRs by propagating the changes across the stack

# BACKLOG

### [ ] Add a loop around the task list

- We want to have an agent always pushing work from a queue

//### [ ] Merge the files
//
//./helpers_root/dev_scripts_helpers/ai/todo_janitor.template.md
//./helpers_root/todo_janitor.prompt.update_plan.md
//./helpers_root/todo_janitor.README.md
//
//### [ ] Document the flow
//
//- Go to `master`
//
//- Create a `tasks.md` (e.g., from `msml610/prompt.pipeline.review_slides_and_create_chapter.md`) in the
//  task format
//
//- Review the task with
//  ```
//  claude> /code_task.criticize tasks.md
//  ```
//
//- Then kick off the execution
//  ```
//  claude> /code_task.execute_with_stacked_prs tasks.md
//  claude> /code_task.execute_interactively tasks.md
//  ```
//
// /code_task.execute_remotely_with_single_pr tasks.md
//
//- // TODO(ai_gp): Describe the auto task rules
//
//.claude/skills/code_task.rules.md
//.claude/templates/code_task.template.md
//
//- Describe the task skills
//
//> mdm skill l task
//code_task.create_specs_from_todos
//code_task.criticize
//code_task.execute_interactively
//code_task.execute_with_stacked_prs
//
//- Once everything is clear
//
//git_create_issue_and_branch.py --gh_issue_title "Improve msml610/3.2 and 3.3 slides"
//
//Close the wrong PR
//
//gh pr close UmdTask557_Improve_msml6103_2_and_3_3_slides -c "Wrong" --delete-branch
//
//- Explain the /pr.* skills
//
//### Document the flow for
//
///code_task.execute_remotely_with_single_pr
//
//This even creates automatically the issue and branch or one
//can do it manually with:
//
//> git_create_issue_and_branch.py --gh_issue_title "Replace pathlib.Path uses below with os.path" --gh_issue_body_file ./instr.md --submodules --no_abort_if_not_clean

### [ ] Create one or multiple PRs

- Make a decision based on `* Affected repos:` using --submodule depending

### [ ] Inject tasks.md

- The tasks.md should be injected in the repo and updated as we go
- It is deleted before the final merge

### [ ] Create a worktree for subrepo

- Create a worktree
  ```
  SUBREPO_PATH="path/to/subrepo"  # Update this with your subrepo path
  # Update submodules
  git submodule update --init --recursive

  # Create and checkout branch in subrepo
  cd $SUBREPO_PATH
  git branch $FEATURE_NAME
  git checkout $FEATURE_NAME

  echo "✓ Worktree and branches created successfully!"
  echo "Main repo worktree: $WORKTREE_PATH"
  echo "Branch: $FEATURE_NAME (in both repos)"
  ```

### [ ] Finish blog_posts/draft.A_queue_of_AI_coding_agents.md
- Have a thread that looks for TODOs in the code (gp, ai_gp, ai_gp2)
  - Ranks them by "simplicity" and "importance"
  - Create a `plan.janitor.md` with problem, solution, complexity, importance
  - User reviews them and add a [ ] ready

- Another thread picks up the ready ones
  - Create a branch
  - Create a worktree
  - Fix them in that worktree
  - PR
  - Run tests
  - User reviews them and merge

### [ ] Migrate skills to md

Use .claude/commands/<name>.md instead. It is a single file, and it works the same way for you:
- It creates the slash command /<name>.
- The model can call it through the Skill tool. instr, instr2, instr3, and lint already work this way from helpers_root/.claude/commands/.
- It supports the same frontmatter: description, model, allowed-tools, argument-hint.
- Dots in the file name are fine, for example commands/text.humanize.md. Do not use subdirs. They turn into a dir:name namespace.

Current state:
- skills/ has 201 entries. Only 3 skill dirs hold more than SKILL.md:
  - book_chapter.improve_text_tags: has a stray SKILL.md.orig, which is junk.
  - markdown.summarize: has example.md.
  - system.analyze_disk_space_use: has report.template.md.
- The other skills are single-file. They could move to commands/<name>.md.
- The *.rules.md files already sit loose in skills/. They are not skills. They are rule files that skills reference.

Migration cost:
- Many files reference skills/... paths: rules.md, task_instructions.md, hooks/check_file_rules.sh, templates/*, and skills/*.rules.md. I would need to update all of them.
- md.py skill ... assumes the skills/<name>/SKILL.md layout. I would need to change it.
- skill.check_refs and similar skills would also need changes.

Recommended plan:
1. Move single-file skills to commands/<name>.md with git mv.
2. Keep the 2 real multi-file skills in skills/<name>/.
3. Move the *.rules.md files to a rules/ dir, or leave them where they are.
4. Update references, md.py, and the hook.
5. Delete SKILL.md.orig.

Should I do the migration? If yes, tell me what to do with the *.rules.md files.

### [ ] Apply Skills and Rules
- Create a script to apply a skill to a set of files
  - It should apply it calling CC or an LLM (needs API tokens)
  ```
  Apply rule ## Use `typing` Module Style for Type Hints to src/helpers1292/linters2/test/test_lint.py
  ```

> apply_cc_skill.py --skill ... or --rule ... --files ...

- Is there anything already? linters2/lint_cc.py?

- Sometimes we need to dialogue with an agent, other times we just need an LLM

- Apply rules in chunks
  - Extract a chunk of a markdown file
  - Split it in rules (H1, H2)
  - Apply that chunk of rules to a file
  - Use Claude or an LLM

- Sometimes you need an agent since one prompt requires to read another one
  - Simple logic to inline files if they are reachable (recursively)

- Pass multiple prompts to an LLM to apply on the same text
- Need to fix Claude batch mode
- Can we control Claude instead of kicking off

- P1: Do it in parallel?

Fix the output

### [ ] Support parallelizing PRs

- Can it be done through a single CC instance?

### [ ] Unify how skills and rules refer to md sections

- **Type**: improvement
- **Importance**: low
- **Fix complexity**: medium
- **Ready**: yes
- **Description**:
  - Skills and rules refer to a md section in 4 forms, and `## Anchors` in
    `markdown.rules.md` does not say if `<path>#<anchor>` applies to agent files
- **Solution**:
  - Add the ``path `## Header` `` rule to `markdown.rules.md` and update the refs;
    verify with ``git grep -E 'section (_?"|`#|$)' .claude``

# ICEBOX

### [ ] Personal notes on the flow

- Create a list of tasks
  ```
  > rigtodo
  > rigtodo . py --todo ai_gp | tee cfile
  ```

- Review the list of potential tasks
  ```
  > vic
  ```
- Split and do `open cfile`
- Review the issues one by one
- Make sure that `cfile` is the desired one

- Improve
  ```
  # Create instr.md with the instructions
  /code_task.criticize instr.md
  ```

- Create the list of CC tasks from the cfile
  ```
  claude> /code_task.create_specs_from_todos cfile
  ```
- Review and edit `code_task.create_specs_from_todos.cfile.md`
- This is the master list of what needs to be done

#### Local flow

- There are tasks that can / should be run **locally**
  - E.g., run the local regressions, more control
  - Use worktrees

  ```
  > git_create_issue_and_branch.py --gh_issue_title 'Implement TODOs' --gh_issue_body_file instr.md --create_worktree
  > cd /Users/saggese/src/helpers1_worktree_1325; dev_scripts_helpers/thin_client/tmux.py --index 1325
  ```

- Enable CC to commit (needed for local dev)
  src/helpers2/.claude/control_cc_commit.py
  - TODO(gp): Need to overwrite local to allow, does it work

- claude> Implement the GitHub instructions from gh issue view 1325

- Commit after the first PR

- Review

- Run tests that were touched
  ```
  > i git_files --mode test_files --on-one-line --pbcopy
  > pytest_log $(pbpaste)
  #
  > pytest_log $(i git_files --mode test_files --on-one-line --only-print-files | remove_escape_chars.py -i -)
  ```

- .claude/todo_janitor.template.md

#### Cloud flow

- Other tasks can be executed on **GitHub**

  > git_create_issue_and_branch.py --gh_issue_title 'Implement TODOs' --gh_issue_body_file instr.md

  Attach the Git branch and the PR to the issue using a gh comment

  > gh pr comment

  Assign the task to Claude to let it go using the GH actions or use the Desktop

# DONE
