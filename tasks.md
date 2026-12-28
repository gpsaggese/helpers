### [ ] Move the design principles for helpers

- From specs/HelpersTask1465/04-plan.md, etc to a centralized place so we can refer
  to them, e.g.,
  - only uv is supported
  - no cloud dependency
  - ...

### [ ] Update changelog.txt
- Add latest changes

### [ ] Automate container build and release

- We should have a GH action, triggered when there is a change in changelog.txt
- We already have the container release pipeline built
- Update all the docs

### [ ] Keep in the container only dev packages
- pyright, tabulate, etc should be used through the uv idiom we use in the code
  - TODO: add reference

### [ ] Improve docs approach

- This is very clear
  ```
  - v0.1 Build green (#1482–#1488): CI fast/slow pass with no AWS account; the image
    is pulled from ghcr
  - v0.2 No Causify names (#1491–#1495): env vars are HELPERS_*; no CSFY_* / AM_* /
    CK_* names left, with a test that guards it
  - v0.3 One package manager (#1500–#1502): Poetry is gone; the dev image and the
    thin env use uv + uv.lock
  - v0.4 Optional cloud services (#1505–#1508): S3, ECR and AWS profiles are optional
    in repo_config.yaml; no AWS CLI in the image
  ```
- Our 

### [ ] Make GitHub projects homogenous

- Create a Python script to configure a github project with the property of the template
  project and to follow the github_project.lint.md rules
- The goal is to call this script on a project and make it look like the others, if
  some properties are not present
- Then we can remove the template project

- Use https://github.com/users/gpsaggese/projects/17/views as a reference

### [ ] Make GitHub repo homogenous
- Create a Python script to configure a GitHub project with the property used by
  all
- The goal is to have a script called on a repo that sets the properties so that
  it looks like the others
  - How we merge PRs
  - How 

- Use helpers, umd_classes, and tymes.ai as references


an update on the helpers cleanup (#1465): v0.1–v0.6 of the plan are done and on master, and the build is green for now.

  Build status (master @ 71acc41f)
  - Fast tests :white_check_mark:, Slow tests :white_check_mark:, SuperSlow tests :white_check_mark:, Gitleaks :white_check_mark:
  - Superslow: the 5 lint_text tests that failed every night since Nov are fixed in #1551 and pass locally; the next nightly run will confirm it on CI
  - New dev image helpers-2.5.0 (amd64 + arm64) is released as ghcr.io/gpsaggese/helpers:dev / :dev-2.5.0; the only change from 2.4.0 is the tabulate package. Changelog PR: #1552

  What’s done, per the plan
  - v0.1 Build green (#1482–#1488): CI fast/slow pass with no AWS account; the image is pulled from ghcr
  - v0.2 No Causify names (#1491–#1495): env vars are HELPERS_*; no CSFY_* / AM_* / CK_* names left, with a test that guards it
  - v0.3 One package manager (#1500–#1502): Poetry is gone; the dev image and the thin env use uv + uv.lock
  - v0.4 Optional cloud services (#1505–#1508): S3, ECR and AWS profiles are optional in repo_config.yaml; no AWS CLI in the image
  - v0.5 Lean dev image (#1512–#1519): pyright and pre-commit run in the container, which works for any host user; reproducible build
  - v0.6 Clean repo (#1522–#1531): clean repo root, one linter framework (linters2), dev tools that fail loudly
  - The whole stack merged to master via #1489, with the recent master changes kept (e.g., the extra CA cert, now HELPERS_DOCKER_EXTRA_CA_CERT)
  - Also fixed today: flowmark tests broken by strif 3.2.0 (pinned <3.2.0), and the uv steps in the docs (#1551)

  Docs
  - Plan (v0.1–v0.6 ticked): https://github.com/gpsaggese/helpers/blob/master/specs/HelpersTask1465/04-plan.md
  - PRD: https://github.com/gpsaggese/helpers/blob/master/specs/HelpersTask1465/01-prd.md
  - Decisions: https://github.com/gpsaggese/helpers/blob/master/specs/HelpersTask1465/03-decisions.md
  - Add a package to the dev image (uv): https://github.com/gpsaggese/helpers/blob/master/docs/tools/dev_system/all.devops_docker.how_to_guide.md#how-to-add-a-python-package-to-dev-image
  - Release a multi-arch dev image: https://github.com/gpsaggese/helpers/blob/master/docs/tools/dev_system/all.devops_docker.how_to_guide.md#release-a-multi-architecture-dev-image
  - Old → new env var table and migration notes for including repos: https://github.com/gpsaggese/helpers/blob/master/docs/tools/dev_system/all.devops_docker.reference.md
  - Thin environment packages (uv): https://github.com/gpsaggese/helpers/blob/master/docs/tools/thin_environment/all.gh_and_thin_env_requirements.reference.md

  Next (To be done later as it is non-blocking)
  - v0.7 Docs site
