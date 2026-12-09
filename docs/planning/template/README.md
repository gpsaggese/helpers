# Docs

- All the docs of <project>, tracked in <link to the GitHub issue or project>
- Where to start:
  - [`09-onboarding.md`](/<project>/docs/09-onboarding.md) to set up and run the code
  - [`02-design.architecture.md`](/<project>/docs/02-design.architecture.md) for how
    the code is built
- The README of each component lives next to its code, e.g.,
  [`<component>/README.md`](/<project>/<component>/README.md)
- Process:
  [`docs/planning/all.plan_work.how_to_guide.md`](/docs/planning/all.plan_work.how_to_guide.md)

## Structure of the Dir

| Dir         | Description                       |
| :---------- | :-------------------------------- |
| `<subdir>/` | <One-line description, e.g., raw data> |

- All the other docs sit at the top level
  - The number at the start of a name is the slot of the doc and gives the reading
    order

## Description of Files

| File                           | Description            | Cluster    |
| :----------------------------- | :--------------------- | :--------- |
| `01-prd.md`                    | <One-line description> | Specs      |
| `02-design.architecture.md`    | <One-line description> | Design     |
| `02.<N>-design.<component>.md` | <One-line description> | Design     |
| `03-decisions.md`              | <One-line description> | Specs      |
| `04-plan.md`                   | <One-line description> | Plans      |
| `05-tasks.v<X.Y>.md`           | <One-line description> | Plans      |
| `07-progress.md`               | <One-line description> | Plans      |
| `08-how_we_work.md`            | <One-line description> | Onboarding |
| `09-onboarding.md`             | <One-line description> | Onboarding |
| `10-glossary.md`               | <One-line description> | Onboarding |
| `<unnumbered_doc>.md`          | <One-line description> | <Cluster>  |
