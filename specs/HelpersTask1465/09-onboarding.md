# Cleanup Onboarding

- **Goal**: from zero to running the tests of `helpers` and the checks of the
  cleanup, then a first PR of the plan
- Point to the general setup of the repo instead of repeating it:
  [`all.development_setup.how_to_guide.md`](/docs/onboarding/all.development_setup.how_to_guide.md)

## 1. What the Project Is (5 Minutes)

- Read the goal of [`01-prd.md`](/specs/HelpersTask1465/01-prd.md) and the roadmap
  of [`04-plan.md`](/specs/HelpersTask1465/04-plan.md)
- The project removes and renames code: most PRs delete files, rename env vars, or
  change the image build

## 2. Access You Need

- Write access to [`gpsaggese/helpers`](https://github.com/gpsaggese/helpers)
- `gh` logged in with the `repo`, `workflow`, and `read:packages` scopes
  - Add `read:project` to read the
    [Cleanup project](https://github.com/users/gpsaggese/projects/17)
- The dev image `ghcr.io/gpsaggese/helpers:dev`
- No AWS account: no test of `helpers` needs one

## 3. Setup

- Build and activate the thin environment, per "Set up the thin environment" in
  [`all.development_setup.how_to_guide.md`](/docs/onboarding/all.development_setup.how_to_guide.md)
  ```bash
  > ./dev_scripts_helpers/thin_client/build.py
  > source dev_scripts_helpers/thin_client/setenv.sh
  ```
- Pull the dev image; the task logs in only when the pull fails
  ```bash
  > invoke docker_pull
  ```

## 4. Run the Tests

- Run the fast and slow tests, and save the counts: each PR compares them with
  `master`, per [`R18`](/specs/HelpersTask1465/01-prd.md#r18-no-new-test-failures)
  ```bash
  > invoke run_fast_tests
  > invoke run_slow_tests
  ```
- Run one test file in the container
  ```bash
  > invoke docker_cmd --cmd "pytest helpers/test/test_hserver.py -v"
  ```
- Run the commit gates
  ```bash
  > pre-commit.py
  ```

## 5. Run the Checks of the Cleanup

- Count what is left of each theme
  ```bash
  > git grep -i -l -E "causify|csfy|cryptokaizen|kaizen" | wc -l
  > git grep -i -l poetry | wc -l
  > git grep -l -E '[0-9]{12}\.dkr\.ecr|s3://cryptokaizen' -- . ':!specs' | wc -l
  ```
- Check the state of CI on `master`
  ```bash
  > gh run list --repo gpsaggese/helpers --branch master --limit 10
  ```

## 6. Read the Code in This Order

- [`repo_config.yaml`](/repo_config.yaml): the config that the invoke tasks read
- [`tasks.py`](/tasks.py): the invoke entry point
- [`helpers/lib_tasks/lib_tasks_docker.py`](/helpers/lib_tasks/lib_tasks_docker.py):
  how invoke starts the container
- [`devops/docker_build/dev.Dockerfile`](/devops/docker_build/dev.Dockerfile) and
  [`devops/docker_run/entrypoint.sh`](/devops/docker_run/entrypoint.sh): how the
  image is built and started
- [`.github/workflows/common_run_tests.yml`](/.github/workflows/common_run_tests.yml):
  how CI runs the tests

## 7. Pick a First Task

- Take `PR_W1` of `v0.7` in [`04-plan.md`](/specs/HelpersTask1465/04-plan.md), or
  a follow-up issue of "Next" in
  [`07-progress.md`](/specs/HelpersTask1465/07-progress.md)
- Follow [`08-how_we_work.md`](/specs/HelpersTask1465/08-how_we_work.md) for the
  issue, the branch, and the PR

## 8. Common Problems

- **The thin environment fails after the move to `uv`**: rebuild it once with
  `./dev_scripts_helpers/thin_client/build.py`
- **`pre-commit.py` says that `ruff` is missing**: run
  `source dev_scripts_helpers/thin_client/setenv.sh`
- **No Docker-in-Docker on Mac**: by choice, the container uses sibling
  containers, see
  [`D53`](/specs/HelpersTask1465/03-decisions.md#d53-defer-the-docker-in-docker-opt-in-on-mac)
  and #1509
- **The CI test workflows do not run on the PR**: they skip draft PRs
