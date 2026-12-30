# Docs

- All the docs of the cleanup of `helpers`, tracked in
  [#1465](https://github.com/gpsaggese/helpers/issues/1465) and the
  [Cleanup project](https://github.com/users/gpsaggese/projects/17)
- Where to start:
  - [`01-prd.md`](/specs/HelpersTask1465/01-prd.md) for what the cleanup must do
  - [`04-plan.md`](/specs/HelpersTask1465/04-plan.md) for the themes and the PRs
  - [`09-onboarding.md`](/specs/HelpersTask1465/09-onboarding.md) to set up and pick
    a first PR
- This dir is the `docs/` dir of the project, per
  [`D1`](/specs/HelpersTask1465/03-decisions.md#d1-keep-the-project-docs-in-the-docs-tree)
  - The project has no code dir: it changes the whole repo
- Process:
  [`docs/planning/all.plan_work.how_to_guide.md`](/docs/planning/all.plan_work.how_to_guide.md)

## Structure of the Dir

- The dir has no subdir: all the docs sit at the top level
  - The number at the start of a name is the slot of the doc and gives the reading
    order, see `.claude/skills/sw_project.rules.md` section "Name the Docs with a
    Slot Number"
- Slot `05` (tasks) holds the task plan of each version, written when its work
  starts
- Slot `06` holds the specs of the complex PRs
- No component design doc `02.<N>-design.<component>.md` yet: the cleanup removes and
  renames code, and a PR gets one only when it needs a design

## Description of Files

| File                        | Description                                                         | Cluster    |
| :-------------------------- | :------------------------------------------------------------------ | :--------- |
| `01-prd.md`                 | Requirements, non-goals, success metrics, and open questions        | Specs      |
| `02-design.architecture.md` | The dev system today and after the cleanup, with C4 diagrams        | Design     |
| `03-decisions.md`           | Decisions, accepted and proposed, with the alternatives             | Specs      |
| `04-plan.md`                | Roadmap by theme (`B`, `R`, `U`, `A`, `D`, `C`, `L`, `T`, `W`)      | Plans      |
| `05-tasks.md`               | Task plans of `v0.1`-`v0.6`                                         | Plans      |
| `06-spec.PR_B1.md`          | Spec of `PR_B1`: optional AWS and Slack steps in CI                 | Specs      |
| `06-spec.PR_A2.md`          | Spec of `PR_A2`: registry from `repo_config.yaml`, no env var       | Specs      |
| `06-spec.PR_B4.md`          | Spec of `PR_B4`: dev image flow on `ghcr.io/gpsaggese`              | Specs      |
| `06-spec.PR_R2.md`          | Spec and old -> new names of the env var rename of `PR_R2`          | Specs      |
| `06-spec.PR_R3.md`          | Spec of `PR_R3`: no Causify hosts, `requires_aws` marker            | Specs      |
| `06-spec.PR_R5.md`          | Spec of `PR_R5`: no branches on repo names, login only when needed  | Specs      |
| `06-spec.PR_R4.md`          | Spec of `PR_R4`: remaining Causify names and the kept matches       | Specs      |
| `06-spec.PR_U1.md`          | Spec of `PR_U1`: image built with `uv sync --frozen` from `uv.lock` | Specs      |
| `06-spec.PR_U2.md`          | Spec of `PR_U2`: thin env and CI locked with uv groups, no Poetry   | Specs      |
| `06-spec.PR_A1.md`          | Spec of `PR_A1`: optional `s3_bucket_info`, asserts with the key    | Specs      |
| `06-spec.PR_A5.md`          | Spec of `PR_A5`: standard `AWS_*` env vars and `HELPERS_S3_BUCKET`  | Specs      |
| `06-spec.PR_A3.md`          | Spec of `PR_A3`: default AWS profile, per-env values in repo_config | Specs      |
| `06-spec.PR_D7.md`          | Spec of `PR_D7`: container user created in the entrypoint           | Specs      |
| `06-spec.PR_L2.md`          | Spec of `PR_L2`: remove `linters`, keep `linters2`                  | Specs      |
| `06-spec.PR_T3.md`          | Spec of `PR_T3`: robust git hooks                                   | Specs      |
| `06-spec.PR_T5.md`          | Spec of `PR_T5`: tests of the design invariants                     | Specs      |
| `07-progress.md`            | Status, findings with evidence, next steps, and history             | Plans      |
| `08-how_we_work.md`         | Issues, branches, PRs, agents, and records for the cleanup          | Onboarding |
| `09-onboarding.md`          | Access, setup, tests, checks, and a first PR                        | Onboarding |
| `10-glossary.md`            | The terms of the docs and of the code that the cleanup changes      | Onboarding |
