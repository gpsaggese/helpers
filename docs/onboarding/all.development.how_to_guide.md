# Development

<!-- toc -->

- [Setting up Git credentials](#setting-up-git-credentials)
  * [Preamble](#preamble)
  * [Check Git credentials](#check-git-credentials)
  * [Setting Git credentials](#setting-git-credentials)
  * [Enforcing Git credentials](#enforcing-git-credentials)
- [Create the thin env](#create-the-thin-env)
- [Publish a notebook](#publish-a-notebook)
  * [Detailed instructions](#detailed-instructions)
  * [Publish notebooks](#publish-notebooks)
  * [Open a published notebook](#open-a-published-notebook)
    + [Start a server](#start-a-server)
    + [Using the dev box](#using-the-dev-box)
    + [Using Windows browser](#using-windows-browser)
- [How to create a private fork](#how-to-create-a-private-fork)

<!-- tocstop -->

## Setting up Git credentials

### Preamble

- Git allows setting credentials at different "levels":
  - System (set for all the users in `/etc/git`)
  - Global (set for a single user in `$HOME/.gitconfig` or
    `$HOME/.config/git/config`)
  - Local (set on a per client basis in `.git/config` in the repo root)
  - Git uses a hierarchical config approach in which settings of a broader scope
    are inherited if not overridden.
- Refs:
  - How to customize Git:
    https://git-scm.com/book/en/v2/Customizing-Git-Git-Configuration
  - Details on `git config`: https://git-scm.com/docs/git-config

### Check Git credentials

- You can check the Git credentials that will be used to commit in a client by
  running:
  ```bash
  > git config -l | grep user
  user.name=saggese
  user.email=saggese@gmail.com
  github.user=gpsaggese
  ```
- To know at which level each variable is defined, run
  ```bash
  > git config --show-origin user.name
  file:/Users/saggese/.gitconfig saggese
  ```
- You can see all the `Authors` in a Git repo history with:
  ```bash
  > git log | grep -i Author | sort | uniq
  ...
  ```
- Git doesn't do any validation of `user.name` and `user.email` but it just uses
  these values to compose a commit message like:

  ```bash
  > git log -2
  commit 31052d05c226b1c9834d954e0c3d5586ed35f41e (HEAD ->
  AmpTask1290_Avoid_committing_to_master_by_mistake)
  Author: saggese <saggese@gmail.com>
  Date: Mon Jun 21 16:22:25 2021

  Update hooks
  ```

### Setting Git credentials

- To keep things simple and avoid variability, our convention is to use:
  - As `user.name` our Linux user name on the local computer we are using to
    commit which is returned by `whoami` (e.g., `user.name=saggese`)
  - As `user.email` the email that corresponds to that user (e.g,.
    `user.email=saggese@gmail.com`)
- To accomplish the set-up above you can:
  - Use in `/Users/saggese/.gitconfig` the values for our open-source account,
    so that they are used by default
  ```bash
  > git config --global user.name $(whoami)
  > git config --global user.email YOUR_EMAIL
  ```
- Use the correct user / email in the repos that are not open-source
  ```bash
  > cd $GIT_ROOT
  > git config --local user.name $(whoami)
  > git config --local user.email YOUR_EMAIL
  ```
- Note that you need to set these local values on each Git client that you have
  cloned, since Git doesn't version control these values

### Enforcing Git credentials

- We use Git hooks to enforce that certain emails are used for certain repos
  (e.g., we should commit to our open-source repos only using our personal
  non-corporate email).
- You need to install the hooks in each Git client that you use. Conceptually
  this step is part of `git clone`: every time you clone a repo locally you need
  to set the hooks.
- TODO(gp): We could create a script to automate cloning a repo and setting it
  up.

  ```bash
  > cd //amp
  > ./dev_scripts/git/git_hooks/install_hooks.py --action install
  > cd //lem
  > ./amp/dev_scripts/git/git_hooks/install_hooks.py --action install
  ```

- This procedure creates some links from `.git/hook` to the scripts in the repo.
- You can also use the action `status` to see the status and `remove` to the
  hooks.

## Create the thin env

- You can follow the

  ```bash
  # Build the client env.
  > dev_scripts/client_setup/build.sh 2>&1 | tee tmp.build.log
  > source dev_scripts/setenv_amp.sh
  ```

- The installation is successful if you see at the end of the output

  ```verbatim
  ...
  # Installation
  # Configure your client with:
  > source dev_scripts/setenv_amp.sh
  ```

- To configure each shell, you should run:
  ```bash
  > source dev_scripts/setenv_amp.sh
  ```
  which should output
  ```verbatim
  ...
  alias w='which'
  # Enable invoke autocompletion.
  ==> SUCCESS <==
  ```

## Publish a notebook

- `publish_notebook.py` is a little tool that allows to:
  1. Opening a notebook in your browser (useful for read-only mode)
     - E.g., without having to use Jupyter notebook (which modifies the file in
       your client) or github preview (which is slow or fails when the notebook
       is too large)
  2. Sharing a notebook with others in a simple way
  3. Pointing to detailed documentation in your analysis Google docs
  4. Reviewing someone's notebook
  5. Comparing multiple notebooks against each other in different browser
     windows
  6. Taking a snapshot / checkpoint of a notebook as a backup or before making
     changes
     - This is a lightweight alternative to "unit testing" to capture the
       desired behavior of a notebook
     - One can take a snapshot and visually compare multiple notebooks
       side-by-side for changes

### Detailed instructions

- You can get details by running:

  ```bash
  > dev_scripts/notebooks/publish_notebook.py -h
  ```

- Plug-in for Chrome
  [my-s3-browser](https://chrome.google.com/webstore/detail/my-s3-browser/lgkbddebikceepncgppakonioaopmbkk?hl=en)

### Publish notebooks

- Make sure that your environment is set up properly

  ```bash
  > more ~/.aws/credentials
  [ck]
  aws_access_key_id=**
  aws_secret_access_key=**

  > printenv | grep HELPERS_
  HELPERS_AWS_PROFILE=ck
  ```

- If you don't have them, you need to re-run `source dev_scripts/setenv.sh` in
  all the shells. It might be easier to kill that tmux session and restart it

  ```bash
  > tmux kill-session --t limeXYZ

  > ~/go_lem.sh XYZ
  ```

- Inside or outside a Docker bash run

  ```bash
  > publish_notebook.py --file http://127.0.0.1:2908/notebooks/notebooks/Task40_Optimizer.ipynb --action publish_on_s3
  ```

- The file is copied to S3

  ```bash
  Copying './Task40_Optimizer.20210717_010806.html' to
  's3://alphamatic-data/notebooks/Task40_Optimizer.20210717_010806.html'
  ```

- You can also save the data locally:

  ```bash
  > publish_notebook.py --file
  amp/oms/notebooks/Master_forecast_processor_reader.ipynb --action publish_on_s3
  --aws_profile saml-spm-sasm
  ```

- You can also use a different path or profile by specifying it directly

  ```bash
  > publish_notebook.py \
  --file http://127.0.0.1:2908/notebooks/notebooks/Task40_Optimizer.ipynb \
  --action publish_on_s3 \
  --s3_path s3://alphamatic-data/notebooks \
  --aws_profile am
  ```

### Open a published notebook

#### Start a server

- `(cd /local/home/share/html/published_notebooks; python3 -m http.server 8000)`

- Go to the page in the local browser

#### Using the dev box

- To open a notebook saved on S3, \*outside\* a Docker container run:

  ```bash
  > publish_notebook.py --action open --file
  s3://alphamatic-data/notebooks/Task40_Optimizer.20210717_010806.html
  ```

- This opens a Chrome window through X-windows.
- To open files faster you can open a Chrome window in background with

  ```bash
  > google-chrome
  ```

- And then navigate to the path (e.g.,
  `/local/home/share/html/published_notebooks/Master_forecast_processor_reader.20220810-112328.html`)

#### Using Windows browser

- Another approach is:

  ```bash
  > aws s3 presign --expires-in 36000
  s3://alphamatic-data/notebooks/Task40_Optimizer.20210716_194400.html | xclip
  ```

- Open the link saved in the clipboard in the Windows browser
- For some reason, Chrome saves the link instead of opening, so you need to
  click on the saved link

## How to create a private fork

- Https://stackoverflow.com/questions/10065526/github-how-to-make-a-fork-of-public-repository-private
- From
  https://docs.github.com/en/github/creating-cloning-and-archiving-repositories/creating-a-repository-on-github/duplicating-a-repository

  ```bash
  > git clone --bare git@github.com:alphamatic/amp.git amp_bare

  > git push --mirror https://github.com/cryptomtc/cmamp.git
  ```

- It worked only as cryptomtc, but not using my key
