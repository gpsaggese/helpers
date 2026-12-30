# Process Notes for Issue 1140

- Log of what is unclear, wrong, contradictory, or missing in the guide and the
  skills, found while taking `set_perms.py` through them
- Issue:
  [gpsaggese.github.io#1140](https://github.com/gpsaggese/gpsaggese.github.io/issues/1140)

## Fix First

1. [`N3`](#n3-the-first-command-of-the-guide-would-damage-ideamd):
   `docs/planning/all.plan_work.how_to_guide.md:258` starts with
   `/research_idea.format`, which would replace a software `idea.md` with a research
   template. Fix: mark the command as only for research ideas, and add a template for
   software ideas
2. [`N1`](#n1-the-branch-prefix-points-to-the-wrong-repo):
   `helpers/lib_tasks/lib_tasks_gh.py:1089` adds a bare issue number to the PR, so an
   issue of another repo links to the wrong item in `helpers`. Fix: find the repo
   from the branch prefix, and write `<OWNER>/<REPO>#<NUM>`
3. [`N19`](#n19-when-to-update-the-progress-log):
   `.claude/skills/sw_project.update_progress/SKILL.md:25` stops if the PR is not
   merged, but the guide wants the log updated inside that same PR. Fix: run the
   skill before the merge, so that the tick reaches `master` with the merge
4. [`N18`](#n18-the-specs-dir-is-lost-after-the-first-version-branch):
   `.claude/skills/sw_project.update_progress/SKILL.md:19` finds the specs dir from
   the branch name, which fails on `master` and on the branch of a new issue. Fix:
   pass `<SPECS_DIR>` in every command of the guide
5. [`N8`](#n8-the-gates-have-no-position-and-no-approver):
   `docs/planning/all.plan_work.how_to_guide.md:264` lists the gates after all the
   commands, with no position and no approver. Fix: write each gate right after its
   command, with who approves and where

## How to Read the Notes

- Status of a note:
  - `hit`: it already affected this project
  - `ahead`: found by reading the later steps, not run yet
- Line numbers are those of `helpers` at commit `d1256771`
- Short names of the files:
  - `guide`: `docs/planning/all.plan_work.how_to_guide.md`
  - `sw_project.rules`: `.claude/skills/sw_project.rules.md`
  - `<skill>`: `.claude/skills/<skill>/SKILL.md`

## Found Before the PRD

### `N1` (The Branch Prefix Points to the Wrong Repo)

- **Status**: `hit`
- **Files**:
  - `.claude/skills/github.rules.md:22-25`
  - `.claude/skills/github_pr.rules.md:197-208`
  - `helpers/lib_tasks/lib_tasks_gh.py:829-867` and `:1089-1092`
- **What happened**:
  - The rules map `HelpersTask` to `gpsaggese/helpers`, and `UmdTask` to
    `gpsaggese/gpsaggese.github.io`
  - Our branch and specs dir say `HelpersTask1140`, but the issue is in
    `gpsaggese.github.io`
  - `helpers#1140` exists: it is an unrelated merged PR. So a lookup does not fail,
    it returns the wrong item
  - From the code, not run:
    - `invoke gh_create_pr` adds a bare `#1140` to the PR body, which in `helpers`
      links to that PR
    - `git_create_issue_and_branch.py --gh_issue_id 1140`, run in `helpers`, names
      the branch after that PR
  - The right form is already in `.claude/skills/github_project.rules.md:103`: a PR
    in `helpers` named `UmdTask1018_...`
  - The issue body itself gives the dir name `specs/HelpersTask1140_...`
- **Suggested fix**:
  - Process: say in `sw_project.rules` section _"Keep All the Docs in One Dir"_ that
    the prefix is the one of the repo of the issue, not of the code
  - Tool: `gh_create_pr` gets the repo from the prefix, and writes
    `<OWNER>/<REPO>#<NUM>`
  - This project: rename the branch and the dir to
    `UmdTask1140_Sync_project_permissions`, if GP agrees. Otherwise, write the full
    issue URL in every PR
- **Decision**: keep `HelpersTask1140` until GP decides. Always write the full link
  to the issue

### `N2` (The Place of `idea.md` Does Not Exist in the Default Layout)

- **Status**: `hit`
- **Files**:
  - `sw_project.rules:16`, `:61-63`, and `:102`
  - `guide:258-259`, `:394`, and `:418`
- **What happened**:
  - The rules put `idea.md` in "the root of the project, not in `<SPECS_DIR>`"
  - That works for the layout `<project>/specs/`
  - With the default layout `specs/<ISSUE_NAME>/` there is no project dir, so there
    is no root to put it in. Our `idea.md` is in the specs dir
  - The same rules (line 16) and the guide (line 394) say that all the docs live in
    one specs dir
  - The existing projects do not agree:
    - `dev_scripts_umd_classes/project_automation/idea.md`: root of the project
    - `research/Noesis/docs/idea.md`: docs dir
    - `specs/HelpersTask1550/ideas.md`: specs dir, with another name
    - `specs/HelpersTask1465/`: no file, the idea is the GitHub issue
- **Suggested fix**:
  - `idea.md` goes in `<project>/` with the layout `<project>/specs/`, and in the
    specs dir with the layout `specs/<ISSUE_NAME>/`
  - This project: leave `idea.md` where it is

### `N3` (The First Command of the Guide Would Damage `idea.md`)

- **Status**: `hit`, command not run
- **Files**:
  - `guide:258` and `:418`
  - `research_idea.format:18-28`
  - `.claude/skills/research_idea.rules.md:44-46`
  - `.claude/rules.md:231-235`
- **What happened**:
  - The guide starts with `/research_idea.format <project>/idea.md`
  - The skill replaces the content of the file with research sections (`Core Idea`,
    `Formalization`, `Research Topics`, `References`), and allows no other section
  - Our `idea.md` has `Scope`, `Roles`, `Interface`, `Safety and Errors`, and
    `Acceptance Criteria`: they have no place in that template
  - `.claude/rules.md` uses the template only for `research/ideas/*.md`
- **Suggested fix**:
  - Mark the command as "only for a research idea"
  - Add a template `docs/planning/template/idea.md` for a software idea
- **Decision**: skip the command

### `N4` (No Rule on Real People in the Docs of a Public Repo)

- **Status**: `hit`
- **Files**:
  - `sw_project.rules:381-382`
  - `specs/HelpersTask1140_Sync_project_permissions/idea.md`
- **What happened**:
  - The only rule on private data is in the section on the progress log. Nothing
    covers the idea, the PRD, the design, or the tests
  - `idea.md` is on `master` of a public repo, and names two real GitHub logins with
    the project they belong to
- **Suggested fix**:
  - Move the rule to `# Project Docs`, and add: in a public repo, no real email,
    login, or access of a person in any doc or test. Use made-up people
  - This project: replace the two logins with "two assignees", if GP agrees. The old
    text stays in the Git history
- **Decision**: do not edit `idea.md`, and do not repeat the logins in the PRD. GP is
  asked about them
- **Update**: GP agreed, and PR 1556 replaces the two logins with "two assignees"

### `N5` (No Way to Pass an Older PRD Draft)

- **Status**: `hit`
- **File**: `sw_project.write_prd:4` and `:12-25`
- **What happened**:
  - The skill takes `<IDEA> [<SPECS_DIR>]`, and reads only the docs in the specs dir
  - We have an older PRD in another place, and it disagrees with `idea.md`
  - Nothing says which one wins, or to list the differences before writing
- **Suggested fix**: add an optional `<OLD_PRD>` input, and a step: list the
  differences, the idea wins, ask about the rest

### `N6` (When Do the Requirement Ids Become Stable)

- **Status**: `hit`
- **File**: `sw_project.rules:182`
- **What happened**:
  - An id is never reused and never renumbered, but the rule does not say from when
  - The old PRD has `R1`-`R15` on a branch that was never merged, and `idea.md`
    replaces several of them
- **Suggested fix**: ids are stable from the merge of the PRD. With this rule, our
  new PRD starts again from `R1`
- **Decision**: the new PRD starts from `R1`

### `N7` (The Numbers of the Open Questions Are Not Stable)

- **Status**: `hit`
- **Files**:
  - `sw_project.rules:186` and `:282`
  - The old command plan, a draft that is not in the repo
- **What happened**:
  - Requirements and decisions have stable ids, open questions have only a number
  - The command plan says to add short names "per answer 1", but in the old PRD the
    short names are question 13
  - It says that questions 1 and 2 are answered, but the PRD does not have the
    answers. The PRD on the branch in `gpsaggese.github.io` is the same file
- **Suggested fix**: use stable ids `Q<N>`. Keep an answered question, with its
  answer and a link to the requirement that it changed

### `N8` (The Gates Have No Position and No Approver)

- **Status**: `hit`
- **File**: `guide:107-111`, `:256-267`, and `:272-285`
- **What happened**:
  - Define lists five commands, then three gates. It does not say after which command
    each gate comes
  - Only the gate on `04-plan.md` says who approves ("Teammate OK")
  - Nothing says where to record that a gate was passed
- **Suggested fix**: write each gate right after its command, with the approver and
  the place of the approval, e.g., a comment in the issue
  - _"Pick the idea"_: before `/sw_project.write_prd`
  - _"Approve the scope"_: after `/text.criticize` on `01-prd.md`
  - _"Approve the design"_: after `/text.criticize` on `02-design.architecture.md`

### `N9` (`Generated by` Lines and Projects With No AI Attribution)

- **Status**: `hit`, it matters from the next step
- **Files**:
  - `sw_project.rules:164-170`
  - `.claude/skills/skill_runtime.rules.md:188-207`
- **What happened**:
  - Every doc that a skill creates must start with `Generated by <SKILL_FILE>`
  - Our project has the rule "no AI attribution". Nothing says if the line counts
- **Suggested fix**: say that the line is provenance, not attribution, and is
  independent of the rule on commits and PRs
- **Decision**: keep the line in the docs. "No AI attribution" is for commits and PRs

## Found by Reading Ahead: Define

### `N10` (The Specs Dir Needs an Issue That No Step Creates)

- **Status**: `ahead`
- **Files**:
  - `guide:134-139` and `:253-267`
  - `sw_project.write_prd:17` and `:57`
- **What happened**:
  - The PRD goes by default in `specs/<ISSUE_NAME>/`, so the issue must exist first
  - _"The Loop"_ opens the issue after the design, the Define commands do not mention
    it, and `write_prd` must not create it
  - We were fine only because GP had already opened the issue
- **Suggested fix**: make "open the project issue" the first step of Define

### `N11` (No Way to Link a File of Another Repo)

- **Status**: `hit`, while writing the PRD
- **Files**:
  - `.claude/skills/markdown.rules.md:356-360`
  - `docs/planning/project_list.md:27-41`
- **What happened**:
  - A link is a path from the root of the repo of the doc, and never a GitHub URL
  - Our PRD is in `helpers`, and its main input is `research/contributors.md` of
    `gpsaggese.github.io`. `/research/contributors.md` does not exist in `helpers`
  - The rule covers only a file in a submodule, not a file in the outer repo
  - `project_list.md` has the same problem: it is in `helpers`, and links
    `/helpers_root/...` and `/research/Noesis/`, which do not exist there
- **Suggested fix**: use the full GitHub URL for a file of a repo that is not a
  submodule of the repo of the doc
- **Decision**: `01-prd.md` uses the full GitHub URL for `contributors.md`, against
  the rule, since no link that follows the rule works

### `N12` (No Skill Reviews the PRD Against the Idea)

- **Status**: `hit`, while reviewing the PRD
- **File**: `guide:260` and `text.criticize:7-13`
- **What happened**:
  - The guide reviews the PRD with `/text.criticize`, which looks for factual errors
    and clarity
  - It does not check that the PRD covers `idea.md`, that a test can check each
    requirement, or that nothing contradicts the idea
- **Suggested fix**: add a `/sw_project.criticize` skill with these checks, or add
  them to `/text.criticize` for a project doc
- **Update**:
  - The skill asks for factual errors that are "absolutely certain". The gaps that
    are most dangerous here (e.g., the owner of a folder, bots, how to compare
    emails) are missing requirements, not errors
  - Aahan found five such gaps by hand before the review

### `N13` (The Output File of the Review)

- **Status**: `hit`, while reviewing the PRD
- **Files**:
  - `text.criticize:56` and `:70`
  - `.claude/skills/cfile.rules.md:27`
  - `.claude/skills/skill_runtime.rules.md:149-150`
- **What happened**:
  - The skill saves a cfile as `.md`, the cfile rules say `.cfile`
  - Every project has a `01-prd.md`, so two projects write the same
    `text.criticize.01-prd.md`
  - The file goes in the current dir, and Git does not ignore it: `git add -A` would
    publish it
- **Suggested fix**:
  - Use `.cfile`
  - Put the numbered project docs in the list of names that many dirs share
  - Add `text.criticize.*` and `task.criticize.*` to `.gitignore`
- **Update**: `text.criticize.01-prd.md` is in the root of the repo, untracked and
  not ignored

### `N14` (No Step Creates the `README.md` of the Specs Dir)

- **Status**: `hit`, while writing the PRD
- **Files**:
  - `guide:419`
  - `sw_project.write_prd:44`, `sw_project.write_design:93`, and
    `sw_project.create_plan:71`
  - `sw_project.rules:64` and `:101`
- **What happened**:
  - The guide says that `/sw_project.write_design` writes it
  - The three skills only add a row, "if the file exists"
  - `sw_project.rules` uses `README.md` for two files: the one in the root of the
    project, and the index of the specs dir
- **Suggested fix**: `/sw_project.write_prd` creates the index from the template
- **Update**: `/sw_project.write_prd` ran and skipped its index step, since the specs
  dir has no `README.md`

### `N15` (The Set of Docs to Start With)

- **Status**: `ahead`
- **Files**: `guide:408-409`, `guide:113-130`, and `sw_project.rules:58-59`
- **What happened**:
  - One section says to start with `04-plan.md`, `07-progress.md`, and
    `08-how_we_work.md`, and to add the others only when needed
  - The flow and the commands start with the PRD and the design
- **Suggested fix**: say which projects can skip the PRD and the design

## Found by Reading Ahead: Plan, Build, and Close

### `N16` (`/task.criticize` Does Not Fit `04-plan.md`)

- **Status**: `ahead`
- **Files**: `guide:275` and `task.criticize:34-36` and `:51-52`
- **What happened**:
  - The skill updates the `### Repo` checklist of the plan. The template of
    `04-plan.md` has no such section
  - It writes its output in the format of a task plan, not as a list of findings
- **Suggested fix**: for `04-plan.md`, write a list of findings, and skip the `Repo`
  checklist

### `N17` (The Version Is Read as the Plan File)

- **Status**: `ahead`
- **Files**: `guide:278` and `task.create_plan_for_feature:4` and `:17-21`
- **What happened**: the guide passes `04-plan.md v0.1`, but the second argument in
  the hint is `[<PLAN_FILE>]`
- **Suggested fix**: change the hint to
  `<FEATURE_DESCRIPTION> [<VERSION>] [<PLAN_FILE>]`

### `N18` (The Specs Dir Is Lost After the First Version Branch)

- **Status**: `ahead`
- **Files**:
  - `task.execute_interactively:70-95`
  - `sw_project.update_progress:19-21`
  - `guide:370`
  - `sw_project.rules:17-21`
  - `specs/HelpersTask1465/08-how_we_work.md:33`
- **What happened**:
  - The default specs dir comes from the name of the current branch
  - `/task.execute_interactively` creates a new issue for the task file, so its
    branch has another number, and the default points to a dir that does not exist
  - `/sw_project.update_progress PR_A1` runs after the merge. On `master` there is no
    issue in the branch name
  - It is not clear if there is one issue per project, per version, or per PR. The
    example project uses one per PR
- **Suggested fix**:
  - Pass `<SPECS_DIR>` in every command of the guide
  - Say which issues a project has, and when to pass `--gh_issue_id`

### `N19` (When to Update the Progress Log)

- **Status**: `ahead`
- **Files**:
  - `guide:192`, `:212`, and `:363-389`
  - `sw_project.update_progress:25-28` and `:79-80`
  - `sw_project.rules:338`
- **What happened**:
  - The guide says to update the log in the PR that finishes the task, before
    _"Review and Merge"_
  - The skill stops if the PR is not merged, and then says that the update is
    committed in that same PR. Both cannot be true
- **Suggested fix**: run the skill in the PR, before the merge. The tick `[x]` then
  reaches `master` only with the merge, so the rule "checked means merged" holds

### `N20` (The Phases Do Not Match the Workflows)

- **Status**: `ahead`
- **File**: `guide:103-107` and `:251-389`
- **What happened**:
  - The flow has four phases: Define, Plan, Build, Close
  - _"Workflows"_ has seven sections, and none is called Close
- **Suggested fix**: group the last four sections under Build and Close, in the order
  in which they run

### `N21` (The Example Project Does Not Follow the Rules)

- **Status**: `ahead`
- **Files**:
  - `guide:172` and `:236-243`
  - `sw_project.rules:85-88`
  - `specs/HelpersTask1465/`
- **What happened**:
  - The example has one `05-tasks.md` and many `06-spec.PR_*.md`. The rules want one
    task file per version, and say that slot `06` is not used
  - The name of its dir has no description
- **Suggested fix**: say in the guide which parts of the example are old, or migrate
  it

### `N22` (`.claude/rules.md` Has the Old Paths)

- **Status**: `ahead`
- **File**: `.claude/rules.md:108-126`
- **What happened**:
  - It lists `docs/01-prd.md`, `docs/04-plan.md`, and so on. The docs moved to
    `<SPECS_DIR>`
  - It does not list `idea.md`
- **Suggested fix**: use `<SPECS_DIR>/01-prd.md`, and add `idea.md`

### `N23` (No Step Adds the Project to the Project List)

- **Status**: `ahead`
- **Files**: `docs/planning/project_list.md:23` and `guide:248-249`
- **What happened**:
  - The list wants a new row in the PR that adds a project
  - No command and no skill mentions it, so it is easy to miss
- **Suggested fix**: add the step to `/sw_project.write_prd`

## Found While Writing the PRD

### `N24` (The Skill Says Both to Stop and to Go On)

- **Status**: `hit`
- **File**: `sw_project.write_prd:27-32`
- **What happened**:
  - One bullet says not to write the PRD if something is unclear, and to wait for the
    answers. The next one says to put each unresolved item in "Open Questions"
  - The skill has no option for a user who is away. We wrote the PRD only because
    Aahan said to put every unclear point in the questions
- **Suggested fix**:
  - Stop only if the goal or the users are unclear. Everything else is a question
  - Support `--no_confirm`, as in `.claude/skills/skill_runtime.rules.md`

### `N25` (An Open Question Has No Format)

- **Status**: `hit`
- **Files**: `docs/planning/template/01-prd.md:43-46` and `sw_project.rules:186-187`
- **What happened**:
  - The template has one line per question, with no recommendation and no risk
  - Aahan had to ask for both. Without them, the approver of the scope has to do
    the analysis again
- **Suggested fix**: add `**Recommendation**` and `**Risk**` to each question in the
  template

### `N26` (Decisions and Facts to Check Are in the Same List)

- **Status**: `hit`
- **Files**: `docs/planning/template/01-prd.md:43-46` and
  `sw_project.write_prd:31-32`
- **What happened**:
  - `idea.md` has a list "To Verify During Implementation", on what the APIs can do
  - The PRD has no place for it. Questions 15 and 16 need a check of an API, and most
    of the others need a decision of GP
  - Two requirements depend on these checks, so "during implementation" is too late
- **Suggested fix**: add a section `## To Verify` to the template, with the
  requirement that depends on each check, and do the checks before the design

### `N27` (Is the Command Line Product or Design)

- **Status**: `hit`
- **Files**: `sw_project.rules:185` and `sw_project.write_prd:55` and `:65`
- **What happened**:
  - The PRD must not contain design, but nothing says if the options of a command
    count as design
  - The PRD names the options that `idea.md` fixes (e.g., `--dry_run`), since a user
    sees them and a test needs them. It leaves out the location of the code and the
    code to reuse
- **Suggested fix**: say that what a user types and reads is product, and that
  modules, classes, and libraries are design

### `N28` (The Verification List of the Skill Is Too Short)

- **Status**: `hit`
- **File**: `sw_project.write_prd:59-66`
- **What happened**:
  - The list passes also for a PRD that misses a part of the idea, contradicts it,
    has broken links, or has no `Generated by` line
- **Suggested fix**: add these checks:
  - Each section of the idea is a requirement, a non-goal, a constraint, or a
    question
  - Each link and anchor works
  - The `Generated by` line is there
  - No real email or login is in the file

## Found While Fixing, Committing, and Reviewing the PRD

### `N29` (No Way to Record a Correction of the Idea)

- **Status**: `hit`
- **Files**: `sw_project.rules:172-187` and `sw_project.write_prd:20-32`
- **What happened**:
  - `idea.md` says to log in "as the owner of the folders". GP can be only an editor
    of a folder, so the PRD now says something else
  - The idea is the source of truth, but nothing says how to record that the PRD
    corrects it, or who updates it
- **Suggested fix**: add a section `## Differences From the Idea` to the PRD
  template, with the reason and the person who approved each one

### `N30` (A Later Requirement Breaks the Order of the Ids)

- **Status**: `hit`
- **File**: `sw_project.rules:178-182`
- **What happened**:
  - Ids are never renumbered, and requirements are grouped by topic
  - A requirement added after the first draft then sits out of order: `R22` comes
    before `R20`
- **Suggested fix**: say that the order in the file is by group, and that a gap or a
  jump in the ids is fine

### `N31` (The Output of `/text.criticize` Has No Index)

- **Status**: `hit`
- **File**: `text.criticize:55-68` and `:76-79`
- **What happened**:
  - The skill asks the user to choose the fixes "using the index", but the format has
    no index. We added `C1`, `C2`, and so on to each message
  - The format has `<file>:<line>:1`, the example has `<file>:<line>`
- **Suggested fix**: add an id to the format, and correct the example

### `N32` (The Commit Gates Do Not Run as Written)

- **Status**: `hit`
- **Files**:
  - `CLAUDE.md`, section _"Commit Gates"_
  - `dev_scripts_helpers/git/git_hooks/pre-commit.py`
- **What happened**:
  - `CLAUDE.md` says that `git commit` runs the gates, but this clone has no Git hook
    installed
  - `pre-commit.py` is not in the path. We ran it with its full path
  - It stops at `ruff_format`, since `ruff` is not in the thin venv, also for a
    commit with only a markdown file. We ran the gates after it one by one: they pass
- **Suggested fix**:
  - Say in `CLAUDE.md` how to install the hooks and to activate the venv
  - Skip the Python gates when no Python file is staged

### `N33` (Can an Agent Commit Between Two Skills)

- **Status**: `hit`
- **Files**:
  - `guide:303-311`
  - `docs/tools/ai/all.task.how_to_guide.md:17-46`
- **What happened**:
  - The guide says to commit between two skills, but not who does it
  - The other guide says that a global hook blocks every commit of an agent until the
    user authorizes it, and that in the interactive flows the user commits
  - Aahan asked for the commit, and nothing blocked it. We did not check why
- **Suggested fix**: say who commits in the Define and Plan phases, and add a command
  that checks if the block is active

### `N34` (Two Styles of Commit Message)

- **Status**: `hit`
- **Files**: `.claude/skills/git.rules.md:7-24` and
  `.claude/skills/github_pr.rules.md:18`
- **What happened**:
  - The rules want `docs(specs): ...`, the recent commits on `master` are
    `HelpersTask1465: ...`
  - The commit must have the issue number, but no rule says where, or how to write an
    issue of another repo. We used a last line with the full link
- **Suggested fix**: choose one style, and add an `Issue: <URL>` footer to the rules

## Found While Opening the PR From a Fork

- PR: https://github.com/gpsaggese/helpers/pull/1556

### `N35` (No Doc on the Fork Flow)

- **Status**: `hit`
- **Files**:
  - `docs/work_organization/all.organize_your_work.how_to_guide.md:103-104`
  - `guide:19-21`
- **What happened**:
  - One line says to use a fork without write access. No doc has the commands
  - The guide says that the fork flow is in the docs of each repo, but `helpers` has
    none
  - What worked: `git push <URL of the fork> <BRANCH>`, then `gh pr create --draft
    --repo gpsaggese/helpers --head <USER>:<BRANCH>`
- **Suggested fix**: add a how-to guide with these commands, and link it from the
  guide

### `N36` (The Tools and the Skills Push Only to `origin`)

- **Status**: `hit`, the tools were not run
- **Files**:
  - `dev_scripts_helpers/git/git_branch_create.py:203`
  - `dev_scripts_helpers/git/git_create_issue_and_branch.py:317`
  - `helpers/lib_tasks/lib_tasks_gh.py:1103-1109`
- **What happened**:
  - They push to `origin`, which is `gpsaggese/helpers`. A contributor with only read
    access cannot use them
  - `gh_create_pr` has no option for the head repo
- **Suggested fix**: add an option for the fork, or find it when the user cannot push
  to `origin`

### `N37` (Stacked PRs Do Not Work From a Fork)

- **Status**: `ahead`, it matters in the Build phase
- **Files**:
  - `task.execute_interactively:133-140`
  - `task.execute_with_stacked_prs:79-80`
- **What happened**:
  - Each PR has the previous branch as base. The base of a PR must be a branch of
    `gpsaggese/helpers`, and our branches are only in the fork
  - The guide does not say which execution mode works without write access
- **Suggested fix**: without write access, use
  `/task.execute_interactively --commits`, or open one PR at a time after the
  previous one is merged. Or give write access

### `N38` (The AI Review Is Green but Does Not Run on a Fork)

- **Status**: `hit`
- **File**: `.github/workflows/claude-code-review.yml:38`
- **What happened**:
  - The check `claude-review` passed in about 10 seconds, with every review step
    skipped: the log has `allow_fork_prs: false` and an empty token
  - A reviewer sees a green check and can think that the PR was reviewed
- **Suggested fix**: for a PR from a fork, skip the job so that the check shows
  "skipped", and say in the guide to run `/code-review` by hand

### `N39` (A Draft PR Does Not Ask Anybody to Approve the Gate)

- **Status**: `hit`
- **Files**: `.github/CODEOWNERS` and `guide:264-267`
- **What happened**:
  - `CODEOWNERS` gives every file to GP, but the draft PR has no reviewer requested
  - The gate "Approve the scope" waits for GP, and GP is not asked
- **Suggested fix**: say in the guide how to ask for a gate, e.g., a comment in the
  issue or a message to the approver

### `N40` (The Merge Script Refuses a PR From a Fork)

- **Status**: `ahead`
- **File**: `docs/tools/git/all.git_manual_flow.how_to_guide.md:236`
- **What happened**: `git_pr_merge.py` refuses a PR from a fork, and no doc says what
  to do instead
- **Suggested fix**: say that GP merges a PR from a fork on GitHub

## Found While Applying the Answers of GP

### `N41` (The Answers Are in Places That Do Not Last)

- **Status**: `hit`
- **Files**:
  - `guide:60-62` and `:68`
  - `sw_project.rules:414-423`
- **What happened**:
  - GP answered six questions in a PR comment and others on Slack. The guide says
    that both are ephemeral and to copy what matters to the right place
  - The place for a decision is `03-decisions.md`, but `/sw_project.write_design`
    creates that file, after the gate _"Approve the scope"_
  - So the PRD has the results, but not who decided, when, and why. E.g., "no list of
    refused projects" is only a non-goal
- **Suggested fix**: create `03-decisions.md` together with the PRD, or add a section
  `## Decided Questions` to the template of the PRD, with the answer, the date, and a
  link

### `N42` (The Numbers of the Answers Are Not Those of the PRD)

- **Status**: `hit`, see also `N7`
- **Files**: the description of PR 1556 and `sw_project.rules:186`
- **What happened**:
  - The PR description lists six decisions as 1 to 6, with the number of the PRD in
    brackets. GP answered with 1 to 6, so "3. No project" is question 3 only by
    chance, and "1." is question 14
  - After the answers, the PRD has no question numbers, so the PR description points
    to questions that do not exist
- **Suggested fix**: use one id everywhere, e.g., `Q14`, also in the PR description.
  Update the description when the questions are closed

### `N43` (An Answer Is Not an Approval)

- **Status**: `hit`, see also `N8`
- **File**: `guide:264-267`
- **What happened**:
  - GP answered the questions, but did not tick _"Approve the scope"_ and did not
    review the PR. The PRD then changed, so GP has not seen the final text
  - The guide does not say if the answers pass the gate, or if GP must read the PRD
    again
- **Suggested fix**: say that a gate is passed only with an explicit approval of the
  last commit, e.g., a review on the PR

### `N44` (A Silent Default Becomes a Requirement)

- **Status**: `hit`
- **Files**: `sw_project.rules:186` and `sw_project.write_prd:31-32`
- **What happened**:
  - Of 22 questions, GP answered some, and the others became requirements since GP
    did not object. No rule says that silence is an answer, or after how long
  - Nothing in the PRD shows which requirements GP decided and which are only
    defaults
- **Suggested fix**: say in the guide when a default is accepted, and mark these
  requirements until the approver reads them

### `N45` (`idea.md` and the PRD Repeat the Same Facts)

- **Status**: `hit`, see also `N29`
- **Files**: `sw_project.rules:62` and `sw_project.write_prd`, section _"Write the
  PRD"_
- **What happened**:
  - The answers changed the same facts in both files: the table file, the logins, the
    confirmations, the bots, and the stops. `idea.md` has an interface, safety rules,
    and TODOs, so it is almost a second PRD
  - The rules say to point to the idea instead of copying it, but not what to do when
    the idea changes after the PRD
- **Suggested fix**: freeze `idea.md` after the PRD and record the differences in the
  PRD, or keep in `idea.md` only the problem and the reason

### `N46` (No Check of the Requirements Against the Real Data)

- **Status**: `hit`
- **File**: `sw_project.write_prd`, section _"Verification"_
- **What happened**:
  - Two new rules do not fit the real table: one row has two GitHub logins, so every
    run would stop, and the bot has no row, so the first update would remove it
  - No step asks for this check. It was found by counting the rows of the table, and
    it is now in the TODOs of `idea.md`
- **Suggested fix**: add to the verification list of the skill "the real input
  satisfies the requirements, or a TODO says what to fix"

### `N47` (Write Access Given in the Middle of the Work)

- **Status**: `ahead`, see also `N36` and `N37`
- **What happened**:
  - The branch and the PR started from a fork. Now there is write access to
    `helpers`, so the tools and the stacked PRs can work, but the PRD branch is only
    in the fork
  - The guide does not say whether to move the work or to finish it on the fork
- **Suggested fix**: finish the open PR on the fork, and start the next branch in
  `helpers` after the merge
