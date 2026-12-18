# BACKLOG

### [ ] Run the flow in docs/planning/all.plan_work.how_to_guide.md

- Propose how to run the workflow docs/planning/all.plan_work.how_to_guide.md on the
  idea in dev_scripts_helpers/repo_checks/idea.md

#### 1. Define

[x] claude> /research_idea.format $P/idea.md          # review the diff, skip if the template does not fit a tool idea
[x] claude> /sw_project.write_prd $P/idea.md             # new docs/01-prd.md
[x] claude> /text.criticize $P/docs/01-prd.md

claude> /sw_project.write_design $P/docs/01-prd.md   # update 02/02.1/03 in place, do not rewrite
claude> /text.criticize $P/docs/02-design.architecture.md
- Tell write_design to keep D1 to D13 and add new decisions for the check_code.py entry point, --config, and LLM checks.
- Gates: you approve the PRD scope and the design.

#### 2. Plan

claude> /sw_project.create_plan $P/docs/02-design.architecture.md   # new docs/04-plan.md
claude> /code_task.criticize $P/docs/04-plan.md
claude> /code_task.create_plan_for_feature $P/docs/04-plan.md PR_A1   # regenerates 05-tasks.md
claude> /code_task.criticize $P/docs/05-tasks.md
- 05-tasks.md already exists. Check its git diff so the PR1 to PR5 specs are not lost.
- Gates: a teammate OKs 04-plan.md, and you confirm 05-tasks.md.

#### 3. Build

- PR1 (repo_check_utils.py, selectors, git queries) blocks PR2 to PR4. Run it with /code_task.execute_interactively.
- Run PR2 to PR4 with /code_task.execute_with_stacked_prs.
- PR3 to PR5 also touch class_project/, which is the umd_classes repo. A stack cannot span repos, so split those into their own PRs.
- You commit between skills. I never commit or merge.

#### 4. Test, document, close (per PR)

claude> /testing.write_unit_tests <script>
claude> /github_pr.pass_local_tests
claude> /github_pr.pass_ci_tests
claude> /github_pr.get_ready_to_merge
claude> /github_pr.write_title_and_description
claude> /readme_file.create <script>        # after the last PR: /readme_dir.create $P
claude> /sw_project.update_progress PR1        # after each merge, creates 07-progress.md

- [x] Merge and remove skills from .claude/skills/github_pr.cosmetic_check/SKILL.md
- [x] Add **Fix** to dev_scripts_helpers/repo_checks/check_list.md with an
  explanation of how the check can be fixed
- [x] Add to dev_scripts_helpers/repo_checks/check_list.md a table like 

| Action                   | Check    | What it checks                           |
| :----------------------- | :------- | :--------------------------------------- |
| `file_size`              | `CHK7.1` | no file over `--max_size_kb` (512)       |

### [ ] How to Summarize a PR
`/github.describe_pr_for_review`
`/github.describe_pr`

### [ ] How to Review a Google Doc or a Markdown

# DONE
