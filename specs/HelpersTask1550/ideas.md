# Docs

- We want to build a GitHub pipeline that automatically merges the output of our
  workflows for AI coding

- All the docs of the GitHub pipeline that merges AI PRs automatically, tracked in
  [#1550](https://github.com/gpsaggese/helpers/issues/1550)

- Given a GitHub repo that uses `helpers` we want to have a procedure / code to
  make the repo AI-friendly from the merging point of view

### Specs

- The process requires several GitHub gates
  1) Compute coverage and make sure that new code is increasing the coverage
  2) Make sure all tests are passing (e.g., by running pytest in the repo for the
    different fast, slow, superslow)
  3) No cosmetic lints from linters
  4) No flaws in the architectural integrity
  5) All Markdown updated
  6) Move the pointers of the sub-repo if all the tests are passing
  ...

- The PR gets auto-merged unless there is something that requires its input or
  because one of those checks are not verified

- Almost all these gates are calling scripts in the repo that perform that function
  - The user should be able to run all these phases locally on the PR or on all the
    code in the repo

### State of the art
- Check the state of the art: is there anything that does this already?
- I read a few articles from Facebook and Anthropic on how they implemented a similar
  system

### CI and Checks

- Workflows:
  - [`fast_tests.yml`](/.github/workflows/fast_tests.yml)
  - [`slow_tests.yml`](/.github/workflows/slow_tests.yml)
  - [`common_run_tests.yml`](/.github/workflows/common_run_tests.yml)
  - [`gitleaks.yml`](/.github/workflows/gitleaks.yml)
- [`all.github_actions.explanation.md`](/docs/build_system/all.github_actions.explanation.md):
  builds of each repo
- [`all.gitleaks_workflow.explanation.md`](/docs/build_system/all.gitleaks_workflow.explanation.md):
  secret scan
- [`all.buildmeister.how_to_guide.md`](/docs/work_organization/all.buildmeister.how_to_guide.md):
  what to do when `master` breaks
- [`gpsaggese.github.io#1025`](https://github.com/gpsaggese/gpsaggese.github.io/issues/1025):
  reorganize how we run tests

### Repo Settings

- [`all.synchronize_gh_settings.how_to_guide.md`](/docs/tools/dev_system/all.synchronize_gh_settings.how_to_guide.md):
  export and apply the settings of a GitHub repo
- [`common_repo_settings.yaml`](/dev_scripts_helpers/github/settings/common_repo_settings.yaml):
  merge settings and branch protection

### PR Review and AI Agents

- Workflows:
  - [`claude-code-review.yml`](/.github/workflows/claude-code-review.yml)
  - [`claude.yml`](/.github/workflows/claude.yml)
- [`all.review_pr.how_to_guide.md`](/docs/coding/all.review_pr.how_to_guide.md):
  review a PR
- [`all.use_github.how_to_guide.md`](/docs/work_organization/all.use_github.how_to_guide.md):
  issues, PRs, and labels
- [`all.task.how_to_guide.md`](/docs/tools/ai/all.task.how_to_guide.md): delegate
  tasks to AI agents
- [`all.create_pr_with_claude_code.how_to_guide.md`](/docs/tools/ai/all.create_pr_with_claude_code.how_to_guide.md):
  from task to PR
- Rules and skills:
  - [`github_pr.rules.md`](/.claude/skills/github_pr.rules.md)
  - [`github_pr.get_ready_to_merge`](/.claude/skills/github_pr.get_ready_to_merge/SKILL.md)
  - [`github_pr.pass_ci_tests`](/.claude/skills/github_pr.pass_ci_tests/SKILL.md)
  - [`task.execute_with_stacked_prs`](/.claude/skills/task.execute_with_stacked_prs/SKILL.md)

### Background in `umd_classes`

- [`Codebase_automerge.md`](https://github.com/gpsaggese/gpsaggese.github.io/blob/master/research/ideas/Codebase_automerge.md):
  research idea on merging stacked PRs in order
- AI software engineering book:
  - Chapter 15, "GitHub Projects and Workflows", in
    [`Lesson15.01_GitHub_Projects_and_Workflows.smd`](https://github.com/gpsaggese/gpsaggese.github.io/blob/master/book_AI_Software_Engineering/lectures_source/Lesson15.01_GitHub_Projects_and_Workflows.smd):
    merging a stack, GitHub Actions, and branch protection
  - Chapter 16, "Reviewing Pull Requests", and chapter 18, "Setting CI/CD", in
    [`book_map.md`](https://github.com/gpsaggese/gpsaggese.github.io/blob/master/book_AI_Software_Engineering/book_map.md):
    the gates that a PR must pass
