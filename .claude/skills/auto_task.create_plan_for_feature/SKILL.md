---
description: Break a complex feature into an ordered PR plan, with specs for complex PRs
model: opus
argument-hint: "<FEATURE_DESCRIPTION> [<PLAN_FILE>]"
---

# Goal

- Given a request to implement a complex feature, break it into an ordered sequence
  of small, reviewable PRs
- Write a full spec for each PR complex enough to need one
- Keep the plan and all the specs in one file
- Do not implement any code

## Input

- `<FEATURE_DESCRIPTION>`: one of:
  - The feature/component description
  - In a project specs dir, the plan `04-plan.md` and a version, e.g.,
    `specs/<ISSUE_NAME>/04-plan.md v0.1`
- `<PLAN_FILE>`: optional, an existing plan file to extend

# When to Use This Skill

- Use it when one request needs several independently reviewable changes, and at
  least one has a design decision worth writing down
- If the request fits in one PR, write a plan with that one PR and its spec
  sections

# Workflow

## Understand the Request

- Read the related code and the existing code in the target directory
- If the user references a roadmap file (e.g., `plan.<TOPIC>.md` or
  `<SPECS_DIR>/04-plan.md` per `.claude/skills/sw_project.rules.md`), read it for the
  exact PR scope
  - Use the plan ids (e.g., `PR_M10`) for the `PR<NUM>` bullets and headers, per
    `.claude/skills/sw_project.rules.md` section "Name the PRs"
- If the user passes a version of `04-plan.md`, plan only the PRs of that version
  - Use the sentence of the version in the roadmap as the goal of the plan
  - If the version has more than 10 PRs or no sentence, stop and ask the user to
    fix `04-plan.md`, per `.claude/skills/sw_project.rules.md` section "Define Each
    Version"
- Read the architecture doc of the target directory, if one exists
- If the problem or solution is unclear, follow `.claude/skills/auto_task.rules.md`
  section "Ask for Clarification Before Executing an Unclear Plan" before
  decomposing

## Decompose into PRs

- Break the feature into an ordered sequence of small, cohesive PRs, each reviewable
  and testable alone
- Prefer PRs that change whole files over splitting one file's logic across PRs
- State each PR's dependencies explicitly
- Merge low-risk, low-complexity PRs instead of over-fragmenting
- Cut the PRs along the lines of the architecture, per
  `.claude/skills/architecture.rules.md`
  - E.g., one PR per layer or per pipeline stage: `ARCH1.1`, `ARCH3.1`
  - Put the dataclasses and the shared types in the first PR, before the stages that
    use them: `ARCH1.3`, `ARCH2.3`
  - Make each PR testable alone, per `.claude/skills/testing.rules.md`
  - Cite the tag `ARCH<N>.<M>` in the spec of a PR that makes an architectural choice

## Decide Which PRs Need a Full Spec

- A PR needs a full spec if it adds a new interface (class, function, CLI flag),
  makes a non-obvious design decision, or carries meaningful risk (shared/core code,
  hard to reverse, many call sites)
- Small, mechanical, low-risk PRs (rename, config tweak, adding a test) need no
  spec: their `PR<NUM>: Changes` section is enough
- For each PR that needs a spec, add it with "Write a Spec for a PR" below

## Write the Plan

- Create or update the plan file following
  `.claude/templates/auto_task.template.md`
  - If the user passes `<PLAN_FILE>`, use it
  - In a project specs dir, use the task file of the version,
    `05-tasks.v<X.Y>.md`, following the template
    `docs/planning/template/05-tasks.v0.1.md`
    - E.g., `specs/<ISSUE_NAME>/05-tasks.v0.1.md` for `v0.1`
  - Otherwise, use `auto_task.create_plan_for_feature.<INPUT_REF>.md` in the
    current dir
    - `<INPUT_REF>` comes from `<FEATURE_DESCRIPTION>`, as in
      `.claude/skills/skill.rules.md` `### Name the Output File`
  - Do not name it `plan.<TOPIC>.md`: that name is reserved for the roadmap
- Use the headers of `.claude/skills/auto_task.rules.md` section "Use One File with
  Headers"
- Fill in the `### Repo` checklist per `.claude/skills/auto_task.rules.md` section
  "Multi-Repo Issues, Branches, and PRs"
- When you add the plan to a file that already holds the specs, put it under its own
  `Plan` header, next to the specs
  - Give the header a level one deeper than the header that contains it
    - E.g., `#### Plan` inside a `###` section
  - This is the one case where a level 4 header is allowed, see
    `.claude/skills/auto_task.rules.md` section "Use One File with Headers"
- Write bullets per `.claude/skills/markdown.rules.md` and
  `.claude/skills/text.rules.md`, with minimal text
- Do not change any code: only propose the plan and specs

## Write a Spec for a PR

- Add the sections of `.claude/templates/specs.template.md` under the
  `## PR<NUM>: <Title>` block of the plan file
  - Put `PR<NUM>: Scope` before `PR<NUM>: Changes`, and the other sections after it
  - Do not create separate `spec.*.md` files
- In a project specs dir, read `04-plan.md`, per
  `.claude/skills/sw_project.rules.md` section "Write a Spec for a Complex PR"
- Describe the architecture only. Do not implement any code
  - Short illustrative snippets (interface, schema, signature) are fine
- Distinguish facts (from reading existing code) from decisions
- Reference actual file, class, and function names, not generic paraphrases
- Keep the spec sections of one PR under 100 lines, wrapped at 85 characters
- Update the architecture file, if one exists, per
  `.claude/skills/readme_file.write_architecture/SKILL.md`
  - Add only what shows how the pieces work together, not how the new component
    works internally

## Rank the PRs

- Order by dependency first: a PR never precedes a PR it depends on
- Among independent PRs, order by increasing complexity, starting with the highest
  design confidence

# Conventions

- Follow `.claude/skills/auto_task.rules.md` for plan format, task list format, and
  issue/branch/PR naming
- Follow `.claude/skills/architecture.rules.md` for layering and interface design
- Follow `.claude/skills/coding.rules.md` and `.claude/skills/testing.rules.md` for
  illustrative snippets
- Say in the plan file how it was generated, at the top of the file:
  ```markdown
  <!-- Generated by `.claude/skills/auto_task.create_plan_for_feature/SKILL.md` -->
  ```

# Constraints

- Do not implement any code
- Do not create the GitHub issue or branch: the `auto_task.execute_*` skill does
  that later
- Distinguish facts from decisions made while decomposing

# Verification

- [ ] Without `<PLAN_FILE>` or a project specs dir, the output file is
      `auto_task.create_plan_for_feature.<INPUT_REF>.md` in the current dir
- [ ] In a project specs dir, the output file is `05-tasks.v<X.Y>.md` of the
      version, with at most 10 PRs
- [ ] The plan follows `.claude/templates/auto_task.template.md`
- [ ] Every `PR<NUM>` bullet states a standalone goal and explicit dependencies
- [ ] The plan and all the specs are in one file, with no `spec.*.md` file
- [ ] The headers follow `.claude/skills/auto_task.rules.md` section "Use One File
      with Headers"
- [ ] A plan added to a file that already holds the specs sits under a `Plan` header
      one level deeper than the header that contains it
- [ ] Every spec section in `.claude/templates/specs.template.md` is filled in or
      marked "Not applicable"
- [ ] No spec contains full implementation code, only interfaces/illustrative
      snippets
- [ ] Every spec's architecture doc was updated, if one exists
- [ ] PRs are ordered by dependency, then by decreasing confidence and increasing
      complexity
- [ ] The PRs follow the lines of the architecture, with the shared types in the
      first PR, and each tag `ARCH<N>.<M>` cited exists in
      `.claude/skills/architecture.rules.md`
- [ ] Only the plan and architecture files were written; no code was changed
- [ ] Unclear problems or solutions were raised with the user before finalizing
- [ ] The plan file says that it was generated by
      `.claude/skills/auto_task.create_plan_for_feature/SKILL.md`
