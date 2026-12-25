"""
Use cases for this module are at:
helpers/notebooks/Master_how_to_use_hgoogle_drive_api.ipynb

Import as:

import helpers.hgoogle_drive_api as hgodrapi
"""

import argparse
import csv
import datetime
import functools
import importlib
import json
import logging
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple, Union

# Keep try-except to avoid `ModuleNotFoundError` in CI/CD (HelpersTask #1183).
try:
    # Authentication for Google API to produce credentials.
    import google.auth.credentials as goaucr  # type: ignore[possibly-unbound]
    import google.auth.exceptions as goauexc  # type: ignore[possibly-unbound]
    import google.auth.transport.requests as goatrre  # type: ignore[possibly-unbound]
    import google.oauth2.credentials as goocred  # type: ignore[possibly-unbound]
    import google.oauth2.service_account as goasea  # type: ignore[possibly-unbound]

    # Google API client for service objects (e.g., Drive, Sheets, etc.)
    import googleapiclient.discovery as godisc  # type: ignore[possibly-unbound]

    # Built on top of Google API to simplify interactions with Google Sheets.
    import gspread  # type: ignore[possibly-unbound]

    _GOOGLE_API_AVAILABLE = True
except ImportError:
    # If Google API packages are not installed, set placeholders.
    _GOOGLE_API_AVAILABLE = False

import pandas as pd

import helpers.hcache_simple as hcacsimp
import helpers.hdbg as hdbg
import helpers.hio as hio
import helpers.hmodule as hmodule
import helpers.hpandas as hpandas
import helpers.hprint as hprint
import helpers.htimer as htimer

_LOG = logging.getLogger(__name__)


def install_needed_modules(
    *, use_sudo: bool = True, venv_path: Optional[str] = None
) -> None:
    """
    Install needed modules for Google Drive API.

    :param use_sudo: whether to use sudo to install the module
    :param venv_path: path to the virtual environment E.g.,
        /Users/saggese/src/venv/client_venv.helpers
    """
    hmodule.install_module_if_not_present(
        "google",
        package_name="google-auth",
        use_sudo=use_sudo,
        use_activate=True,
        venv_path=venv_path,
    )
    hmodule.install_module_if_not_present(
        "googleapiclient",
        package_name="google-api-python-client",
        use_sudo=use_sudo,
        use_activate=True,
        venv_path=venv_path,
    )
    hmodule.install_module_if_not_present(
        "gspread",
        package_name="gspread",
        use_sudo=use_sudo,
        use_activate=True,
        venv_path=venv_path,
    )
    hmodule.install_module_if_not_present(
        "google_auth_oauthlib",
        package_name="google-auth-oauthlib",
        use_sudo=use_sudo,
        use_activate=True,
        venv_path=venv_path,
    )
    # Reload this module (hgoogle_drive_api) if already imported
    this_module_name = __name__
    if this_module_name in sys.modules:
        importlib.reload(sys.modules[this_module_name])


# #############################################################################
# Credentials
# #############################################################################


# Dir with the files to log in to the Google API.
_GOOGLE_CONFIG_DIR = os.path.join(
    os.path.expanduser("~"), ".config", "gspread_pandas"
)

# Key of a service account.
SERVICE_ACCOUNT_KEY_FILE = os.path.join(_GOOGLE_CONFIG_DIR, "google_secret.json")

# OAuth client ID of type "Desktop app", to log in with a Google account in the
# browser.
OAUTH_CLIENT_FILE = os.path.join(_GOOGLE_CONFIG_DIR, "google_oauth_client.json")

# Login saved after logging in with a Google account in the browser.
OAUTH_TOKEN_FILE = os.path.join(_GOOGLE_CONFIG_DIR, "google_oauth_token.json")

# Ways to log in to the Google API:
# - `auto`: `service_account` if `SERVICE_ACCOUNT_KEY_FILE` exists, otherwise
#   `oauth` if `OAUTH_CLIENT_FILE` exists, otherwise `service_account`
#   - To create a new file (e.g., a temporary Google Sheet), `oauth` if
#     `OAUTH_CLIENT_FILE` exists, since the service accounts created after April
#     2025 cannot create files
# - `service_account`: use the key of a service account
# - `oauth`: log in with a Google account in the browser
_GOOGLE_AUTH_MODES = ["auto", "service_account", "oauth"]

# Scopes required for making API calls.
_SCOPES = [
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/spreadsheets",
]

# How to log in to the Google API, for the whole process. It is set by
# `parse_google_auth_arg()` and used by `get_credentials()`.
_GLOBAL_AUTH_MODE = "auto"

# Doc explaining how to set up the files to log in to the Google API.
_AUTH_DOC = "docs/tools/notebooks/all.gsheet_into_pandas.how_to_guide.md"


def add_google_auth_arg(
    parser: argparse.ArgumentParser,
) -> argparse.ArgumentParser:
    """
    Add the `--google_auth` option to choose how to log in to the Google API.

    The option is applied to the whole process by `parse_google_auth_arg()`.

    :param parser: parser to add the option to
    :return: the same parser
    """
    parser.add_argument(
        "--google_auth",
        action="store",
        default="auto",
        choices=_GOOGLE_AUTH_MODES,
        help="How to log in to the Google API: `service_account` uses the key "
        "'~/.config/gspread_pandas/google_secret.json', `oauth` logs in with "
        "your Google account in the browser using the client ID "
        "'~/.config/gspread_pandas/google_oauth_client.json', `auto` uses "
        "`service_account` if its key exists and `oauth` otherwise",
    )
    return parser


def parse_google_auth_arg(args: argparse.Namespace) -> None:
    """
    Apply `--google_auth` to all the calls of `get_credentials()`.

    :param args: parsed arguments, with the option of `add_google_auth_arg()`
    """
    set_global_auth_mode(args.google_auth)


def set_global_auth_mode(auth_mode: str) -> None:
    """
    Set how to log in to the Google API, for the whole process.

    :param auth_mode: one of `_GOOGLE_AUTH_MODES`
    """
    hdbg.dassert_in(auth_mode, _GOOGLE_AUTH_MODES)
    _LOG.debug(hprint.to_str("auth_mode"))
    global _GLOBAL_AUTH_MODE
    _GLOBAL_AUTH_MODE = auth_mode


def _resolve_auth_mode(
    auth_mode: str,
    service_key_file: str,
    oauth_client_file: str,
    *,
    create_files: bool = False,
) -> str:
    """
    Get the way to log in to the Google API.

    The key of a service account is preferred, since it does not need a
    browser, unless a new file must be created: the service accounts created
    after April 2025 have no Drive storage, so they cannot create files.

    :param auth_mode: one of `_GOOGLE_AUTH_MODES`, or empty to use the mode set
        by `set_global_auth_mode()`
    :param service_key_file: path to the key of the service account, used to
        resolve `auto`
    :param oauth_client_file: path to the OAuth client ID file, used to resolve
        `auto`
    :param create_files: whether the credentials are used to create new files
        (e.g., a temporary Google Sheet)
    :return: `service_account` or `oauth`
        - `auto` gives `service_account` if `service_key_file` exists,
          otherwise `oauth` if `oauth_client_file` exists, otherwise
          `service_account`, which fails explaining how to create the key
        - `auto` with `create_files` gives `oauth` if `oauth_client_file`
          exists
    """
    if auth_mode == "":
        auth_mode = _GLOBAL_AUTH_MODE
    hdbg.dassert_in(auth_mode, _GOOGLE_AUTH_MODES)
    if auth_mode == "auto":
        if create_files and os.path.exists(oauth_client_file):
            auth_mode = "oauth"
        elif os.path.exists(service_key_file):
            auth_mode = "service_account"
        elif os.path.exists(oauth_client_file):
            auth_mode = "oauth"
        else:
            auth_mode = "service_account"
    return auth_mode


def _get_service_account_credentials(
    service_key_path: str,
) -> "goaucr.Credentials":
    """
    Get credentials for the Google API from the key of a service account.

    :param service_key_path: path to the key of the service account
    :return: Google credentials
    """
    _LOG.debug(hprint.to_str("service_key_path"))
    hdbg.dassert_file_exists(
        service_key_path,
        "Failed to read service key file: see '%s' to create it",
        _AUTH_DOC,
    )
    info = json.loads(hio.from_file(service_key_path))
    # An OAuth client ID (e.g., from `gspread_pandas`) has no `type`.
    hdbg.dassert_eq(
        info.get("type", ""),
        "service_account",
        "File '%s' is not the key of a service account. To log in with your "
        "Google account in the browser, save the OAuth client ID as '%s' and "
        "see '%s'",
        service_key_path,
        OAUTH_CLIENT_FILE,
        _AUTH_DOC,
    )
    credentials = goasea.Credentials.from_service_account_info(  # type: ignore[possibly-unbound]
        info, scopes=_SCOPES
    )
    return credentials


def _get_oauth_credentials(
    client_file: str, token_file: str
) -> "goaucr.Credentials":
    """
    Get credentials for the Google API by logging in with a Google account.

    The first time, the browser opens to log in and the login is saved in
    `token_file`, so that the next times do not need the browser.

    :param client_file: path to the OAuth client ID of type "Desktop app"
    :param token_file: path to the saved login
    :return: Google credentials
    """
    _LOG.debug(hprint.to_str("client_file token_file"))
    hdbg.dassert_file_exists(
        client_file,
        "Failed to read the OAuth client ID file: see '%s' to create it",
        _AUTH_DOC,
    )
    credentials = None
    # Use the saved login, if any.
    if os.path.exists(token_file):
        credentials = goocred.Credentials.from_authorized_user_file(  # type: ignore[possibly-unbound]
            token_file, _SCOPES
        )
        if not credentials.valid:
            # The access token lasts 1 hour: get a new one with the refresh
            # token. The refresh token expires (e.g., after 7 days for an app
            # in the "Testing" status) or is revoked: in this case, the error is
            # expected and the user logs in again in the browser, instead of
            # deleting the saved login by hand.
            try:
                credentials.refresh(goatrre.Request())  # type: ignore[possibly-unbound]
            except goauexc.RefreshError as e:  # type: ignore[possibly-unbound]
                _LOG.warning(
                    "Cannot use the saved Google login in '%s': %s",
                    token_file,
                    e,
                )
                credentials = None
    if credentials is None:
        # Import here, since only this way to log in needs the package.
        import google_auth_oauthlib.flow as gaoflow

        _LOG.warning("Opening the browser to log in to Google")
        flow = gaoflow.InstalledAppFlow.from_client_secrets_file(
            client_file, _SCOPES
        )
        credentials = flow.run_local_server(port=0)
    # Save the login, with the new access token.
    hio.to_file(token_file, credentials.to_json())
    # The file allows to use the Google account: only the user can read it.
    os.chmod(token_file, 0o600)
    return credentials


def get_credentials(
    *,
    service_key_path: Optional[str] = None,
    auth_mode: str = "",
    create_files: bool = False,
) -> "goaucr.Credentials":
    """
    Get credentials for the Google API.

    See `docs/tools/notebooks/all.gsheet_into_pandas.how_to_guide.md` to set up
    the files to log in.

    :param service_key_path: path to the key of the service account
        - Default: `SERVICE_ACCOUNT_KEY_FILE`
    :param auth_mode: one of `_GOOGLE_AUTH_MODES`, or empty to use the mode set
        by `set_global_auth_mode()` (e.g., with `--google_auth`)
    :param create_files: whether the credentials are used to create new files
        (e.g., a temporary Google Sheet), which the service accounts created
        after April 2025 cannot do
    :return: Google credentials
    """
    if not service_key_path:
        service_key_path = SERVICE_ACCOUNT_KEY_FILE
    service_key_path = os.path.join(os.path.dirname(__file__), service_key_path)
    auth_mode = _resolve_auth_mode(
        auth_mode,
        service_key_path,
        OAUTH_CLIENT_FILE,
        create_files=create_files,
    )
    _LOG.debug(hprint.to_str("auth_mode"))
    if auth_mode == "oauth":
        credentials = _get_oauth_credentials(OAUTH_CLIENT_FILE, OAUTH_TOKEN_FILE)
    else:
        credentials = _get_service_account_credentials(service_key_path)
    return credentials


# #############################################################################
# Google Sheets API
# #############################################################################


# TODO(gp): Extend this to work with v3, v4, etc.
# TODO(gp): Make it private if it's not called by anybody else.
# Each service opens its own HTTP connection, i.e., a new TCP and TLS handshake
# for each call (about 0.2 secs). Reuse the service of the same credentials
# instead of building a new one in each helper.
@functools.lru_cache(maxsize=8)
def get_sheets_service(credentials: "goaucr.Credentials") -> "godisc.Resource":
    """
    Get Google Sheets service with provided credentials.

    The service is cached for each `credentials` object, so the HTTP connection
    is reused across calls. The service is not thread-safe.

    :param credentials: Google credentials object.
    :return: Google Sheets service instance.
    """
    # Ensure credentials are provided.
    hdbg.dassert(credentials, "The 'credentials' parameter must be provided")
    # Build the Sheets service.
    sheets_service = godisc.build(  # type: ignore[possibly-unbound]
        "sheets", "v4", credentials=credentials, cache_discovery=False
    )
    return sheets_service


def _get_gsheet_id(
    credentials: "goaucr.Credentials",
    sheet_id: str,
    *,
    tab_name: Optional[str] = None,
) -> str:
    """
    Get the sheet ID from the sheet name in a Google Sheets document.

    :param credentials: Google credentials object.
    :param sheet_id: ID of the Google Sheet document.
    :param tab_name: Name of the sheet (tab) in the Google Sheets
        document.
    :return: Sheet ID of the sheet with the given name or the first
        sheet if the name is not provided.
    """
    sheets_service = get_sheets_service(credentials)
    sheet_metadata = (
        sheets_service.spreadsheets().get(spreadsheetId=sheet_id).execute()
    )
    sheets = sheet_metadata.get("sheets", [])
    if tab_name:
        for sheet in sheets:
            properties = sheet.get("properties", {})
            if properties.get("title") == tab_name:
                return properties.get("sheetId")
        raise ValueError(f"Sheet with name '{tab_name}' not found.")
    # Return the ID of the first sheet if no sheet name is provided.
    first_sheet_id = sheets[0].get("properties", {}).get("sheetId")
    return first_sheet_id


def get_gsheet_name(
    url: str,
    *,
    credentials: Optional["goaucr.Credentials"] = None,
) -> str:
    """
    Get the name of a Google Sheet from its URL.

    E.g., https://docs.google.com/spreadsheets/d/1GnnmtGTrHDwMP77VylEK0bSF_RLUV5BWf1iGmxuBQpI
    -> pitchbook.Outreach_AI_companies

    :param url: URL of the Google Sheets file.
    :param credentials: Google credentials object.
    :return: Name of the Google Sheet (spreadsheet title).
    """
    if credentials is None:
        credentials = get_credentials()
    # TODO(ai): Should we use the Sheets API instead?
    client = gspread.authorize(credentials)  # type: ignore[possibly-unbound]
    spreadsheet = client.open_by_url(url)
    tab_name = spreadsheet.title
    _LOG.debug("Retrieved sheet name: '%s'", tab_name)
    return tab_name


def add_tab_management_args(
    parser: argparse.ArgumentParser,
) -> argparse.ArgumentParser:
    """
    Add the options to rename and delete the tabs of a document.

    :param parser: parser to add the options to
    :return: the same parser
    """
    parser.add_argument(
        "--rename_tabs_file",
        action="store",
        default="",
        help='File with a line `"old tab","new tab name"` for each tab to '
        "rename, before writing. A renamed tab keeps its links. A rename "
        "already applied is skipped",
    )
    parser.add_argument(
        "--delete_other_tabs",
        action="store_true",
        help="Delete the tabs that are not written and order the other tabs "
        "as the local files. It implies overwriting the tabs with the same "
        "name. The links to the deleted tabs stop working",
    )
    return parser


def check_tab_management_args(args: argparse.Namespace) -> None:
    """
    Check the options of `add_tab_management_args()` of a script writing tabs.

    :param args: parsed arguments, with `--url`
    """
    if args.rename_tabs_file or args.delete_other_tabs:
        # A new document has no tabs to rename or delete.
        hdbg.dassert_ne(
            args.url,
            "",
            "--rename_tabs_file and --delete_other_tabs require --url",
        )


def read_tab_rename_file(file_name: str) -> List[Tuple[str, str]]:
    """
    Read the file with the tabs to rename.

    The file has one rename for each line, in CSV format, e.g.,
    ```
    "old tab","new tab name"
    "TODO, urgent","TODO"
    ```

    :param file_name: path to the file, or empty if there is nothing to rename
    :return: `(old_name, new_name)` for each non-empty line
        - A name can't be both an old and a new name, e.g., to swap two tabs
    """
    _LOG.debug(hprint.to_str("file_name"))
    if not file_name:
        return []
    hdbg.dassert_file_exists(file_name)
    lines = [
        line for line in hio.from_file(file_name).splitlines() if line.strip()
    ]
    renames = []
    for row in csv.reader(lines, skipinitialspace=True):
        names = [name.strip() for name in row]
        hdbg.dassert(
            len(names) == 2 and all(names),
            'Each line must be `"old tab","new tab name"`, not: %s',
            row,
        )
        renames.append((names[0], names[1]))
    hdbg.dassert_lt(0, len(renames), "No tabs to rename in '%s'", file_name)
    old_names = [old_name for old_name, _ in renames]
    new_names = [new_name for _, new_name in renames]
    hdbg.dassert_no_duplicates(old_names, "A tab is renamed twice")
    hdbg.dassert_no_duplicates(new_names, "Two tabs get the same name")
    hdbg.dassert_eq(
        sorted(set(old_names) & set(new_names)),
        [],
        "A name can't be both an old and a new name",
    )
    return renames


def get_tab_renames(
    tab_names: List[str], renames: List[Tuple[str, str]]
) -> List[Tuple[str, str]]:
    """
    Get the renames to apply to the tabs of a document.

    :param tab_names: names of the tabs of the document
    :param renames: `(old_name, new_name)` for each tab to rename
    :return: renames that are not already applied
        - A rename is already applied if only the new name is in the document,
          so that the same renames can be run again
    """
    pending_renames = []
    for old_name, new_name in renames:
        num_old = tab_names.count(old_name)
        if num_old == 0:
            hdbg.dassert_in(
                new_name,
                tab_names,
                "Can't find the tab '%s' to rename",
                old_name,
            )
            _LOG.warning(
                "The tab '%s' is already renamed to '%s'", old_name, new_name
            )
        else:
            hdbg.dassert_eq(num_old, 1, "Many tabs have the name '%s'", old_name)
            hdbg.dassert_not_in(
                new_name,
                tab_names,
                "Can't rename the tab '%s', since the new name is taken",
                old_name,
            )
            pending_renames.append((old_name, new_name))
    return pending_renames


def apply_tab_renames(
    tab_names: List[str], renames: List[Tuple[str, str]]
) -> List[str]:
    """
    Get the names of the tabs after the renames, without changing the document.

    :param tab_names: names of the tabs of the document
    :param renames: `(old_name, new_name)` for each tab to rename
    :return: new names, in the order of `tab_names`
    """
    new_names = dict(get_tab_renames(tab_names, renames))
    renamed_tab_names = [new_names.get(name, name) for name in tab_names]
    return renamed_tab_names


def log_tab_renames(
    renames: List[Tuple[str, str]], *, dry_run: bool = False
) -> None:
    """
    Report the renames of some tabs.

    :param renames: `(old_name, new_name)` for each tab
    :param dry_run: whether the tabs are not renamed
    """
    prefix = "[DRY_RUN] " if dry_run else ""
    for old_name, new_name in renames:
        _LOG.info("%sRenaming tab '%s' to '%s'", prefix, old_name, new_name)


def get_tabs_from_gsheet(
    url: str,
    *,
    credentials: Optional["goaucr.Credentials"] = None,
) -> List[str]:
    """
    Get all the tabs (worksheets) from a Google Sheet.

    :param url: URL of the Google Sheet.
    :param credentials: Google credentials object.
    :return: List of tab names.
    """
    if credentials is None:
        credentials = get_credentials()
    client = gspread.authorize(credentials)  # type: ignore[possibly-unbound]
    spreadsheet = client.open_by_url(url)
    return [sheet.title for sheet in spreadsheet.worksheets()]


def delete_tab_from_gsheet(
    url: str,
    tab_name: str,
    *,
    credentials: Optional["goaucr.Credentials"] = None,
) -> None:
    """
    Delete a tab (worksheet) from a Google Sheet.

    :param url: URL of the Google Sheet.
    :param tab_name: Name of the tab to delete.
    :param credentials: Google credentials object.
    """
    _LOG.debug(hprint.to_str("url tab_name"))
    if credentials is None:
        credentials = get_credentials()
    client = gspread.authorize(credentials)  # type: ignore[possibly-unbound]
    spreadsheet = client.open_by_url(url)
    worksheet = spreadsheet.worksheet(tab_name)
    spreadsheet.del_worksheet(worksheet)
    _LOG.debug("Deleted tab '%s'", tab_name)


def rename_tabs_in_gsheet(
    url: str,
    renames: List[Tuple[str, str]],
    *,
    dry_run: bool = False,
    credentials: Optional["goaucr.Credentials"] = None,
) -> None:
    """
    Rename tabs (worksheets) of a Google Sheet, keeping their gids.

    All the tabs are renamed with a single atomic request.

    :param url: URL of the Google Sheet.
    :param renames: `(old_name, new_name)` for each tab to rename, as in
        `get_tab_renames()`.
    :param dry_run: Only report the renames.
    :param credentials: Google credentials object.
    """
    _LOG.debug(hprint.to_str("url renames dry_run"))
    if credentials is None:
        credentials = get_credentials()
    client = gspread.authorize(credentials)  # type: ignore[possibly-unbound]
    spreadsheet = client.open_by_url(url)
    tab_name_to_worksheet = {
        worksheet.title: worksheet for worksheet in spreadsheet.worksheets()
    }
    pending_renames = get_tab_renames(list(tab_name_to_worksheet), renames)
    log_tab_renames(pending_renames, dry_run=dry_run)
    requests = [
        {
            "updateSheetProperties": {
                "properties": {
                    "sheetId": tab_name_to_worksheet[old_name].id,
                    "title": new_name,
                },
                "fields": "title",
            }
        }
        for old_name, new_name in pending_renames
    ]
    if requests and not dry_run:
        spreadsheet.batch_update({"requests": requests})


def reorder_tabs_in_gsheet(
    url: str,
    tab_names: List[str],
    *,
    credentials: Optional["goaucr.Credentials"] = None,
) -> None:
    """
    Set the order of the tabs (worksheets) of a Google Sheet.

    The tabs that are not in `tab_names` are placed after the others, in
    their current order.

    :param url: URL of the Google Sheet.
    :param tab_names: Names of the tabs, in the desired order.
    :param credentials: Google credentials object.
    """
    _LOG.debug(hprint.to_str("url tab_names"))
    if credentials is None:
        credentials = get_credentials()
    client = gspread.authorize(credentials)  # type: ignore[possibly-unbound]
    spreadsheet = client.open_by_url(url)
    # Map each tab name to its worksheet, to get the worksheets in the order
    # of `tab_names`.
    tab_name_to_worksheet = {
        worksheet.title: worksheet for worksheet in spreadsheet.worksheets()
    }
    worksheets = []
    for tab_name in tab_names:
        hdbg.dassert_in(
            tab_name,
            tab_name_to_worksheet,
            "The tab to reorder is not in the Google Sheet",
        )
        worksheets.append(tab_name_to_worksheet[tab_name])
    spreadsheet.reorder_worksheets(worksheets)


# #############################################################################


def _extract_file_id_from_url(url: str) -> str:
    """
    Extract the file ID from a Google Docs/Sheets/Drive URL.

    E.g.,
    https://docs.google.com/spreadsheets/d/FILE_ID/...
    https://docs.google.com/document/d/FILE_ID/...
    https://drive.google.com/file/d/FILE_ID/...

    :param url: URL of the Google Docs/Sheets/Drive file.
    :return: File ID extracted from the URL.
    """
    # Handle URLs like:
    # https://docs.google.com/spreadsheets/d/FILE_ID/...
    # https://docs.google.com/document/d/FILE_ID/...
    # https://drive.google.com/file/d/FILE_ID/...
    pattern = r"/d/([a-zA-Z0-9-_]+)"
    match = re.search(pattern, url)
    hdbg.dassert(match, "Invalid URL format: %s", url)
    file_id = match.group(1)
    _LOG.debug("Extracted file ID: '%s' from URL: '%s'", file_id, url)
    return file_id


def _extract_gid_from_url(url: str) -> Optional[str]:
    """
    Extract the gid (sheet ID) from a Google Sheets URL.

    E.g.,
    https://docs.google.com/spreadsheets/d/FILE_ID/edit?gid=123#gid=123
    -> "123"

    :param url: URL of the Google Sheets file.
    :return: gid extracted from the URL, or None if not present.
    """
    pattern = r"[?#&]gid=([0-9]+)"
    match = re.search(pattern, url)
    if match:
        gid = match.group(1)
        _LOG.debug("Extracted gid: '%s' from URL: '%s'", gid, url)
        return gid
    _LOG.debug("No gid found in URL: '%s'", url)
    return None


def get_tab_name_from_gid(
    spreadsheet_id: str,
    gid: str,
    *,
    credentials: Optional["goaucr.Credentials"] = None,
) -> str:
    """
    Get the tab name from a gid (sheet ID) in a Google Sheets document.

    :param spreadsheet_id: ID of the Google Sheet document.
    :param gid: Sheet ID (gid) to look up.
    :param credentials: Google credentials object.
    :return: Name of the sheet with the given gid.
    :raises ValueError: If no sheet with the given gid is found.
    """
    if credentials is None:
        credentials = get_credentials()
    sheets_service = get_sheets_service(credentials)
    sheet_metadata = (
        sheets_service.spreadsheets().get(spreadsheetId=spreadsheet_id).execute()
    )
    sheets = sheet_metadata.get("sheets", [])
    for sheet in sheets:
        properties = sheet.get("properties", {})
        if str(properties.get("sheetId")) == str(gid):
            return properties.get("title")
    raise ValueError(f"Sheet with gid '{gid}' not found in spreadsheet.")


def _build_gsheet_tab_url(sheet_id: str, gid: Union[int, str]) -> str:
    """
    Build the URL of a tab from the ID of the Google Sheet and the tab gid.

    This does not call the Google API, so use it when the gid is already known
    (e.g., `gspread.Worksheet.id`) instead of `get_gsheet_tab_url()`.

    :param sheet_id: ID of the Google Sheet (spreadsheet ID).
    :param gid: ID of the tab.
    :return: Full URL with the gid parameter.
    """
    full_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/edit?gid={gid}#gid={gid}"
    _LOG.debug("Generated full URL: '%s'", full_url)
    return full_url


def get_gsheet_tab_url(
    url: str,
    tab_name: str,
    *,
    credentials: Optional["goaucr.Credentials"] = None,
) -> str:
    """
    Generate the full URL for a specific tab in a Google Sheet.

    E.g.,
    - Input URL: https://docs.google.com/spreadsheets/d/1NLY7dTmkXmllYfewDH53z-uSRpC9-zBTTmAOB_O30DI
    - Tab name: Sheet3
    - Output: https://docs.google.com/spreadsheets/d/1NLY7dTmkXmllYfewDH53z-uSRpC9-zBTTmAOB_O30DI/edit?gid=229426446#gid=229426446

    :param url: URL of the Google Sheets file.
    :param tab_name: Name of the tab to generate the URL for.
    :param credentials: Google credentials object.
    :return: Full URL with the gid parameter for the specified tab.
    """
    if credentials is None:
        credentials = get_credentials()
    hdbg.dassert(tab_name, "tab_name parameter must be provided")
    # Extract the spreadsheet ID from the URL.
    sheet_id = _extract_file_id_from_url(url)
    _LOG.debug("Extracted sheet_id: '%s' from URL: '%s'", sheet_id, url)
    # Get the gid for the specified tab.
    gid = _get_gsheet_id(credentials, sheet_id, tab_name=tab_name)
    _LOG.debug("Retrieved gid: '%s' for tab: '%s'", gid, tab_name)
    full_url = _build_gsheet_tab_url(sheet_id, gid)
    return full_url


def _batch_update_gsheet(
    credentials: "goaucr.Credentials",
    sheet_id: str,
    requests: List[Dict[str, Any]],
) -> None:
    """
    Apply many requests to a Google Sheet with a single API call.

    Each API call costs a network round trip (about 0.5 secs), so the requests
    are sent together instead of one by one. The requests are applied in order.

    :param credentials: Google credentials object.
    :param sheet_id: ID of the Google Sheet (spreadsheet ID).
    :param requests: requests of `spreadsheets.batchUpdate`, e.g., the ones
        built by `_get_freeze_rows_request()`
    """
    _LOG.debug(hprint.to_str("sheet_id"))
    hdbg.dassert_lt(0, len(requests), "At least one request is needed")
    sheets_service = get_sheets_service(credentials)
    response = (
        sheets_service.spreadsheets()
        .batchUpdate(spreadsheetId=sheet_id, body={"requests": requests})
        .execute()
    )
    _LOG.debug("response: %s", response)


def _get_freeze_rows_request(
    tab_id: int, num_rows_to_freeze: int
) -> Dict[str, Any]:
    """
    Get the request to freeze the first rows of a sheet.

    The rows are not made bold: use `_get_bold_rows_request()` for that.

    :param tab_id: ID of the sheet (tab) to freeze rows in, e.g.,
        `gspread.Worksheet.id`. Passing the ID avoids a read request to
        look it up from the tab name.
    :param num_rows_to_freeze: number of rows to freeze (starting from row 0)
    :return: request for `_batch_update_gsheet()`
    """
    hdbg.dassert_lt(0, num_rows_to_freeze)
    request = {
        "updateSheetProperties": {
            "properties": {
                "sheetId": tab_id,
                "gridProperties": {"frozenRowCount": num_rows_to_freeze},
            },
            "fields": "gridProperties.frozenRowCount",
        }
    }
    return request


def _get_bold_rows_request(tab_id: int, num_rows_to_bold: int) -> Dict[str, Any]:
    """
    Get the request to make the first rows of a sheet bold.

    :param tab_id: ID of the sheet (tab) to make the rows bold in
    :param num_rows_to_bold: number of rows to make bold (starting from row 0)
    :return: request for `_batch_update_gsheet()`
    """
    _LOG.debug(hprint.to_str("tab_id num_rows_to_bold"))
    hdbg.dassert_lt(0, num_rows_to_bold, "At least one row must be bold")
    request = {
        "repeatCell": {
            "range": {
                "sheetId": tab_id,
                "startRowIndex": 0,
                "endRowIndex": num_rows_to_bold,
            },
            "cell": {
                "userEnteredFormat": {
                    "textFormat": {
                        "bold": True,
                    }
                }
            },
            "fields": "userEnteredFormat.textFormat.bold",
        }
    }
    return request


def _get_row_height_request(tab_id: int, height: int) -> Dict[str, Any]:
    """
    Get the request to set the height of all the rows of a sheet.

    :param tab_id: ID of the sheet (tab) to set the row height in
    :param height: height of the rows in pixels
    :return: request for `_batch_update_gsheet()`
    """
    _LOG.debug(hprint.to_str("tab_id height"))
    # A range with no `endIndex` is unbounded, i.e., it goes up to the last row
    # of the tab, so there is no need to read the number of rows.
    request = {
        "updateDimensionProperties": {
            "range": {
                "sheetId": tab_id,
                "dimension": "ROWS",
                "startIndex": 0,
            },
            "properties": {"pixelSize": height},
            "fields": "pixelSize",
        }
    }
    return request


# Map the cell style exposed to the users to the Sheets API `wrapStrategy`.
CELL_STYLE_TO_WRAP_STRATEGY: Dict[str, str] = {
    "clip": "CLIP",
    "wrap": "WRAP",
    "overflow": "OVERFLOW_CELL",
}


def _get_text_wrapping_request(tab_id: int, cell_style: str) -> Dict[str, Any]:
    """
    Get the request to set the text wrapping of all the cells of a sheet.

    :param tab_id: ID of the sheet (tab) to set text wrapping in
    :param cell_style: style of the cells, i.e., a key of
        `CELL_STYLE_TO_WRAP_STRATEGY`
        - `clip`: cut the text at the cell border
        - `wrap`: wrap the text in multiple lines
        - `overflow`: let the text spill over the empty neighbor cells
    :return: request for `_batch_update_gsheet()`
    """
    _LOG.debug(hprint.to_str("tab_id cell_style"))
    hdbg.dassert_in(
        cell_style,
        CELL_STYLE_TO_WRAP_STRATEGY,
        "Invalid cell style",
    )
    wrap_strategy = CELL_STYLE_TO_WRAP_STRATEGY[cell_style]
    # A range with only the `sheetId` is unbounded, i.e., it covers all the rows
    # and columns of the tab, so there is no need to read the size of the tab.
    request = {
        "repeatCell": {
            "range": {
                "sheetId": tab_id,
            },
            "cell": {
                "userEnteredFormat": {
                    "wrapStrategy": wrap_strategy,
                }
            },
            "fields": "userEnteredFormat.wrapStrategy",
        }
    }
    return request


def _get_auto_resize_rows_request(tab_id: int, num_rows: int) -> Dict[str, Any]:
    """
    Get the request to fit the height of the first rows to their content.

    This is needed for wrapped cells, since a fixed row height would hide the
    wrapped lines. The request must come after the data is written, since the
    Sheets API computes the height from the content of the rows.

    :param tab_id: ID of the sheet (tab) to resize the rows in
    :param num_rows: number of rows to resize (starting from row 0)
    :return: request for `_batch_update_gsheet()`
    """
    _LOG.debug(hprint.to_str("tab_id num_rows"))
    hdbg.dassert_lt(0, num_rows, "At least one row must be resized")
    request = {
        "autoResizeDimensions": {
            "dimensions": {
                "sheetId": tab_id,
                "dimension": "ROWS",
                "startIndex": 0,
                "endIndex": num_rows,
            }
        }
    }
    return request


def _read_worksheet(worksheet: "gspread.Worksheet") -> pd.DataFrame:
    """
    Read the content of a worksheet (tab) as a DataFrame.

    The first row is the header. A tab with only the header gives a DataFrame
    with the columns and no rows. A tab with no cells gives a DataFrame with no
    columns.

    :param worksheet: worksheet to read
    :return: DataFrame with the content of the worksheet
    """
    _LOG.debug("Reading worksheet '%s'", worksheet.title)
    data = worksheet.get_all_records()
    if data:
        df = pd.DataFrame(data)
    else:
        # There are no data rows: keep the header, if any, so that the columns
        # are not lost.
        header = worksheet.row_values(1)
        df = pd.DataFrame(columns=header)
    return df


def from_gsheet(
    url: str,
    *,
    tab_name: Optional[str] = None,
    credentials: Optional["goaucr.Credentials"] = None,
) -> pd.DataFrame:
    """
    Read data from a Google Sheet.

    :param url: URL of the Google Sheets file.
    :param tab_name: Name of the tab to read (default: first sheet if
        not specified).
    :param credentials: Google credentials object.
    :return: pandas DataFrame with the sheet data.
    """
    if credentials is None:
        credentials = get_credentials()
    client = gspread.authorize(credentials)  # type: ignore[possibly-unbound]
    spreadsheet = client.open_by_url(url)
    if tab_name is None:
        # Read the first sheet.
        worksheet = spreadsheet.get_worksheet(0)
    else:
        # Read the specified sheet.
        worksheet = spreadsheet.worksheet(tab_name)
    df = _read_worksheet(worksheet)
    hdbg.dassert_lt(0, len(df), "The sheet '%s' is empty", tab_name)
    _LOG.debug("Data fetched")
    return df


def from_gsheet_all_tabs(
    url: str,
    *,
    credentials: Optional["goaucr.Credentials"] = None,
) -> Dict[str, pd.DataFrame]:
    """
    Read all the tabs (worksheets) from a Google Sheet, including empty ones.

    The data is read directly from the Google Sheet, without using the cache.

    :param url: URL of the Google Sheets file.
    :param credentials: Google credentials object.
    :return: map from the tab name to its DataFrame, in the order of the tabs
        in the Google Sheet
    """
    _LOG.debug(hprint.to_str("url"))
    if credentials is None:
        credentials = get_credentials()
    client = gspread.authorize(credentials)  # type: ignore[possibly-unbound]
    spreadsheet = client.open_by_url(url)
    # Read every tab, keeping the empty ones so that there is one DataFrame per
    # tab. The tab names are unique in a Google Sheet.
    tab_name_to_df: Dict[str, pd.DataFrame] = {}
    for worksheet in spreadsheet.worksheets():
        tab_name_to_df[worksheet.title] = _read_worksheet(worksheet)
    _LOG.debug("Read %s tabs", len(tab_name_to_df))
    return tab_name_to_df


def _add_worksheet(
    spreadsheet: "gspread.Spreadsheet", tab_name: str
) -> "gspread.Worksheet":
    """
    Add an empty tab at the end of a Google Sheet.

    :param spreadsheet: Google Sheet to add the tab to
    :param tab_name: name of the new tab
    :return: the new tab
    """
    _LOG.debug("Tab '%s' not found, creating a new tab with that name", tab_name)
    worksheet = spreadsheet.add_worksheet(title=tab_name, rows="100", cols="20")
    return worksheet


def _write_df_to_worksheet(
    df: pd.DataFrame,
    spreadsheet: "gspread.Spreadsheet",
    worksheet: "gspread.Worksheet",
    *,
    url: str,
    freeze_rows: bool,
    bold_header: bool,
    cell_style: str,
    credentials: "goaucr.Credentials",
) -> None:
    """
    Replace the content of a tab with a DataFrame and format the tab.

    :param df: data to write
    :param spreadsheet: Google Sheet that holds the tab
    :param worksheet: tab to write to
    :param url: URL of the Google Sheet, only used for logging
    :param freeze_rows: whether to freeze the header row
    :param bold_header: whether to make the header row bold
    :param cell_style: style of the cells, as in `to_gsheet()`
    :param credentials: Google credentials object
    """
    # The ID of the tab is known from the worksheet, so there is no need to look
    # it up from the tab name with a read request.
    tab_id = worksheet.id
    # Clear and write data.
    worksheet.clear()
    # Replace NaN/inf values with empty strings for JSON compatibility.
    df_clean = df.fillna("").replace([float("inf"), float("-inf")], "")
    values = [df_clean.columns.values.tolist()] + df_clean.values.tolist()
    # A DataFrame with no columns (i.e., an empty tab) has nothing to write.
    if len(df.columns) > 0:
        worksheet.update("A1", values)
    # Format the tab, after writing the data. The requests are applied in order
    # with a single API call, instead of one API call for each format.
    requests: List[Dict[str, Any]] = []
    # Freeze the header row and set the row height.
    if freeze_rows:
        requests.append(_get_freeze_rows_request(tab_id, 1))
        requests.append(_get_row_height_request(tab_id, 20))
    # Make the header row bold.
    if bold_header:
        requests.append(_get_bold_rows_request(tab_id, 1))
    # Set the style of the cells.
    if cell_style:
        requests.append(_get_text_wrapping_request(tab_id, cell_style))
    # A fixed row height (e.g., set above when freezing the rows) would hide the
    # wrapped lines, so fit the height of the rows (header and data) to their
    # content.
    if cell_style == "wrap":
        requests.append(_get_auto_resize_rows_request(tab_id, len(df) + 1))
    if requests:
        _batch_update_gsheet(credentials, spreadsheet.id, requests)
    _LOG.info(
        "Data written to:\ntab '%s'\nGoogle Sheet '%s'", worksheet.title, url
    )
    # Build the URL from the known ID instead of reading it from the Google
    # Sheet.
    _LOG.info("url=%s", _build_gsheet_tab_url(spreadsheet.id, tab_id))


def to_gsheet(
    df: pd.DataFrame,
    url: str,
    *,
    tab_name: Optional[str] = "new_data",
    freeze_rows: bool = False,
    bold_header: bool = False,
    cell_style: str = "",
    credentials: Optional["goaucr.Credentials"] = None,
) -> None:
    """
    Write data to a specified Google Sheet and tab.

    :param df: Data to be written.
    :param url: URL of the Google Sheet.
    :param tab_name: Name of the tab where the data will be written.
    :param freeze_rows: If True, freeze the header row.
    :param bold_header: If True, make the header row bold.
    :param cell_style: Style of the cells, i.e., a key of
        `CELL_STYLE_TO_WRAP_STRATEGY`
        - `""`: leave the style of the cells untouched
        - `clip`: cut the text at the cell border
        - `wrap`: wrap the text in multiple lines
        - `overflow`: let the text spill over the empty neighbor cells
    :param credentials: Google credentials object.
    """
    # Check the style before touching the Google Sheet.
    if cell_style:
        hdbg.dassert_in(
            cell_style,
            CELL_STYLE_TO_WRAP_STRATEGY,
            "Invalid cell style",
        )
    if credentials is None:
        credentials = get_credentials()
    client = gspread.authorize(credentials)  # type: ignore[possibly-unbound]
    spreadsheet = client.open_by_url(url)
    # Try to get existing worksheet or create new one.
    try:
        worksheet = spreadsheet.worksheet(tab_name)
    except gspread.exceptions.WorksheetNotFound:  # type: ignore[possibly-unbound]
        worksheet = _add_worksheet(spreadsheet, tab_name)
    _write_df_to_worksheet(
        df,
        spreadsheet,
        worksheet,
        url=url,
        freeze_rows=freeze_rows,
        bold_header=bold_header,
        cell_style=cell_style,
        credentials=credentials,
    )


def to_gsheet_tabs(
    tab_name_to_df: Dict[str, pd.DataFrame],
    url: str,
    *,
    freeze_rows: bool = False,
    bold_header: bool = False,
    cell_style: str = "",
    credentials: Optional["goaucr.Credentials"] = None,
) -> None:
    """
    Write many DataFrames to a Google Sheet, one tab for each.

    This is faster than calling `to_gsheet()` for each tab, since the Google
    Sheet is opened and its tabs are listed only once.

    :param tab_name_to_df: Map from the name of the tab to the data to write.
        The tabs that do not exist are added at the end.
    :param url: URL of the Google Sheet.
    :param freeze_rows: If True, freeze the header row.
    :param bold_header: If True, make the header row bold.
    :param cell_style: Style of the cells, as in `to_gsheet()`.
    :param credentials: Google credentials object.
    """
    _LOG.debug(hprint.to_str("url freeze_rows bold_header cell_style"))
    # Check the style before touching the Google Sheet.
    if cell_style:
        hdbg.dassert_in(
            cell_style,
            CELL_STYLE_TO_WRAP_STRATEGY,
            "Invalid cell style",
        )
    if credentials is None:
        credentials = get_credentials()
    client = gspread.authorize(credentials)  # type: ignore[possibly-unbound]
    spreadsheet = client.open_by_url(url)
    # Get all the existing tabs with a single request, instead of one request
    # for each tab.
    tab_name_to_worksheet = {
        worksheet.title: worksheet for worksheet in spreadsheet.worksheets()
    }
    for tab_name, df in tab_name_to_df.items():
        with htimer.TimedScope(logging.INFO, f"Writing tab '{tab_name}'"):
            if tab_name in tab_name_to_worksheet:
                worksheet = tab_name_to_worksheet[tab_name]
            else:
                worksheet = _add_worksheet(spreadsheet, tab_name)
            _write_df_to_worksheet(
                df,
                spreadsheet,
                worksheet,
                url=url,
                freeze_rows=freeze_rows,
                bold_header=bold_header,
                cell_style=cell_style,
                credentials=credentials,
            )


# #############################################################################
# Tabs stored in files
# #############################################################################


def _get_tab_file_prefix(file_name: str, ext: str) -> str:
    """
    Get the prefix of the files that store the tabs of a document.

    E.g., with `.csv`: `dir/data.csv` -> `dir/data`,
    `dir/data.v2` -> `dir/data.v2`

    :param file_name: file name passed by the user, with or without the
        extension
    :param ext: extension of the files, e.g., `.csv`
    :return: file name without the extension
    """
    prefix, file_ext = os.path.splitext(file_name)
    if file_ext != ext:
        prefix = file_name
    return prefix


def _encode_tab_name(tab_name: str) -> str:
    """
    Encode a tab name so that it can be used in a file name.

    Only the characters that are not safe in a file name are replaced with
    `%XX`, where `XX` is the hex code of the character. The other characters,
    including the spaces, are kept. `_decode_tab_name()` reverses it.

    E.g., `My Data` -> `My Data`, `a/b` -> `a%2Fb`, `100%` -> `100%25`

    :param tab_name: name of the tab
    :return: encoded name
    """
    # Match `%`, so that the decoding is not ambiguous, the path separators,
    # the characters that some file systems do not allow, and the control
    # characters.
    unsafe_chars_re = r'[%/\\:*?"<>|\x00-\x1f\x7f]'
    tab_name_enc = re.sub(
        unsafe_chars_re, lambda m: "%%%02X" % ord(m.group()), tab_name
    )
    return tab_name_enc


def _decode_tab_name(tab_name_enc: str) -> str:
    """
    Decode a tab name encoded with `_encode_tab_name()`.

    :param tab_name_enc: encoded name
    :return: name of the tab
    """
    # Replace each `%XX` with the character that has the hex code `XX`.
    tab_name = re.sub(
        r"%([0-9A-F]{2})", lambda m: chr(int(m.group(1), 16)), tab_name_enc
    )
    return tab_name


def get_tab_file_name(
    output_file: str, tab_id: int, tab_name: str, ext: str
) -> str:
    """
    Build the name of the file that stores a tab of a document.

    The name is `<output_file without ext>.<tab_id>.<tab_name><ext>`, where
    the tab name is encoded to be safe in a file name.

    E.g., `data.csv`, `1`, `My Data`, `.csv` -> `data.1.My Data.csv`

    :param output_file: file name passed by the user, with or without the
        extension
    :param tab_id: position of the tab in the document, starting from 0
    :param tab_name: name of the tab
    :param ext: extension of the file, e.g., `.csv`
    :return: name of the file storing the tab
    """
    _LOG.debug(hprint.to_str("output_file tab_id tab_name ext"))
    prefix = _get_tab_file_prefix(output_file, ext)
    tab_name_enc = _encode_tab_name(tab_name)
    tab_file = f"{prefix}.{tab_id}.{tab_name_enc}{ext}"
    _LOG.debug("return=%s", tab_file)
    return tab_file


def get_tab_csv_file_name(output_file: str, tab_id: int, tab_name: str) -> str:
    """
    Build the name of the CSV file that stores a tab of a Google Sheet.

    See `get_tab_file_name()`.
    """
    return get_tab_file_name(output_file, tab_id, tab_name, ".csv")


def get_tab_files(
    input_file: str, ext: str, *, allow_empty: bool = False
) -> List[Tuple[int, str, str]]:
    """
    Find the files that store the tabs of a document.

    This is the inverse of `get_tab_file_name()`. It looks in the dir of
    `input_file` for the files named `<input_file without ext>.<ID>.<name><ext>`
    and ignores the other files.

    :param input_file: file name passed by the user, with or without the
        extension
    :param ext: extension of the files, e.g., `.csv`
    :param allow_empty: return an empty list, instead of failing, if there are
        no files
    :return: `(tab_id, tab_name, tab_file)` for each file, sorted by `tab_id`
        ```
        [(0, 'Sheet1', 'dir/data.0.Sheet1.csv'),
         (1, 'My Data', 'dir/data.1.My Data.csv')]
        ```
    """
    _LOG.debug(hprint.to_str("input_file ext allow_empty"))
    prefix = _get_tab_file_prefix(input_file, ext)
    dir_name = os.path.dirname(prefix)
    prefix_name = os.path.basename(prefix)
    # Match `<prefix>.<ID>.<encoded tab name><ext>`, e.g., `data.2.My Data.csv`.
    tab_file_re = re.compile(
        rf"""
        ^{re.escape(prefix_name)}
        \.(?P<tab_id>\d+)       # Position of the tab.
        \.(?P<tab_name_enc>.+)  # Encoded tab name.
        {re.escape(ext)}$
        """,
        re.VERBOSE,
    )
    # Collect the files that match.
    tab_files = []
    for file_name in os.listdir(dir_name or "."):
        tab_file = os.path.join(dir_name, file_name)
        match = tab_file_re.match(file_name)
        if match and os.path.isfile(tab_file):
            tab_id = int(match.group("tab_id"))
            tab_name = _decode_tab_name(match.group("tab_name_enc"))
            tab_files.append((tab_id, tab_name, tab_file))
    if not allow_empty:
        hdbg.dassert_lt(
            0, len(tab_files), "No tab files found for '%s'", input_file
        )
    # Sort by position, so that the order of the tabs is the same as the
    # original document.
    tab_files = sorted(tab_files, key=lambda x: x[0])
    # Each tab must have its own position and name.
    hdbg.dassert_no_duplicates(
        [tab_id for tab_id, _, _ in tab_files], "Duplicated tab IDs"
    )
    hdbg.dassert_no_duplicates(
        [tab_name for _, tab_name, _ in tab_files], "Duplicated tab names"
    )
    _LOG.debug("Found %s tab files", len(tab_files))
    return tab_files


def get_tab_csv_files(input_file: str) -> List[Tuple[int, str, str]]:
    """
    Find the CSV files that store the tabs of a Google Sheet.

    See `get_tab_files()`.
    """
    return get_tab_files(input_file, ".csv")


# #############################################################################
# Google file API
# #############################################################################


def _get_gdrive_service(credentials: "goaucr.Credentials") -> "godisc.Resource":
    """
    Get Google Drive service with provided credentials.

    :param credentials: Google credentials object.
    :return: Google Drive service instance.
    """
    # Ensure credentials are provided.
    hdbg.dassert(credentials, "The 'credentials' parameter must be provided")
    # Build the drive service.
    gdrive_service = godisc.build(  # type: ignore[possibly-unbound]
        "drive", "v3", credentials=credentials, cache_discovery=False
    )
    return gdrive_service


def get_google_file_name(credentials: "goaucr.Credentials", file_id: str) -> str:
    """
    Get the name of a Google Drive file.

    :param credentials: Google credentials object.
    :param file_id: ID of the file.
    :return: name of the file.
    """
    service = _get_gdrive_service(credentials)
    metadata = (
        service.files()
        .get(fileId=file_id, fields="name", supportsAllDrives=True)
        .execute()
    )
    file_name = metadata["name"]
    return file_name


def get_google_file_modified_time(
    credentials: "goaucr.Credentials", file_id: str
) -> datetime.datetime:
    """
    Get the time of the last change of a Google Drive file.

    :param credentials: Google credentials object.
    :param file_id: ID of the file.
    :return: time of the last change, with time zone.
    """
    service = _get_gdrive_service(credentials)
    metadata = (
        service.files()
        .get(fileId=file_id, fields="modifiedTime", supportsAllDrives=True)
        .execute()
    )
    # E.g., `2026-12-05T17:54:00.123Z`.
    modified_time = datetime.datetime.fromisoformat(metadata["modifiedTime"])
    return modified_time


def export_google_file(
    credentials: "goaucr.Credentials", file_id: str, mime_type: str
) -> bytes:
    """
    Export a Google Docs/Sheets/Slides file to a given format.

    :param credentials: Google credentials object.
    :param file_id: ID of the file.
    :param mime_type: MIME type of the export format, e.g., `text/markdown`.
    :return: content of the exported file.
    """
    service = _get_gdrive_service(credentials)
    content = (
        service.files().export(fileId=file_id, mimeType=mime_type).execute()
    )
    return content


def _create_new_google_document(
    credentials: "goaucr.Credentials",
    doc_name: str,
    doc_type: str,
) -> str:
    """
    Create a new Google document (Sheet or Doc).

    :param credentials: Google credentials object.
    :param doc_name: The name of the new Google document.
    :param doc_type: The type of the Google document ('sheets' or
        'docs').
    :return: doc_id. The ID of the created document in Google Drive.
    """
    if doc_type not in ["sheets", "docs"]:
        raise ValueError("Invalid doc_type. Must be 'sheets' or 'docs'.")
    # Build the service for the respective document type.
    service = godisc.build(  # type: ignore[possibly-unbound]
        doc_type,
        "v4" if doc_type == "sheets" else "v1",
        credentials=credentials,
        cache_discovery=False,
    )
    # Create the document with the specified name.
    document = {"properties": {"title": doc_name}}
    create_method = (
        service.spreadsheets().create
        if doc_type == "sheets"
        else service.documents().create
    )
    response = create_method(
        body=document,
        fields="spreadsheetId" if doc_type == "sheets" else "documentId",
    ).execute()
    # Extract the document ID.
    doc_id = response.get(
        "spreadsheetId" if doc_type == "sheets" else "documentId"
    )
    return doc_id


def move_gfile_to_dir(
    gfile_id: str,
    folder_id: str,
    *,
    credentials: Optional["goaucr.Credentials"] = None,
) -> dict:
    """
    Move a Google file to a specified folder in Google Drive.

    :param gfile_id: The ID of the Google file.
    :param folder_id: The ID of the folder.
    :param credentials: Google credentials object.
    :return: The response from the API after moving the file.
    """
    if credentials is None:
        credentials = get_credentials()
    service = godisc.build(  # type: ignore[possibly-unbound]
        "drive", "v3", credentials=credentials, cache_discovery=False
    )
    res = (
        service.files()
        .update(
            fileId=gfile_id,
            body={},
            addParents=folder_id,
            removeParents="root",
            supportsAllDrives=True,
        )
        .execute()
    )
    return res


def share_google_file(
    gfile_id: str,
    user: str,
    *,
    credentials: Optional["goaucr.Credentials"] = None,
) -> None:
    """
    Share a Google file with a user.

    :param gfile_id: The ID of the Google file.
    :param user: The email address of the user.
    :param credentials: Google credentials object.
    """
    if credentials is None:
        credentials = get_credentials()
    # Build the Google Drive service using the provided credentials.
    # TODO(gp): -> get_gdrive_service
    service = godisc.build(  # type: ignore[possibly-unbound]
        "drive", "v3", credentials=credentials, cache_discovery=False
    )
    # Create the permission.
    parameters = {"role": "reader", "type": "user", "emailAddress": user}
    new_permission = (
        service.permissions().create(fileId=gfile_id, body=parameters).execute()
    )
    _LOG.debug(
        "The new permission ID of the document is: '%s'",
        new_permission.get("id"),
    )
    _LOG.debug("The Google file is shared with '%s'", user)


def create_empty_google_file(
    gfile_type: str,
    gfile_name: str,
    gdrive_folder_id: str,
    *,
    user: Optional[str] = None,
    credentials: Optional["goaucr.Credentials"] = None,
) -> str:
    """
    Create a new Google file (sheet or doc) and move it to a specified folder.

    :param gfile_type: the type of the Google file ('sheet' or 'doc').
    :param gfile_name: the name of the new Google file.
    :param gdrive_folder_id: the ID of the Google Drive folder.
    :param user: the email address of the user to share the Google file.
    :param credentials: Google credentials object for API access.
    :return: the ID of the created Google file, or None if an error
        occurred.
    """
    if credentials is None:
        credentials = get_credentials()
    # Create the new Google file (either Sheet or Doc).
    if gfile_type == "sheet":
        gfile_id = _create_new_google_document(
            credentials,
            doc_name=gfile_name,
            doc_type="sheets",
        )
    elif gfile_type == "doc":
        gfile_id = _create_new_google_document(
            credentials,
            doc_name=gfile_name,
            doc_type="docs",
        )
    else:
        raise ValueError(f"Invalid gfile_type={gfile_type}")
    _LOG.debug("Created a new Google %s '%s'", gfile_type, gfile_name)
    # Move the Google file to the specified folder.
    if gdrive_folder_id:
        move_gfile_to_dir(gfile_id, gdrive_folder_id, credentials=credentials)
    # Share the Google file to the user and send an email.
    if user:
        share_google_file(gfile_id, user, credentials=credentials)
        _LOG.debug(
            "The new Google '%s': '%s' is shared with '%s'",
            gfile_type,
            gfile_name,
            user,
        )
    # Return the file ID.
    return gfile_id


def create_or_overwrite_with_timestamp(
    file_name: str,
    folder_id: str,
    *,
    file_type: str = "sheets",
    overwrite: bool = False,
    credentials: Optional["goaucr.Credentials"] = None,
) -> str:
    """
    Create or overwrite a Google Sheet or Google Doc with a timestamp in a
    specific Google Drive folder.

    :param file_name: Name for the file (timestamp will be added).
    :param folder_id: Google Drive folder ID where the file will be
        created or updated.
    :param file_type: Type of file to create ('sheets' or 'docs').
    :param overwrite: If True, overwrite an existing file. Otherwise,
        create a new file.
    :param credentials: Google credentials object.
    :return: The ID of the created or overwritten file.
    """
    if credentials is None:
        credentials = get_credentials()
    # Authenticate with Google APIs using the provided credentials.
    # TODO(gp): -> get_gdrive_service
    drive_service = godisc.build("drive", "v3", credentials=credentials)  # type: ignore[possibly-unbound]
    if file_type == "sheets":
        mime_type = "application/vnd.google-apps.spreadsheet"
    elif file_type == "docs":
        mime_type = "application/vnd.google-apps.document"
    else:
        raise ValueError("Invalid file_type. Must be 'sheets' or 'docs'.")
    query = (
        f"'{folder_id}' in parents and mimeType = '{mime_type}'"
        f" and name contains '{file_name}'"
    )
    response = (
        drive_service.files()
        .list(
            q=query,
            fields="files(id, name)",
            includeItemsFromAllDrives=True,
            supportsAllDrives=True,
        )
        .execute()
    )
    files = response.get("files", [])
    # Check if overwriting or creating new file.
    if files and overwrite:
        file_id = files[0]["id"]
        _LOG.debug("Overwriting existing file '%s'", files[0]["name"])
    else:
        # Create new file with timestamp.
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        new_file_name = f"{file_name}_{timestamp}"
        file_metadata = {
            "name": new_file_name,
            "mimeType": mime_type,
            "parents": [folder_id],
        }
        file = (
            drive_service.files()
            .create(body=file_metadata, fields="id", supportsAllDrives=True)
            .execute()
        )
        file_id = file.get("id")
        _LOG.debug(
            "New file '%s' created successfully in folder '%s'",
            new_file_name,
            folder_id,
        )
    return file_id


# Google Drive folder ('test') where temporary Google Sheets are created, when
# logging in with the key of a service account. It is the same folder that
# contains the temporary Sheet used by `save_df_to_tmp_gsheet()`.
_TMP_GDRIVE_FOLDER_ID = "1HTyRpbb4tFqRxjX6yQgosmCcpVxcF6X9"

# Name of the folder at the top of "My Drive" where temporary files are created,
# when logging in with a Google account, which may not have access to
# `_TMP_GDRIVE_FOLDER_ID`.
_USER_TMP_GDRIVE_FOLDER_NAME = "test"


def _get_tmp_gdrive_folder_id(credentials: "goaucr.Credentials") -> str:
    """
    Get the ID of the Google Drive folder where temporary files are created.

    :param credentials: Google credentials object
    :return: ID of the folder
        - With the key of a service account: `_TMP_GDRIVE_FOLDER_ID`
        - With a Google account: the folder `_USER_TMP_GDRIVE_FOLDER_NAME` at
          the top of "My Drive", created if it does not exist
    """
    if isinstance(credentials, goocred.Credentials):  # type: ignore[possibly-unbound]
        folder_name = _USER_TMP_GDRIVE_FOLDER_NAME
        service = _get_gdrive_service(credentials)
        query = (
            f"name = '{folder_name}' and 'root' in parents"
            " and mimeType = 'application/vnd.google-apps.folder'"
            " and trashed = false"
        )
        response = service.files().list(q=query, fields="files(id)").execute()
        folder_ids = [file["id"] for file in response.get("files", [])]
        hdbg.dassert_lte(
            len(folder_ids),
            1,
            "Found many folders '%s' at the top of My Drive: %s",
            folder_name,
            folder_ids,
        )
        if folder_ids:
            folder_id = folder_ids[0]
        else:
            _LOG.info("Creating folder '%s' in My Drive", folder_name)
            folder_id = create_google_drive_folder(
                folder_name, "root", credentials=credentials
            )
    else:
        folder_id = _TMP_GDRIVE_FOLDER_ID
    _LOG.debug(hprint.to_str("folder_id"))
    return folder_id


def create_tmp_gsheet(
    *,
    folder_id: str = "",
    credentials: Optional["goaucr.Credentials"] = None,
) -> str:
    """
    Create an empty temporary Google Sheet with a timestamp in its name.

    The Sheet is created in the temporary Google Drive folder, so it inherits
    the sharing settings of the folder.

    E.g., a new Sheet named `tmp_file_2026-09-19_14-03-22`.

    :param folder_id: ID of the Google Drive folder where to create the Sheet
        - Default: the temporary Google Drive folder, as in
          `_get_tmp_gdrive_folder_id()`
    :param credentials: Google credentials object.
    :return: URL of the new Google Sheet.
    """
    if credentials is None:
        credentials = get_credentials(create_files=True)
    if not folder_id:
        folder_id = _get_tmp_gdrive_folder_id(credentials)
    file_id = create_or_overwrite_with_timestamp(
        "tmp_file",
        folder_id,
        file_type="sheets",
        credentials=credentials,
    )
    url = f"https://docs.google.com/spreadsheets/d/{file_id}/edit"
    _LOG.debug("Created temporary Google Sheet: '%s'", url)
    return url


def create_tmp_gdoc(credentials: "goaucr.Credentials") -> str:
    """
    Create an empty temporary Google Doc with a timestamp in its name.

    The Doc is created in the temporary Google Drive folder, as in
    `_get_tmp_gdrive_folder_id()`, so it inherits the sharing settings of the
    folder.

    :param credentials: Google credentials object.
    :return: URL of the new Google Doc.
    """
    file_id = create_or_overwrite_with_timestamp(
        "tmp_file",
        _get_tmp_gdrive_folder_id(credentials),
        file_type="docs",
        credentials=credentials,
    )
    url = f"https://docs.google.com/document/d/{file_id}/edit"
    return url


def delete_gdrive_file(
    file_id: str,
    *,
    credentials: Optional["goaucr.Credentials"] = None,
) -> None:
    """
    Permanently delete a file or a folder from Google Drive.

    The file is not moved to the trash. Deleting a folder also deletes all the
    files it contains that are owned by the user.

    :param file_id: ID of the file or folder to delete
    :param credentials: Google credentials object.
    """
    _LOG.debug(hprint.to_str("file_id"))
    if credentials is None:
        credentials = get_credentials()
    gdrive_service = _get_gdrive_service(credentials)
    gdrive_service.files().delete(
        fileId=file_id, supportsAllDrives=True
    ).execute()
    _LOG.debug("Deleted Google Drive file '%s'", file_id)


# #############################################################################
# Google folder API
# #############################################################################


def create_google_drive_folder(
    folder_name: str,
    parent_folder_id: str,
    *,
    credentials: Optional["goaucr.Credentials"] = None,
) -> str:
    """
    Create a new Google Drive folder inside the given folder.

    :param folder_name: the name of the new Google Drive folder.
    :param parent_folder_id: the ID of the parent folder.
    :param credentials: Google credentials object.
    :return: the ID of the created Google Drive folder.
    """
    if credentials is None:
        credentials = get_credentials()
    # Build the Google Drive service using the provided credentials.
    # TODO(gp): -> get_gdrive_service
    service = godisc.build(  # type: ignore[possibly-unbound]
        "drive", "v3", credentials=credentials, cache_discovery=False
    )
    # Define the metadata for the new folder.
    file_metadata = {
        "name": folder_name,
        "mimeType": "application/vnd.google-apps.folder",
        "parents": [parent_folder_id],
    }
    # Create the folder in Google Drive.
    folder = service.files().create(body=file_metadata, fields="id").execute()
    # Log and return the folder ID.
    _LOG.debug("Created a new Google Drive folder '%s'", folder_name)
    _LOG.debug("The new folder id is '%s'", folder.get("id"))
    return folder.get("id")


def create_tmp_gdrive_folder(
    name_prefix: str,
    *,
    credentials: Optional["goaucr.Credentials"] = None,
) -> str:
    """
    Create an empty temporary Google Drive folder with a timestamp in its name.

    The folder is created in the temporary Google Drive folder, as in
    `_get_tmp_gdrive_folder_id()`, so it inherits the sharing settings of that
    folder. Use `delete_gdrive_file()` to delete it
    with all its content.

    E.g., a new folder named `tmp_test_2026-09-19_14-03-22`.

    :param name_prefix: prefix of the name of the new folder
    :param credentials: Google credentials object.
    :return: ID of the new Google Drive folder
    """
    _LOG.debug(hprint.to_str("name_prefix"))
    if credentials is None:
        credentials = get_credentials(create_files=True)
    # Add a timestamp to the name, as done for the temporary Google Sheets.
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    folder_name = f"{name_prefix}_{timestamp}"
    tmp_folder_id = _get_tmp_gdrive_folder_id(credentials)
    folder_id = create_google_drive_folder(
        folder_name, tmp_folder_id, credentials=credentials
    )
    _LOG.debug(
        "Created temporary Google Drive folder '%s' with id '%s'",
        folder_name,
        folder_id,
    )
    return folder_id


def _get_folders_in_gdrive(*, credentials: "goaucr.Credentials") -> list:
    """
    Get a list of folders in Google Drive.

    :param credentials: Google credentials object.
    :return: A list of folders (each containing an ID and name).
    """
    # Build the Google Drive service using the provided credentials.
    # TODO(gp): -> get_gdrive_service
    service = godisc.build(  # type: ignore[possibly-unbound]
        "drive", "v3", credentials=credentials, cache_discovery=False
    )
    # Make the API request to list folders.
    response = (
        service.files()
        .list(
            q="mimeType='application/vnd.google-apps.folder' and trashed=false",
            spaces="drive",
            fields="nextPageToken, files(id, name)",
        )
        .execute()
    )
    # Return the list of folders (id and name).
    return response.get("files", [])


def get_folder_id_by_name(
    credentials: "goaucr.Credentials",
    name: str,
) -> dict:
    """
    Get the folder id by the folder name.

    :param credentials: Google credentials object.
    :param name: The name of the folder.
    :return: Dictionary with folder id and name.
    """
    folders = _get_folders_in_gdrive(credentials=credentials)
    folder_list = []
    # Find all folders matching the name.
    for folder in folders:
        if folder.get("name") == name:
            folder_list.append(folder)
    if len(folder_list) == 1:
        _LOG.debug("Found folder: %s", folder_list[0])
    elif len(folder_list) > 1:
        for folder in folder_list:
            _LOG.debug(
                "Found folder: '%s', '%s'",
                folder.get("name"),
                folder.get("id"),
            )
        _LOG.debug(
            "Return the first found folder. '%s' '%s' ",
            folder_list[0].get("name"),
            folder_list[0].get("id"),
        )
        _LOG.debug(
            "if you want to use another '%s' folder, "
            "please change the folder id manually.",
            name,
        )
    else:
        raise ValueError(f"Can't find the folder '{name}'.")
    return folder_list[0]


def _get_folder_path_list(
    service: "godisc.Resource",
    file_id: str,
) -> List[str]:
    """
    Get the full folder path as a list of folder names.

    :param service: Google Drive service instance.
    :param file_id: The ID of the file.
    :return: List of folder names from root to immediate parent folder.
        Returns empty list if file is at root level.
    """
    # Get file metadata with parents.
    file_metadata = (
        service.files()
        .get(
            fileId=file_id,
            fields="parents",
            supportsAllDrives=True,
        )
        .execute()
    )
    parents = file_metadata.get("parents", [])
    # If no parents, file is at root level.
    if not parents:
        _LOG.debug("File is at root level")
        return []
    # Build the path by traversing up the folder hierarchy.
    path_list = []
    current_id = parents[0]  # Files typically have one parent in Google Drive.
    while current_id:
        folder_metadata = (
            service.files()
            .get(
                fileId=current_id,
                fields="name,parents",
                supportsAllDrives=True,
            )
            .execute()
        )
        folder_name = folder_metadata.get("name")
        path_list.insert(0, folder_name)
        parents = folder_metadata.get("parents", [])
        current_id = parents[0] if parents else None
    _LOG.debug("Folder path: %s", path_list)
    return path_list


def get_google_path_from_url(
    url: str,
    *,
    credentials: Optional["goaucr.Credentials"] = None,
) -> List[str]:
    """
    Get the full folder path from a Google Docs/Sheets/Drive URL.

    E.g., https://docs.google.com/spreadsheets/d/1GnnmtGTrHDwMP77VylEK0bSF_RLUV5BWf1iGmxuBQpI
    -> ['My Drive', 'Folder1', 'Folder2']

    :param url: URL of the Google Docs/Sheets/Drive file.
    :param credentials: Google credentials object.
    :return: List of folder names from root to immediate parent folder.
        Returns empty list if file is at root level.
    """
    if credentials is None:
        credentials = get_credentials()
    # Extract file ID from URL.
    file_id = _extract_file_id_from_url(url)
    # Get Google Drive service.
    service = _get_gdrive_service(credentials)
    # Get folder path as list.
    path_list = _get_folder_path_list(service, file_id)
    _LOG.debug("Retrieved folder path for URL '%s': %s", url, path_list)
    return path_list


def print_info_about_google_url(
    url: str,
    *,
    tab_name: Optional[str] = None,
    credentials: Optional["goaucr.Credentials"] = None,
) -> None:
    """
    Print information about a Google Sheet URL.

    :param url: URL of the Google Sheets file.
    :param tab_name: Optional tab name to display full URL for.
    :param credentials: Google credentials object.
    """
    if credentials is None:
        credentials = get_credentials()
    print("url: '%s'" % url)
    print("file name: '%s'" % get_gsheet_name(url, credentials=credentials))
    print("tab names: '%s'" % get_tabs_from_gsheet(url, credentials=credentials))
    if tab_name is not None:
        print(
            "full url: '%s'"
            % get_gsheet_tab_url(url, tab_name, credentials=credentials)
        )
    print(
        "folder path: '%s'"
        % "/".join(get_google_path_from_url(url, credentials=credentials))
    )


# TODO(gp): Add clean up
# TODO(gp): Make url mandatory and when url = "tmp" use the hardcored value.
# TODO(gp): -> save_df_to_gsheet
def save_df_to_tmp_gsheet(
    df: pd.DataFrame,
    *,
    url: str = "",
    tab_name: str = "",
    remove_empty_columns: bool = False,
    remove_stable_columns: bool = False,
    verbose: bool = True,
    credentials: Optional["goaucr.Credentials"] = None,
) -> None:
    """
    Save a DataFrame to a Google Sheet.

    :param df: The DataFrame to save.
    :param url: URL of the Google Sheet (empty means default temp
        sheet).
    :param tab_name: The name of the tab to save the DataFrame to.
    :param remove_empty_columns: Whether to remove empty columns.
    :param remove_stable_columns: Whether to remove stable columns.
    :param verbose: Whether to print verbose output.
    :param credentials: Google credentials object.
    """
    if credentials is None:
        credentials = get_credentials()
    if remove_stable_columns:
        df = hpandas.remove_stable_columns(df, verbose=verbose)
    if remove_empty_columns:
        df = hpandas.remove_empty_columns(df, verbose=verbose)
    if url == "":
        url = "https://docs.google.com/spreadsheets/d/1NLY7dTmkXmllYfewDH53z-uSRpC9-zBTTmAOB_O30DI/edit?gid=0#gid=0"
    if tab_name == "":
        # Find the first tab name that is not empty.
        tab_names = get_tabs_from_gsheet(url, credentials=credentials)
        for i in range(100):
            tab_name = "Sheet" + str(i)
            if tab_name not in tab_names:
                break
        hdbg.dassert_ne(tab_name, "No empty tab name found")
    to_gsheet(
        df,
        url,
        tab_name=tab_name,
        freeze_rows=True,
        bold_header=True,
        cell_style="clip",
        credentials=credentials,
    )


def _get_gsheet_to_df(url: str, tab_name: Optional[str]) -> pd.DataFrame:
    credentials = get_credentials()
    file_name = get_gsheet_name(url, credentials=credentials)
    _LOG.info(
        "Reading data:\n  url='%s'\n  file_name='%s'\n  tab_name='%s'"
        % (url, file_name, tab_name)
    )
    df = from_gsheet(url, tab_name=tab_name, credentials=credentials)
    return df


get_cached_gsheet_to_df = hcacsimp.simple_cache(
    cache_type="pickle", write_through=True
)(_get_gsheet_to_df)


# TODO(gp): This is redundant with disable cache.
# TODO(gp): Create a function to normalize the column names.
def get_gsheet_to_df(
    url: str,
    tab_name: Optional[str],
    *,
    remove_spaces_in_cols: bool = True,
    force_no_cache: bool = False,
) -> pd.DataFrame:
    """
    Get a Google Sheet as a DataFrame with optional caching.

    :param url: The URL of the Google Sheet.
    :param tab_name: The name of the tab to read
        - `None` means the first sheet
    :param remove_spaces_in_cols: Whether to remove spaces in the column names.
    :param force_no_cache: Whether to bypass the cache and fetch fresh data.
    :return: DataFrame containing the sheet data.
    """
    if force_no_cache:
        df = get_gsheet_to_df(url, tab_name)
    else:
        df = get_cached_gsheet_to_df(url, tab_name)
    if remove_spaces_in_cols:
        df.columns = df.columns.str.replace(" ", "")
    return df


def read_all_gsheets(
    url: str, *, tab_names: Union[str, List[str]], concat: bool = False
) -> Union[pd.DataFrame, List[pd.DataFrame]]:
    """
    Read all the sheets from a Google Sheet.

    :param url: The URL of the Google Sheet.
    :param tab_names: The names of the sheets to read.
    :param concat: Whether to concatenate the DataFrames.
    :return: A list of DataFrames, one for each sheet.
    """
    dfs = []
    # TODO(gp): -> _all_
    if tab_names == "all":
        tab_names = get_tabs_from_gsheet(url)
    for tab_name in tab_names:
        df = get_cached_gsheet_to_df(url, tab_name)
        dfs.append(df)
    if len(dfs) > 1 and concat:
        # Assert if the columns are the same.
        for df in dfs[1:]:
            hdbg.dassert_eq(df.columns, dfs[0].columns)
        # Concatenate the DataFrames.
        df = pd.concat(dfs)
        df.reset_index(drop=True, inplace=True)
        return df
    return dfs
