<!-- toc -->

- [Connecting Google Sheets to Pandas](#connecting-google-sheets-to-pandas)
  * [Installation](#installation)
  * [Authentication](#authentication)
    + [Official reference](#official-reference)
    + [Choose How to Log In](#choose-how-to-log-in)
    + [Service Account Key](#service-account-key)
    + [Log In with Your Google Account in the Browser](#log-in-with-your-google-account-in-the-browser)
  * [Testing gspread-pandas](#testing-gspread-pandas)

<!-- tocstop -->

# Connecting Google Sheets to Pandas

- There are two layers of the API
  - [gspread](https://docs.gspread.org/)
    - This allows to connect to Google Sheets API
  - [gspread-pandas](https://gspread-pandas.readthedocs.io)
    - This allows to interact with Google Sheets through Pandas DataFrames,
      using `gspread`

## Installation

- To check that the library is installed in the dev container, you can run:
  - In a notebook

    ```bash
    import gspread
    print(gspread.__version__)
    5.11.3

    import gspread_pandas
    print(gspread_pandas.__version__)
    3.2.3
    ```
  - In the dev container
    ```bash
    docker> python -c "import gspread; print(gspread.__version__); import gspread_pandas; print(gspread_pandas.__version__)"
    5.10.0
    ```

- If the library is not installed in the Dev container, you can install it in the
  notebook with:
  ```bash
  notebook> !pip install gspread-pandas
  ```
- Or in the Docker container with:

  ```bash
  docker> sudo /bin/bash -c "(source /venv/bin/activate; pip install gspread)"
  ```

## Authentication

- See [Choose How to Log In](#choose-how-to-log-in) to log in with a
  service account key or with your Google account in the browser
- Check if you already have the key of a service account
  ```bash
  > cat ~/.config/gspread_pandas/google_secret.json
  {
    "type": "service_account", # gitleaks:allow
    "project_id": "gspread-gp",
    "private_key_id": "...
    "private_key": "-----BEGIN PRIVATE KEY-----\n...
    "client_email": "gp-gspread@...",
    "client_id": "101087234904396404157",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
    "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/gp-gspread%40gspread-gp.iam.gserviceaccount.com",
    "universe_domain": "googleapis.com"
  }
  ```
- Note that this needs to be visible from Docker as `.config` is automatically
  mounted
  ```bash
  docker> cat ~/.config/gspread_pandas/google_secret.json
  ```

### Official reference

- Since `gspread-pandas` leverages `gspread`, you can follow the instructions
  for gspread at https://docs.gspread.org/en/v6.0.0/oauth2.html

- More details are in
  - `gspread`: https://docs.gspread.org/en/latest/oauth2.html
  - `gspread-pandas`:
    https://gspread-pandas.readthedocs.io/en/latest/configuration.html

### Choose How to Log In

- There are two ways to log in to the Google API
  - **Service account key**: a bot account with its own email and Drive
    - Works without a browser, e.g., in Docker and in CI
    - The files must be shared with the email of the service account
    - The service accounts created after April 2025 cannot create files in a
      My Drive (e.g., temporary Google Sheets): they can only read and edit the
      files shared with them
    - Needs a key file with a private key: see
      [Service Account Key](#service-account-key)
  - **OAuth client ID**: you log in with your own Google account in the browser
    - The scripts see the files that you see, and the files that they create
      are in your Drive
    - The first run opens the browser, then the login is saved and reused
    - See
      [Log In with Your Google Account in the Browser](#log-in-with-your-google-account-in-the-browser)
- The files are in `~/.config/gspread_pandas/`
  - `google_secret.json`: key of the service account
  - `google_oauth_client.json`: OAuth client ID
  - `google_oauth_token.json`: login saved after logging in the browser
- The scripts that use the Google API (e.g., `to_gsheet.py`, `from_gsheet.py`,
  `to_gdoc.py`, `from_gdoc.py`, `sync_gdoc.py`, `to_local_dir.py`,
  `invite_gh_contributors.py`) choose with `--google_auth`
  - `auto` (default): `service_account` if `google_secret.json` exists,
    otherwise `oauth` if `google_oauth_client.json` exists
    - To create a new file (e.g., `to_gsheet.py` and `to_gdoc.py` without
      `--url`), `oauth` if `google_oauth_client.json` exists, since the service
      accounts created after April 2025 cannot create files
  - `service_account`: use `google_secret.json`
  - `oauth`: log in with your Google account
  - E.g.,
    ```bash
    > to_gsheet.py --input_file data.csv --google_auth oauth --open
    ```
- In Python, use `auth_mode` or set the mode for the whole process
  ```python
  import helpers.hgoogle_drive_api as hgodrapi

  credentials = hgodrapi.get_credentials(auth_mode="oauth")
  # Or, for all the calls of `get_credentials()`.
  hgodrapi.set_global_auth_mode("oauth")
  ```

### Service Account Key

- References
  - What a service account is:
    https://cloud.google.com/iam/docs/service-account-overview
  - How to create and delete its keys:
    https://cloud.google.com/iam/docs/keys-create-delete
  - The same flow in `gspread`:
    https://docs.gspread.org/en/latest/oauth2.html#for-bots-using-service-account
  - Shared drives, where a service account can create files:
    https://developers.google.com/workspace/drive/api/guides/about-shareddrives
- Limits
  - The service account sees only the files and folders shared with its email
  - The service accounts created after April 2025 have no Drive storage, so
    they cannot create files in a My Drive, e.g., a new temporary Google Sheet:
    the request fails with `storageQuotaExceeded` ("Service Accounts do not have
    storage quota")
    - They can still read and edit the files shared with them, e.g.,
      `to_gsheet.py --url ...` writes a tab in an existing Google Sheet
    - To create files, use a shared drive (only in Google Workspace) or
      [log in with your Google account](#log-in-with-your-google-account-in-the-browser)
- In the URLs below, replace `<PROJECT_ID>` with the ID of your Google Cloud
  project, e.g., `my-project-123456`

- Step 1: create a project, or select one you already have, in the
  [Google Cloud console](https://console.cloud.google.com/)
  - New project: https://console.cloud.google.com/projectcreate
  - The project ID is in the dashboard:
    https://console.cloud.google.com/home/dashboard?project=<PROJECT_ID>
  - You can reuse the project of the OAuth client ID: its ID is the
    `project_id` in `~/.config/gspread_pandas/google_oauth_client.json`

- Step 2: enable the APIs, clicking "Enable" in each page
  - Google Drive API:
    https://console.cloud.google.com/apis/library/drive.googleapis.com?project=<PROJECT_ID>
  - Google Sheets API:
    https://console.cloud.google.com/apis/library/sheets.googleapis.com?project=<PROJECT_ID>
  - Google Docs API, for `to_gdoc.py`, `from_gdoc.py`, and `sync_gdoc.py`:
    https://console.cloud.google.com/apis/library/docs.googleapis.com?project=<PROJECT_ID>
  - The pages show "Manage" instead of "Enable" if the APIs are already enabled

- Step 3: create the service account
  - Go to
    https://console.cloud.google.com/iam-admin/serviceaccounts/create?project=<PROJECT_ID>
  - Service account name: `gspread`
  - Service account ID: `gspread`, so that the email is
    `gspread@<PROJECT_ID>.iam.gserviceaccount.com`
  - Click "Create and continue"
  - Permissions: do not select any role and click "Continue"
    - The service account accesses Drive and Sheets through the files shared
      with it, so it needs no role in the project
    - A role like "Owner" lets anybody with the key manage the whole project
  - Click "Done"

- Step 4: create the key
  - Go to https://console.cloud.google.com/iam-admin/serviceaccounts?project=<PROJECT_ID>
    and click on the email of the service account
  - Tab "Keys" -> "Add key" -> "Create new key" -> "JSON" -> "Create"
  - A file `<PROJECT_ID>-<KEY_ID>.json` is downloaded: it is the only copy of
    the private key
  - E.g.,
    ```bash
    > more ~/Downloads/gspread-gp-94afb83adb02.json
    {
      "type": "service_account", # gitleaks:allow
      "project_id": "gspread-gp",
      "private_key_id": "94afb...5258ac",
      "private_key": "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n", # gitleaks:allow
      "client_email": "gp-gspread@...",
      "client_id": "101087234904396404157",
      "auth_uri": "https://accounts.google.com/o/oauth2/auth",
      "token_uri": "https://oauth2.googleapis.com/token",
      "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
      "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/gp-gspread%40gspread-gp.iam.gserviceaccount.com",
      "universe_domain": "googleapis.com"
    }
    ```
  - If the console says that the key creation is disabled, an organization
    policy (`iam.disableServiceAccountKeyCreation`) forbids the keys: ask the
    administrator of the organization or log in with your Google account

- Step 5: move the key in the right place
  - Keep a copy of the old file, if any
    ```bash
    > mv ~/.config/gspread_pandas/google_secret.json ~/.config/gspread_pandas/google_secret.json.bak
    ```
  - Move the key and make it readable only by you
    ```bash
    > mv ~/Downloads/<PROJECT_ID>-*.json ~/.config/gspread_pandas/google_secret.json
    > chmod 600 ~/.config/gspread_pandas/google_secret.json
    ```
  - Check that it is the key of a service account
    ```bash
    > python -c "import json, os; d = json.load(open(os.path.expanduser('~/.config/gspread_pandas/google_secret.json'))); print(d['type'], d['client_email'])"
    service_account gspread@<PROJECT_ID>.iam.gserviceaccount.com
    ```
  - Check that the key is visible In the Docker container
    ```bash
    docker> more ~/.config/gspread_pandas/google_secret.json
    ...
    ```
  - Treat this file as a password: anybody with it can use the files shared
    with the service account

- Step 6: share the files with the service account
  - In Google Drive, open the Google Sheet, the Google Doc, or the folder ->
    "Share" -> paste `gspread@<PROJECT_ID>.iam.gserviceaccount.com` -> role
    "Editor" -> uncheck "Notify people" -> "Share"
  - If you don’t do this, you’ll get a `gspread.exceptions.SpreadsheetNotFound`
    exception or a `File not found` error when trying to access this
    spreadsheet from your application or a script

- Step 7: run a script with the service account
  - The default `--google_auth auto` uses the service account, since its key
    exists, unless the script creates a new file and
    `google_oauth_client.json` exists
  - E.g., write a tab in a Google Sheet shared with the service account
    ```bash
    > to_gsheet.py \
        --input_file data.csv \
        --url "<URL of a Google Sheet shared with the service account>" \
        --tabname sa_test \
        --open
    ```
  - Without `--url`, `to_gsheet.py` creates a temporary Google Sheet in the
    shared folder `test` (`_TMP_GDRIVE_FOLDER_ID` in
    `helpers/hgoogle_drive_api.py`), which must be shared with the service
    account and needs a service account with Drive storage (see Limits)

### Log In with Your Google Account in the Browser

- References
  - The OAuth flow for desktop apps:
    https://developers.google.com/identity/protocols/oauth2/native-app
  - How to configure the consent screen:
    https://developers.google.com/workspace/guides/configure-oauth-consent
  - How to create an OAuth client ID:
    https://developers.google.com/workspace/guides/create-credentials
  - When the saved login expires:
    https://developers.google.com/identity/protocols/oauth2#expiration
  - The warning for apps not verified by Google:
    https://support.google.com/cloud/answer/7454865
  - The same flow in `gspread`:
    https://docs.gspread.org/en/latest/oauth2.html#for-end-users-using-oauth-client-id
- You need an OAuth client ID of type "Desktop app", created once in a Google
  Cloud project
  - It is not a key: it identifies the app that asks you to log in, and you
    decide in the browser which account to use

- Step 1: create a project, or select one you already have, in the
  [Google Cloud console](https://console.cloud.google.com/)
  - New project: https://console.cloud.google.com/projectcreate
  - You can reuse the project of the service account

- Step 2: enable the APIs, clicking "Enable" in each page
  - [Google Drive API](https://console.cloud.google.com/apis/library/drive.googleapis.com)
  - [Google Sheets API](https://console.cloud.google.com/apis/library/sheets.googleapis.com)
  - [Google Docs API](https://console.cloud.google.com/apis/library/docs.googleapis.com),
    for `to_gdoc.py`, `from_gdoc.py`, and `sync_gdoc.py`

- Step 3: configure the consent screen in
  [Google Auth Platform](https://console.cloud.google.com/auth/overview) ->
  "Get started"
  - Older consoles call it "APIs & Services" -> "OAuth consent screen"
  - App information: any app name (e.g., `gp-scripts`) and your email as
    support email
  - Audience
    - `Internal`: only the accounts of your Google Workspace organization can
      log in
      - It can be selected only if the project belongs to the organization, i.e.,
        it was created with the organization as "Location". Otherwise, e.g., for
        a project of a `gmail.com` account or with "No organization", it is
        disabled
    - `External`: any account, e.g., also a `gmail.com` account
      - Use it if `Internal` is disabled: it works for a Google Workspace account
        too
  - Contact information: your email
  - Accept the policy and click "Create"
  - With `External`, the app starts in the "Testing" status: in
    [Audience](https://console.cloud.google.com/auth/audience) do one of
    - Click "Publish app" to move it to "In production" (suggested): the login
      does not expire, but the browser shows "Google hasn't verified this app"
    - Add your account under "Test users": the login expires after 7 days, and
      then the scripts open the browser to log in again

- Step 4: create the client ID in
  [Clients](https://console.cloud.google.com/auth/clients) -> "Create client"
  - Older consoles: "APIs & Services" -> "Credentials" -> "Create credentials"
    -> "OAuth client ID"
  - Application type: "Desktop app"
  - Name: any
  - Click "Create" and then "Download JSON" in the dialog right away, since
    the console may not show the client secret again

- Step 5: move the file in the right place
  ```bash
  > mv ~/Downloads/client_secret_*.json ~/.config/gspread_pandas/google_oauth_client.json
  > chmod 600 ~/.config/gspread_pandas/google_oauth_client.json
  ```
  - The file has an `installed` section, instead of a `type` set to
    `service_account`
    ```bash
    > python -c "import json, os; print(list(json.load(open(os.path.expanduser('~/.config/gspread_pandas/google_oauth_client.json')))))"
    ['installed']
    ```
  - The default `--google_auth auto` uses this file only if
    `google_secret.json` does not exist: otherwise pass `--google_auth oauth`

- Step 6: run a script
  ```bash
  > to_gsheet.py --input_file data.csv --google_auth oauth --open
  ```
  - The browser opens: choose your account
  - If the browser shows "Google hasn't verified this app", click "Advanced" ->
    "Go to <app name> (unsafe)"
  - Check all the boxes, i.e., the access to Drive and Sheets, and click
    "Continue"
  - The page shows "The authentication flow has completed": close it
  - The login is saved in `~/.config/gspread_pandas/google_oauth_token.json`,
    readable only by you, and the next runs do not open the browser
  - Treat this file as a password: it gives access to your Drive

- To log in with another account, delete the saved login and run a script again
  ```bash
  > rm ~/.config/gspread_pandas/google_oauth_token.json
  ```
- To remove the access of the app to your account, use
  https://myaccount.google.com/connections
- In Docker, the browser cannot open
  - Log in once on the host: `~/.config` is mounted in the container, so the
    container uses the saved login
- The scripts create the files as your account, so your account needs access to
  the Drive folders where they write
  - The temporary files (e.g., `to_gsheet.py` and `to_gdoc.py` without `--url`)
    go in the folder `test` at the top of your My Drive, created if it does not
    exist, instead of the shared folder used with the service account

- Troubleshooting
  - If the saved login does not work anymore (e.g., it expired or the client ID
    was deleted), the scripts log a warning and open the browser to log in again
  - `Error 403: access_denied`: the app is in the "Testing" status and your
    account is not a test user (see step 3)
  - `Error 403: org_internal`: the audience is `Internal` and your account is not
    in the organization
  - `Error 400: redirect_uri_mismatch`: the client ID is not of type "Desktop
    app": create a new one
  - `Request had insufficient authentication scopes`: a box was not checked in
    step 6: delete the saved login and run the script again
  - `API has not been used in project ... or it is disabled`: enable the API
    (see step 2)

## Testing gspread-pandas

- The notebook with the usage example is located at
  `amp/core/notebooks/gsheet_into_pandas_example.ipynb`.

- **Don't feel stupid if you need multiple iterations to get this stuff
  working**
  - Clicking on GUI is always a recipe for low productivity
  - Go command line and vim!
