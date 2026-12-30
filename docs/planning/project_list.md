# Project List

## Summary

- This document lists the projects in this repo that follow
  [`docs/planning/all.plan_work.how_to_guide.md`](/docs/planning/all.plan_work.how_to_guide.md)
- A project is in the list if its specs dir has at least one doc of the doc set
  - The specs dir is `specs/<ISSUE_NAME>/` or `<project>/specs/`, per
    [`.claude/skills/sw_project.rules.md`](/.claude/skills/sw_project.rules.md#keep-all-the-docs-in-one-dir)
  - Older projects use `<project>/docs/`
  - `01-prd.md`
  - `02-design.architecture.md` and `02.<N>-design.<component>.md`
  - `03-decisions.md`
  - `04-plan.md`
  - `07-progress.md`
  - `08-how_we_work.md`
- The docs of every project use the fixed slot numbers of
  [`.claude/skills/sw_project.rules.md`](/.claude/skills/sw_project.rules.md#name-the-docs-with-a-slot-number)
  - A missing doc leaves its slot empty
  - `README.md` and the docs that are not in the doc set have no number
- The docs are found by file name: the content was not checked against
  `.claude/skills/sw_project.rules.md`
- Add a row in the same PR that adds a project or a doc to a project

## Projects

### Full Doc Set

- [`research/Noesis/`](/research/Noesis/)
  - Has the plan, the progress log, the decisions log, and the meta-doc
  - Is the example used in the guide
  - Index of the docs:
    [`research/Noesis/docs/README.md`](/research/Noesis/docs/README.md)
- [`helpers_root/specs/HelpersTask1465/`](/helpers_root/specs/HelpersTask1465/)
  - The cleanup of the `helpers` repo
  - Has the PRD, the architecture design, the decisions log, the plan, the progress
    log, the meta-doc, the onboarding doc, and the glossary
  - The dir is the default specs dir `specs/<ISSUE_NAME>/`, since the project
    changes the whole repo
  - Index of the docs:
    [`helpers_root/specs/HelpersTask1465/README.md`](/helpers_root/specs/HelpersTask1465/README.md)

### Partial Doc Set

- [`helpers_root/dev_scripts_helpers/coding_tools/call_graph/`](/helpers_root/dev_scripts_helpers/coding_tools/call_graph/)
  - Has the plan, the progress log, the decisions log, and the `README.md`
- [`helpers_root/specs/HelpersTask1562_Add_a_configurable_pipeline_to_maintain_markdown_files/`](/helpers_root/specs/HelpersTask1562_Add_a_configurable_pipeline_to_maintain_markdown_files/)
  - The pipeline to maintain the markdown files of a repo
  - Has the decisions log, the plan, and the `README.md`
  - Missing the progress log and the meta-doc
- [`helpers_root/dev_scripts_helpers/repo_checks/`](/helpers_root/dev_scripts_helpers/repo_checks/)
  - Has the architecture design, the checks design, the decisions log, the tasks
    queue, and the `README.md` of `docs/`
  - Missing the PRD, the plan, and the progress log
- [`research/Estimate_academic_paper_quality/`](/research/Estimate_academic_paper_quality/)
  - Has the PRD, the architecture design, the decisions log, and one design doc
    per component
  - Missing the plan and the progress log
- [`class_project/msml610/Fall2026/projects/UmdTask733_MSML610_Fall2026_Causal_Analysis_of_Financial_Tradability/`](/class_project/msml610/Fall2026/projects/UmdTask733_MSML610_Fall2026_Causal_Analysis_of_Financial_Tradability/)
  - Has the progress log and the decisions log
  - Missing the plan
- [`class_project/msml610/Fall2026/projects/UmdTask677_MSML610_Fall2026_Counterfactual_Attribution_of_Agent_Failures/`](/class_project/msml610/Fall2026/projects/UmdTask677_MSML610_Fall2026_Counterfactual_Attribution_of_Agent_Failures/)
  - Has the plan
  - Missing the progress log and the decisions log

## Doc Coverage

- Every path in the first column is relative to the repo root
- Every project keeps its docs in its `docs/` dir
  - Except the ones in `helpers_root/specs/`, which are the specs dirs of their
    projects

  | Project                                                                                                             | `01-prd.md` | `02*-design.*.md` | `03-decisions.md` | `04-plan.md` | `07-progress.md` | `08-how_we_work.md` | `README.md` |
  | :------------------------------------------------------------------------------------------------------------------ | :---------- | :---------------- | :---------------- | :----------- | :--------------- | :------------------ | :---------- |
  | `research/Noesis/`                                                                                                  |             | x                 | x                 | x            | x                | x                   | x           |
  | `helpers_root/specs/HelpersTask1465/`                                                                               | x           | x                 | x                 | x            | x                | x                   | x           |
  | `helpers_root/dev_scripts_helpers/coding_tools/call_graph/`                                                         |             |                   | x                 | x            | x                |                     | x           |
  | `helpers_root/specs/HelpersTask1562_Add_a_configurable_pipeline_to_maintain_markdown_files/`                        |             |                   | x                 | x            |                  |                     | x           |
  | `helpers_root/dev_scripts_helpers/repo_checks/`                                                                     |             | x                 | x                 |              |                  |                     | x           |
  | `research/Estimate_academic_paper_quality/`                                                                         | x           | x                 | x                 |              |                  |                     |             |
  | `class_project/msml610/Fall2026/projects/UmdTask733_MSML610_Fall2026_Causal_Analysis_of_Financial_Tradability/`     |             |                   | x                 |              | x                |                     |             |
  | `class_project/msml610/Fall2026/projects/UmdTask677_MSML610_Fall2026_Counterfactual_Attribution_of_Agent_Failures/` |             |                   |                   | x            |                  |                     |             |

- `research/Noesis/docs/` has no `01-prd.md`: it has `old.mvp_prd.md` instead
