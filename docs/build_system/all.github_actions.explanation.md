# Specs

For each repo, the desired builds are:

- **fast**
  - What: run the fast tests for the repo
  - When: every commit to master
- **slow**
  - What: run the slow tests for the repo
  - When: every commit to master (at least once a day at a given time)
- **linter**
  - What: run the linter on the entire repo
  - When: every commit to master
  - It is allowed to fail since there are almost inevitably lints in the code
- **superslow**
  - What: run the slow tests for the repo
  - When: once a day
  - Status: implemented, but not deployed on GH
- **qa**
  - What: run the QA tests
  - When: once a day
  - Status: ?
- **build_docker_images**
  - When: once a week and / or on demand
  - Status: implemented, but not deployed on GH
  - TODO(gp): Check what's the current status
- **update_amp_pointer**
  - What: update the `amp` pointer in the repos that include `amp` (e.g., `orange`,
    `dev_tools`) after running the tests and break if the pointer can't be moved
    forward
  - When: every commit to master
  - Status: deployed on GH
- **run_coverage**
  - What: run the unit test coverage and post it on S3
  - When: once a day (or every 2-3 days)
  - Status: implemented, but not deployed on GH
- **detect_import_cycles**
  - What: run the import dependency linter
  - When: once a day
  - Status: implemented, but not deployed on GH
- **count_todo**
  - What: count the number of TODOs in the code base
  - When:
  - Status: not implemented
- **count_unit_tests**
  - What: count number of test classes and test members
  - Status: not implemented

On failure each build should send a notification on the CK channel

- TODO(gp): Consolidate all the notifications in a single channel `CK_build_bot`

We want to run the builds fast, slow, linter also for non-draft PR

- Run the tests but do not send TG notifications to the main CK channel

| Build                | [cmamp](https://github.com/cryptokaizen/cmamp/actions) | [amp](https://github.com/alphamatic/amp/actions) | [dev_tools](https://github.com/alphamatic/dev_tools/actions) | [orange](https://github.com/cryptokaizen/orange/actions/new) | [lemonade](https://github.com/alphamatic/lemonade/actions) |
| :------------------- | :----------------------------------------------------- | :----------------------------------------------- | :----------------------------------------------------------- | :----------------------------------------------------------- | :--------------------------------------------------------- |
| fast                 | yes                                                    | yes                                              | yes                                                          | yes                                                          | yes                                                        |
| slow                 | yes                                                    | yes                                              | yes                                                          | yes                                                          | yes                                                        |
| superslow            | yes                                                    |                                                  | yes                                                          | yes                                                          |                                                            |
| qa                   | yes                                                    |                                                  |                                                              | n/a                                                          |                                                            |
| linter               |                                                        |                                                  |                                                              | n/a                                                          |                                                            |
| build_docker_images  | yes                                                    |                                                  |                                                              | n/a                                                          |                                                            |
| update_amp_pointer   |                                                        |                                                  | yes                                                          | yes                                                          |                                                            |
| run_coverage         | yes                                                    |                                                  |                                                              | n/a                                                          |                                                            |
| detect_import_cycles | yes                                                    |                                                  |                                                              | n/a                                                          |                                                            |
| count_todo           |                                                        |                                                  |                                                              | n/a                                                          |                                                            |
| count_unit_tests     |                                                        |                                                  |                                                              | n/a                                                          |                                                            |
| PR - fast            |                                                        |                                                  |                                                              |                                                              |                                                            |

## Linter Build

- Linter build v1.0
  - Design invariant: we want to push as much code as possible to `i lint` and avoid
    any code in GH actions (GH actions should only call scripts)
  - Run the linter on the modified files by a branch (`i lint -b`)
  - It's not mandatory to get a clean linter build because there are false positives
    and linter debt
  - If the linter modifies any file, it means that the PR author didn't run the
    linter and so it's a real failure -> should not be committed
  - After the linter execution, `i lint` does a `git status` to see if any file was
    modified and returns an `rc=-1`
  - Otherwise it's just warning `rc=0`
- Linter build v1.1
  - Ideally we would like to enforce that no new lints are added to the system
  - We can require that the new number of lints is <= previous number of lints -
    threshold

## Count TODOs

- Count number of TODOs in the system
- TODO(gp): We need to implement a `invoke lint_count_todos` to grep the code base

## Count Unit Tests

- We want to count enabled / disabled / skipped unit tests
- TODO(gp): Run `pytest --collect-only`

# Code

The code is under `.github`

```bash
> find .github -type f | sort
.github/gh_requirements.txt
.github/workflows/build_image.yml
.github/workflows/fast_tests.yml
.github/workflows/ib_connector.build_image.yml.DISABLED
.github/workflows/linter.yml.DISABLED
.github/workflows/slow_tests.yml
.github/workflows/superslow_tests.yml
.github/workflows/superslow_tests.yml.DISABLED
```

- `.github/gh_requirements.txt` contains the minimum amount of deps to run `invoke`
  ```text
  # Keep this in sync with `dev_scripts/client_setup/requirements.txt`.
  invoke
  python-dateutil
  tqdm
  ```

## Conventions

The name of the workflows should start with a lower-case letter and be separated by
underscores

- E.g., `fast_tests` and not `Fast_tests`

Workflows should have "action_name" style

- E.g., `run_fast_tests` and not `fast_tests`
- TODO(gp): We should change these but changing the name of a workflow is quite
  painful. Is there a way to delete the memory of the actions?

# Tokens

## Cmamp Tokens

[cmamp secrets settings](https://github.com/cryptokaizen/cmamp/settings/secrets/actions)

![Secrets of the cmamp repo](all.github_actions.explanation.figs/Design.figs/image7.png)

## Amp Tokens

[amp secrets settings](https://github.com/alphamatic/amp/settings/secrets/actions)

![Secrets of the amp repo](all.github_actions.explanation.figs/Design.figs/image6.png)

## Dev_tools Tokens

[dev_tools secrets settings](https://github.com/alphamatic/dev_tools/settings/secrets/actions)

![Repository secrets of dev_tools](all.github_actions.explanation.figs/Design.figs/image10.png)

![Organization secrets of dev_tools](all.github_actions.explanation.figs/Design.figs/image3.png)

## Description of the Tokens

v2.0 of the CI system is described in
[cmamp issue 1292](https://github.com/cryptokaizen/cmamp/issues/1292) and related
issues

There is some structure in the env vars:

- The S3 authentication vars are duplicated for the 2 accounts
  - `{AM,CK}_AWS_S3_BUCKET`
  - `{AM,CK}_AWS_ACCESS_KEY_ID`
  - `{AM,CK}_AWS_DEFAULT_REGION`
  - `{AM,CK}_AWS_SECRET_ACCESS_KEY`

The following env vars might need also to be duplicated in v2.x

- `HELPERS_FORCE_TEST_FAIL`
- `HELPERS_PUBLISH_NOTEBOOK_LOCAL_PATH`
- `HELPERS_TELEGRAM_TOKEN`

The AWS authentication variables are passed through `~/.aws` when used by humans and
through env vars / secrets for GH Actions

For simplicity we pass all the env vars through Docker and as GitHub secrets even if
an env var might not be strictly needed for GitHub Actions (e.g.,
`HELPERS_FORCE_TEST_FAIL` is not used in the GH Actions)

## List of the Tokens

The needed tokens are listed below. The secret values are stored in 1Password.

### HELPERS_FORCE_TEST_FAIL

- Use: force failing a task to verify that a unit test failure is detected as part of
  QA tests

### HELPERS_AWS_S3_BUCKET

- Use: reference the AM S3 bucket
- Value: `<HELPERS_AWS_S3_BUCKET>`

### HELPERS_TELEGRAM_TOKEN

- Use: send notifications to users for jobs from the container
- Value: it needs to be defined in CI (but empty) to make the tests happy

### HELPERS_TG_BUILDBOT_TOKEN

- Use: notify the users about CI breaks
- To get the token:
  1. In Telegram, in the user search type "BotFather"
  2. Engage with bot by clicking buttons or type `/start`
  3. Select a button to create a new bot, or type `/newbot`
  4. Enter name of the bot, e.g., `CK_cmamp_buildbot`
  5. Enter bot handle, e.g., `CK_cmamp_buildbot` (should always end with `bot`)
  6. Receive and set token in GitHub Action Secrets

### HELPERS_TG_BUILDBOT_CHATID

- To get the chat ID:
  1. Add the Telegram bot to the group
  2. Get the list of updates for your bot, where `<HELPERS_TG_BUILDBOT_TOKEN>` is the
     token from the BotFather:
     ```text
     https://api.telegram.org/bot<HELPERS_TG_BUILDBOT_TOKEN>/getUpdates
     ```
  3. Look for the `chat` object:
     ```text
     {"update_id":8393,"message":{"message_id":3,"from":{"id":7474,"first_name":"AAA"},"chat":{"id":<ID>,"title":""},"date":25497,"new_chat_participant":{"id":71,"first_name":"NAME","username":"YOUR_BOT_NAME"}}}
     ```
  4. Use the `id` field of the `chat` object as `HELPERS_TG_BUILDBOT_CHATID`
- If you created the new group with the bot and you only get
  `{"ok":true,"result":[]}`, remove and add the bot again to the group
- Current values for `cmamp`:
  ```bash
  HELPERS_TG_BUILDBOT_CHATID=<CMAMP_AM_TG_BUILDBOT_CHATID>
  HELPERS_TG_BUILDBOT_TOKEN=<CMAMP_AM_TG_BUILDBOT_TOKEN>
  ```
- Current values for `dev_tools`:
  ```bash
  HELPERS_TG_BUILDBOT_CHATID=<DEV_TOOLS_AM_TG_BUILDBOT_CHATID>
  HELPERS_TG_BUILDBOT_TOKEN=<DEV_TOOLS_AM_TG_BUILDBOT_TOKEN>
  ```

### HELPERS_AWS_ACCESS_KEY_ID

- Aka `AWS_ACCESS_KEY_ID` in v1.x
- Value: generate on AWS IAM
  - It's generated to the user `gihub_actions`
  - `<HELPERS_AWS_ACCESS_KEY_ID>`

### HELPERS_AWS_SECRET_ACCESS_KEY

- Aka `AWS_ACCESS_KEY_ID` in v1.x
- Value: generate on AWS IAM
  - `<HELPERS_AWS_SECRET_ACCESS_KEY>`

### HELPERS_AWS_DEFAULT_REGION

- Aka `HELPERS_DEFAULT_REGION` in v1.x
- Value: `us-east-1`

### HELPERS_AWS_ACCESS_KEY_ID

- Value: `<HELPERS_AWS_ACCESS_KEY_ID>`

### HELPERS_AWS_SECRET_ACCESS_KEY

- Value: `<HELPERS_AWS_SECRET_ACCESS_KEY>`

### HELPERS_AWS_S3_BUCKET

- Use: to reference the CK S3 bucket
- Value: `<HELPERS_AWS_S3_BUCKET>`

### GH_ACTION_ACCESS_TOKEN

- Use: to allow GitHub action to check out the code
- Value: `<GH_ACTION_ACCESS_TOKEN>`
  - The first token expired on 2022-07-20
  - The token was replaced on 2023-02-08 after merging `cryptomtc` user into
    `gpsaggese`
- Scope: `admin:read:org`
- Go to GitHub -> Your profile -> Settings -> Developer settings (last item)

![Personal access tokens page](all.github_actions.explanation.figs/Design.figs/image8.png)

![Scopes of GH_ACTION_ACCESS_TOKEN](all.github_actions.explanation.figs/Design.figs/image5.png)

### GH_ACTION_AWS_ACCESS_KEY_ID

- Use: used for GH Actions to access Docker ECR
- Value: same as above

### GH_ACTION_AWS_SECRET_ACCESS_KEY

- Value: same as above

### HELPERS_ACTION_CLONE_PAT

- In CK create a PAT from a user (e.g., `gpsaggese`) to access `cmamp` so that we can
  run GH actions in CK

![New personal access token page](all.github_actions.explanation.figs/Design.figs/image2.png)

- Add it to `alphamatic` secrets as `HELPERS_ACTION_CLONE_PAT`
- Value: `<HELPERS_ACTION_CLONE_PAT>`

## SSH Key to Check Out `dev_tools`

To check out `dev_tools` code from CK GH action:

```bash
# Generate key.
> ssh-keygen -t ed25519
# Print the public key.
# > ssh-keygen -y -f <KEY_FILE>
ssh-ed25519 <SSH_PUBLIC_KEY> <USER>@<HOST>
```

# How to Add Input Parameters to GH Actions

For more information see the
[official docs](https://docs.github.com/en/actions/using-workflows/events-that-trigger-workflows#workflow_dispatch).

Input parameters can be added on manual run in `inputs` section as seen below:

```yaml
name: Build dev image

on:
  # Run manually.
  workflow_dispatch:
    # User controlled inputs that will affect build flow.
    inputs:
      skip_tests:
        description: Skip all the tests and release the dev image
        required: true
        type: boolean
        default: false
      superslow_tests:
        description: Run superslow tests, unless all tests are skipped
        required: true
        type: choice
        options:
          - "slow test"
          - "superslow test"
      qa_tests:
        description: Run end-to-end linter tests, unless all tests skipped
        required: true
        type: string
        default: "qa test"
```

To find the workflow above, go into the `Actions` section in the desired repo and
pick `Build dev image`. Options will appear before workflow run:

![Options of a manual workflow run](all.github_actions.explanation.figs/Design.figs/image11.png)

# How to Add GH Actions to a New Repo

## Set Up GH Secrets

- Create a file with the GH secrets for the repo (following the procedure above)
- E.g., for `cmamp`:
  ```bash
  > cat cmamp.json
  {
  <Content stored in CK 1Password shared vault>
  }
  ```
- For `lemonade`: `GH_ACTION_ACCESS_TOKEN=<GH_ACTION_ACCESS_TOKEN>` (stored in CK
  1Password shared vault, created from GP user)
- Remove the existing secrets:
  ```bash
  > ./dev_scripts/github/set_secrets.py \
    --repo "cryptokaizen/cmamp" \
    --remove
  ```
- Set the secrets:
  ```bash
  > ./dev_scripts/github/set_secrets.py \
    --file 'cmamp.json' \
    --repo 'cryptokaizen/cmamp_test' \
    -v DEBUG
  ```
- Test GH actions

## Create a Workflow

[The official documentation](https://docs.github.com/en/actions/using-workflows/workflow-syntax-for-github-actions)

To create a workflow one should create a YAML file with the instructions. All YAML
files go under `.github/workflows`, e.g., `.github/workflows/fast_tests.yml`.

Each piece of the YAML file should be commented on for what it does and why.

The typical structure of a YAML file is:

```text
name: ...

on:
  event 1:
    ...
  event 2:
    ...
  workflow_dispatch: ...
  schedule:
    ...

jobs:
  <job_name>:
    runs-on: ...
    steps:
      - name: <step_1>
        ...
      - name: <step_2>
        ...
```

### Name

Give your workflow a name, e.g.,

```yaml
name: fast_tests
```

The workflow name should be the same as the file name and should follow the same
conventions (e.g., lower case separated by underscores).

### Events That Trigger Workflows

Specify events that trigger the workflow using the keyword `on`, e.g.,

```yaml
on:
  # Run on every PR to master that is ready to review (i.e., not draft).
  pull_request:
    # https://github.community/t/dont-run-actions-on-draft-pull-requests/16817/19
    types: [opened, synchronize, reopened, ready_for_review]
    branches:
      - master
  # Run for every change in master.
  push:
    branches:
      # Comment this out to run when committing on the branch.
      - master
  # Run manually.
  workflow_dispatch:
  # Run once a day even if there are no commits.
  schedule:
    - cron: "0 0 */1 * *"
```

In the example above the workflow is triggered:

- In PRs
  - See more about types
    [here](https://docs.github.com/en/actions/using-workflows/events-that-trigger-workflows#pull_request_target)
  - Base branch is master
- When a commit is pushed to master
- Manually
- Every day even if there are no commits

**Manual run**

Use a `workflow_dispatch` event to trigger a workflow manually

```yaml
workflow_dispatch:
```

**Schedule**

Define a time schedule for your workflows, see
[here](https://docs.github.com/en/actions/using-workflows/workflow-syntax-for-github-actions#onschedule).

![Cron syntax](all.github_actions.explanation.figs/Design.figs/image4.png)

E.g., to run a workflow every day at 00:00 do:

```yaml
schedule:
  # Run this once a day even if there are no commits.
  # `*/1` means every day.
  - cron: "0 0 */1 * *"
```

### Jobs

Specify the jobs to run in the workflow, each job runs in a runner environment
specified by `runs-on`. E.g., to run workflow `run_fast_tests` using `ubuntu-latest`
do:

```text
jobs:
  run_fast_tests:
    runs-on: ubuntu-latest
    steps:
      - <step_1>
        ...
      - <step_2>
        ...
      - ...
```

## Regressions

### General

- The structure is common for any regression type, one should just tweak:
  - `name`, e.g., `run_fast_tests` to run the fast tests only
  - `event`, e.g., we do not run `superslow_tests` in PRs
  - `schedule`, e.g., we run `superslow_tests` only once a week vs once a day for
    `fast` and `slow` tests
- We do not run regressions on draft PRs
- See an example
  [here](https://github.com/cryptokaizen/cmamp/blob/master/.github/workflows/fast_tests.yml)

### AWS Credentials

We pass AWS credentials via GH secrets. This is needed to pull the Docker image that
will be used to run the action.

```yaml
# Pass AWS credentials via GH secrets. This is needed to pull the Docker image
# that will be used to run the action.
- name: Configure AWS credentials
  uses: aws-actions/configure-aws-credentials@v1
  with:
    aws-access-key-id: ${{ secrets.HELPERS_AWS_ACCESS_KEY_ID }}
    aws-secret-access-key: ${{ secrets.HELPERS_AWS_SECRET_ACCESS_KEY }}
    aws-region: ${{ secrets.HELPERS_AWS_DEFAULT_REGION }}
```

### Login to Amazon ECR

To login to Amazon ECR do:

```yaml
# This is needed to pull the Docker image.
- name: Login to Amazon ECR
  id: login-ecr
  uses: aws-actions/amazon-ecr-login@v1
```

### Change Permissions

This step changes permissions to allow everyone to access files so that we do not run
into permission errors

```yaml
# Make everything accessible by any user to avoid permission errors.
- name: Cleanup
  run: sudo chmod 777 -R .
```

### Checkout Code

This action checks out your repository, so your workflow can access it. To access the
code we need to pass a token.

```yaml
# Check out the code from GitHub so that we can run the action inside the Docker
# container.
- name: Checkout code
  uses: actions/checkout@v2
  with:
    submodules: true
    token: ${{ secrets.GH_ACTION_ACCESS_TOKEN }}
```

**DevTools**

`dev_tools` uses `cmamp` as a submodule which is in a different organization, so some
additional steps are required.

Clone `cmamp` manually using GH token:

```yaml
# ...
- name: Clone submodule
  uses: actions/checkout@v2
  with:
    repository: cryptomtc/cmamp
    path: amp
    token: ${{ secrets.HELPERS_CLONE_PAT }}
```

Reset `cmamp` to the right commit, i.e., to the one against which `dev_tools` is
linked

```yaml
# ...
- name: Checkout correct ref for submodule
  run: |
    git submodule init
    git submodule update
```

### Update PYTHONPATH

When running in a repo (e.g., `dev_tools`, `orange`) where `amp` is a submodule,
`PYTHONPATH` needs to include `amp` to see the modules in `amp`

```yaml
# To see the modules in `amp`, PYTHONPATH needs to include `amp` in the same way
# we do in `setenv.sh`.
- name: Update PYTHONPATH
  run: echo "PYTHONPATH=.:amp" >> $GITHUB_ENV
```

### Authenticate GH (DevTools)

TODO(Grisha): tbh not clear why we do it and why we do it in `dev_tools` only, do we
need this in `orange` also?

```yaml
- name: Authenticate GH
  run: |
    echo "${{ secrets.GH_ACTION_ACCESS_TOKEN }}" | gh auth login --hostname github.com --with-token
```

### Install Dependencies

Install packages that are required to run the job via GH, e.g., `invoke`, `tqdm`

```yaml
- name: Install dependencies
  run: |
    python -m pip install --upgrade pip
    pip install -r .github/gh_requirements.txt
```

### Pull Docker Image

Pull the latest Docker image to run on

```yaml
- name: Pull image
  run: invoke docker_pull
```

Regressions are run inside a Docker container so we need GH to pick up the latest
image.

### Run the Regressions

Pass all the relevant env vars and run the regressions using the `invoke` task.

E.g.,

```yaml
- name: Run superslow tests
  env:
    GH_ACTION_ACCESS_TOKEN: ${{ secrets.GH_ACTION_ACCESS_TOKEN }}
    HELPERS_AWS_ACCESS_KEY_ID: ${{ secrets.HELPERS_AWS_ACCESS_KEY_ID }}
    HELPERS_AWS_SECRET_ACCESS_KEY: ${{ secrets.HELPERS_AWS_SECRET_ACCESS_KEY }}
    HELPERS_AWS_DEFAULT_REGION: ${{ secrets.HELPERS_AWS_DEFAULT_REGION }}
    HELPERS_AWS_S3_BUCKET: ${{ secrets.HELPERS_AWS_S3_BUCKET }}
    HELPERS_TELEGRAM_TOKEN: ${{ secrets.HELPERS_TELEGRAM_TOKEN }}
    HELPERS_AWS_ACCESS_KEY_ID: ${{ secrets.HELPERS_AWS_ACCESS_KEY_ID }}
    HELPERS_AWS_SECRET_ACCESS_KEY: ${{ secrets.HELPERS_AWS_SECRET_ACCESS_KEY }}
    HELPERS_AWS_DEFAULT_REGION: ${{ secrets.HELPERS_AWS_DEFAULT_REGION }}
    HELPERS_AWS_S3_BUCKET: ${{ secrets.HELPERS_AWS_S3_BUCKET }}
    HELPERS_TELEGRAM_TOKEN: ${{ secrets.HELPERS_TELEGRAM_TOKEN }}
  run: invoke run_superslow_tests
```

### Post Status if Triggered Manually

Here as a reminder if we need it again. Currently not used in our workflows.

Possible use for this was when the runners were on local machines.

![Log of the manual run status step](all.github_actions.explanation.figs/Design.figs/image1.png)

```yaml
# In case of manual run, this workflow step will not be skipped and
# info in the step will be in format as seen in `with` statement.
# Blank with no info and skipped otherwise.
- name: Post status if was triggered manually
  if: ${{ always() && github.event_name == 'workflow_dispatch' }}
  uses: Sibz/github-status-action@v1
  with:
    authToken: ${{ secrets.GITHUB_TOKEN }}
    context: "Run_superslow_tests"
    description: "Job is done (manual run)"
    state: ${{ job.status }}
    sha: ${{ github.sha }}
    target_url:
      "https://github.com/${{ github.repository }}/actions/runs/${{ github.run_id }}"
```

### Send Telegram Notification for Failure

In case the regressions fail send a message in a TG chat. Pass TG Bot ID and TG token
via GH secrets.

E.g.,

```yaml
- name: Send Telegram notification for failure
  if: ${{ failure() && github.ref_name == 'master' }}
  uses: appleboy/telegram-action@master
  with:
    to: ${{ secrets.HELPERS_TG_BUILDBOT_CHATID }}
    token: ${{ secrets.HELPERS_TG_BUILDBOT_TOKEN }}
    message: |
      💣 SUPERSLOW TESTS FAILED
      Build failure '${{ github.workflow }}'
      Repo: '${{ github.repository }}'
      Branch: '${{ github.ref_name }}'
      Event: '${{ github.event_name }}'
      https://github.com/${{ github.repository }}/actions/runs/${{ github.run_id }}
```

## Update `amp` Pointer

The goal is to move `amp` (as a submodule) pointer to the latest commit in the remote
master.

Most of the steps are similar to the ones in the [Regressions](#regressions) section,
so these common steps won't be described in detail.

Conceptually the workflow checks whether `amp` pointer is in sync with the remote
master:

- If it is, just print "Amp pointer is already up to date"
- Env var `AMP_IS_NOT_UP_TO_DATE` is used to make sure we update the pointer only if
  it's not up to date already

1. Checkout the code
2. Check if `amp` is up to date and update it if it's not
   ```yaml
   # Check whether `amp` is up to date or not, if it is
   # there is no need to execute the steps below.
   - name: Check and update amp if it is not up to date
     run: |
       cd amp
       export AMP_HEAD_HASH=$(git rev-parse HEAD)
       export AMP_MASTER_HASH=$(git rev-parse origin/master)
       # Compare current commit hash with the one in master.
       if [[ $AMP_HEAD_HASH != $AMP_MASTER_HASH ]]; then
         echo "amp submodule is not up to date"
         # Sync the local version of `amp` with the remote one.
         git reset --hard origin/master
         echo "AMP_IS_NOT_UP_TO_DATE=yes" >> $GITHUB_ENV
       else
         echo "amp submodule is up to date"
       fi
   ```
3. Configure AWS credentials
4. Login to Amazon ECR
5. Update `PYTHONPATH`
6. Install dependencies
7. Pull Docker image
8. Run fast tests as a sanity check
9. Push the update to origin
   ```yaml
   # Commit the update and push it to the remote master.
   - name: Commit update
     if: env.AMP_IS_NOT_UP_TO_DATE
     run: |
       git config --global user.name 'CK Bot'
       git config --global user.email 'ckbot@noreply.github.com'
       git commit -am "Update amp repo"
       git push
   ```
10. Notify the team via Telegram in case of failure

# How to Debug GH Actions

## Run a Specific Test via Fast/Slow/Superslow GH Action

We'll use `run_fast_test` as an example:

```yaml
- name: Run fast tests
  if: github.event.pull_request.draft == false
  env: ...
  # run: invoke run_fast_tests
  run:
    invoke run_fast_tests --pytest-opts="./test/test_dummy.py::TestDummy1 -s --dbg"
```

## Tmate

You can debug GitHub Actions via SSH by using
[tmate](https://github.com/mxschmitt/action-tmate) to get access to the runner system
itself.

- Comment out the workflow step that you wish to debug and add a call to `tmate`
- Run all the steps (i.e., no need to comment them out) prior to the step you want to
  test
- Set the same env variables or any specific config also in the `tmate` workflow step

We'll use `run_fast_test` as an example:

```yaml
- name: Run fast tests
  if: github.event.pull_request.draft == false
  env: ...
  # run: invoke run_fast_tests
  uses: mxschmitt/action-tmate@v3
  with:
    limit-access-to-actor: false
```

- Go to GH actions web page by pressing the "Actions" button
- Trigger the relevant workflow manually and choose a branch
- In the logs when the step (e.g., `run fast tests`) starts, you will see periodical
  notifications in workflow step that `tmate` session has been created:

  ![Log of a tmate session](all.github_actions.explanation.figs/Design.figs/image9.png)

- To enter GitHub Actions `tmux` session:
  - Follow the Web shell link to open a terminal in web browser
  - Copy and run the SSH command in your terminal:
    ```bash
    > ssh <TMATE_SESSION_TOKEN>@nyc1.tmate.io
    ```
- When running the cmd from `tmate` you can edit files using `vim`
- Press ESC to enter the terminal in `tmux`
- Run the desired `invoke` in the terminal, e.g., `invoke run_fast_tests`
  - The `invoke` will be run in the emulated GH environment
- You need to manually stop/cancel workflow as the session will remain open!

## Act

### What is Act

- The official repo is [nektos/act](https://github.com/nektos/act) (see the README
  file for more instructions and help)
- The main goal is to run GH actions locally

### How to Install

- On Mac and Linux it can be installed using `brew`:
  ```bash
  > brew install act
  ```
- The latest not-so-buggy version is `0.2.26` (`0.2.25` doesn't run properly in a
  multi-user environment)
- Check version after installation:
  ```bash
  > act --version
  ```

### Basic Setup

- The config file by default is `~/.actrc`. You can always reset the configuration to
  defaults by removing this file:
  ```bash
  > rm ~/.actrc
  ```
- On the first run it asks you to choose the default Docker image. At the moment, we
  use the medium one (maybe we create a custom image later)
- The default medium image doesn't include `gh`, so it has to be installed
  separately:
  ```bash
  docker> curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg | sudo dd of=/usr/share/keyrings/githubcli-archive-keyring.gpg
  docker> echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | sudo tee /etc/apt/sources.list.d/github-cli.list > /dev/null
  docker> sudo apt update
  docker> sudo apt install gh
  ```
- To authenticate `gh` it requires to enter one-time code each time at
  [this page](https://github.com/login/device) (which is quite annoying, don't know
  how to fix it by now, maybe some kind of state file could help)
  - TODO(gp): We can create a PAT token or register as an app
- Also, there is no `pip` installed in the default image (or I didn't find it), so
  before installing Python packages you need to install `pip` inside the container:
  ```bash
  docker> sudo apt install -y python3-pip
  ```
- TODO(gp): We can create a Dockerfile that adds this stuff on top of the base image

### How to Run GH Tasks

- GH secrets need to be passed through a special secrets file (by default
  `./.secrets`)
  - The format is like so (each line):
    ```text
    AWS_ACCESS_KEY_ID = <AWS_ACCESS_KEY_ID>
    ```
  - Unfortunately, the usual `.env` file won't work
- In order to emulate a GH event you should use payload JSON files. E.g., to trigger
  the pull request event, the command will be something like:
  ```bash
  > act -e pull-request.json
  ```
- The payload could be like so:
  ```json
  {
    "pull_request": {
      "head": {
        "ref": "sample-head-ref"
      },
      "base": {
        "ref": "sample-base-ref"
      },
      "draft": false
    }
  }
  ```
- To run a specific job, use the `-j` key. E.g.,
  ```bash
  > act -j Run_fast_tests
  ```

### How to Run Fast Tests

- Run:
  ```bash
  > act -v -j Run_fast_tests -e pull-request.json
  ```
  - `-v`: for verbosity
  - `-j Run_fast_tests`: to run the `Run_fast_test` job
  - `-e pull-request.json`: a payload file
- The content of the `pull-request.json` file can be copied from the previous section
- Don't forget to set all the required GH secrets in the `.secrets` file. The minimum
  required env variables for this job are:
  - `HELPERS_AWS_ACCESS_KEY_ID`
  - `HELPERS_AWS_SECRET_ACCESS_KEY`
  - `HELPERS_AWS_DEFAULT_REGION`
    - `HELPERS_S3_BUCKET`
  - `HELPERS_TELEGRAM_TOKEN`
- There are 3 fast tests that keep failing, all of them connected to `gh` login: "You
  are not logged into any GitHub hosts. Run gh auth login to authenticate." (for more
  details see
  [this ticket](https://app.zenhub.com/workspaces/cm-615371012ed326001e044788/issues/cryptokaizen/cmamp/625))
