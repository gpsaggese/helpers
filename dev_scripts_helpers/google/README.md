# Google Tools

CLI tools for Google Drive, Sheets, and Docs: bidirectional CSV/Sheets
transfer, Drive backup via `rclone`, Doc export via `gws`, directory mapping,
and Drive-URL-to-local-path conversion.

## Structure of the Dir

- `test/`
  - Unit tests for the Google Sheets tools; the tests that use a Google account
    run only with `RUN_GSHEET_TESTS=1`

## Description of Files

| File                          | Description                                                                    | Cluster           |
| ------------------------------ | ------------------------------------------------------------------------------- | ------------------ |
| `create_google_drive_map.md`   | Documentation and usage guide for `create_google_drive_map.py`                  | Directory Mapping  |
| `create_google_drive_map.py`   | Generate per-subdirectory tree output and LLM summaries, combine into a map     | Directory Mapping  |
| `from_gdoc.py`                 | Download a Google Doc, or its tabs, as Markdown or other formats                | Google Docs        |
| `from_gsheet.py`               | Download a Google Sheets tab and save it as a CSV file                          | Google Sheets      |
| `gdrive_backup.py`             | List, back up, export, or import a Google Drive directory via `rclone`          | Backup & Sync      |
| `sync_gdoc.py`                 | Compare Markdown files with the tabs of a Google Doc and update the tabs        | Google Docs        |
| `sync_gsheet.py`               | Compare CSV files with the tabs of a Google Sheet and update the tabs           | Google Sheets      |
| `to_gdoc.py`                   | Upload Markdown files to the tabs of a Google Doc                               | Google Docs        |
| `to_gsheet.py`                 | Upload a CSV, TSV, or the tables of a markdown file to tabs of a Google Sheet   | Google Sheets      |
| `to_local_dir.py`              | Convert a Google Drive URL to its local CloudStorage filesystem path            | Path Conversion    |

# Log In to Google

- The tools that use the Google API log in with `--google_auth`
  - `service_account`: key of a service account in
    `~/.config/gspread_pandas/google_secret.json`
  - `oauth`: your Google account, in the browser the first time, using the
    OAuth client ID in `~/.config/gspread_pandas/google_oauth_client.json`
  - `auto` (default): `service_account` if its key exists, otherwise `oauth` if
    its client ID file exists
- See `docs/tools/notebooks/all.gsheet_into_pandas.how_to_guide.md` to create
  the files

# Description of Executables

## `to_gsheet.py`

### What It Does

- Uploads CSV file data to specified Google Sheets document tab
- Keeps markers like `N/A`, `NA`, and `null` as text; only empty cells stay empty
- Reads TSV or the tables of a markdown file with `--input_format tsv` or
  `--input_format markdown` (default: `csv`)
  - Extracts all the tables of a markdown document and ignores the rest of the
    text and the tables inside fenced code blocks; `\|` is a `|` inside a cell
  - A markdown file with many tables gives one tab for each table, in the same
    Google Sheet, named after the closest heading before the table (or
    `table_<N>`); a repeated name gets the suffix ` (<K>)`
    - `--tabname` and `--use_gid` cannot be used; existing tabs and the new
      temporary Google Sheet follow the rules of `--tabname _ALL_`
  - A markdown file with one table gives one tab, chosen as for CSV
  - The separator row (`|---|---|`) is optional only for an input with just one
    table: without it, the first row is the header
- Reads the data from the system clipboard with `--from_clipboard`, instead of
  `--input_file`, e.g., the cells copied from a Google Sheet (`tsv`) or a table
  copied from a markdown file (`markdown`)
  - `--tabname _ALL_` needs CSV files: it cannot be used with `--from_clipboard`
    or another `--input_format`
- Freezes and bolds the header row and formats row height for readability
  - `--no_freeze_header` and `--no_bold_header` skip them; they do not remove a
    freeze or a bold already in the tab
- Uploads many CSV files with `--tabname _ALL_`, one tab per file, to do a
  roundtrip of `from_gsheet.py --tabname _ALL_`
  - Finds `<input_file without .csv>.<ID>.<tab_name>.csv`, sorted by `<ID>`, and
    restores the exact tab names
  - Without `--url`, the new temporary Google Sheet has the tabs of the files, in
    order. With `--url`, tabs not in the files do not change and new tabs go at
    the end
  - Sends many requests: the Google Sheets API limits the read requests per
    minute, so a Google Sheet with many tabs may fail with a `429` error. Run it
    again with `--overwrite`
- Sets the style of the cells with `--cell_style`: `clip` (default), `wrap`, or
  `overflow`
  - `wrap` also fits the row height to the text
- Protects against accidental overwrites with `--overwrite` flag requirement
- Reports target sheet metadata (name, tabs, folder path)

### Examples

- Upload CSV to a new temporary Google Sheet (`tmp_file_<timestamp>`, no URL
  needed) and open it in the browser:
  ```bash
  > to_gsheet.py --input_file data.csv --open
  ```

- Upload a markdown table copied to the clipboard to a new temporary Google
  Sheet:
  ```bash
  > to_gsheet.py --from_clipboard --input_format markdown --open
  ```

- Upload all the tables of a markdown file to a new temporary Google Sheet, one
  tab for each table:
  ```bash
  > to_gsheet.py --input_file notes.md --input_format markdown --open
  ```

- Upload a TSV file to a new temporary Google Sheet:
  ```bash
  > to_gsheet.py --input_file data.tsv --input_format tsv --open
  ```

- Upload CSV to new tab:
  ```bash
  > to_gsheet.py \
      --input_file data.csv \
      --url "https://docs.google.com/spreadsheets/d/..." \
      --tabname "my_data"
  ```

- Overwrite existing tab with new data:
  ```bash
  > to_gsheet.py \
      --input_file data.csv \
      --url "https://docs.google.com/spreadsheets/d/..." \
      --tabname "my_data" \
      --overwrite
  ```

- Upload and open the tab in the browser:
  ```bash
  > to_gsheet.py \
      --input_file data.csv \
      --url "https://docs.google.com/spreadsheets/d/..." \
      --tabname "my_data" \
      --open
  ```

- Roundtrip of all the tabs: download them, then upload them to a new temporary
  Google Sheet and open it:
  ```bash
  > from_gsheet.py \
      --url "https://docs.google.com/spreadsheets/d/..." \
      --tabname _ALL_ \
      --output_file data.csv
  > to_gsheet.py \
      --input_file data.csv \
      --tabname _ALL_ \
      --open
  ```

- Wrap the long text in the cells, instead of clipping it:
  ```bash
  > to_gsheet.py \
      --input_file data.csv \
      --url "https://docs.google.com/spreadsheets/d/..." \
      --tabname "my_data" \
      --cell_style wrap
  ```

- Do not freeze nor bold the header row:
  ```bash
  > to_gsheet.py \
      --input_file data.csv \
      --url "https://docs.google.com/spreadsheets/d/..." \
      --tabname "my_data" \
      --no_freeze_header \
      --no_bold_header
  ```

- Run with verbose logging:
  ```bash
  > to_gsheet.py \
      --input_file data.csv \
      --url "https://docs.google.com/spreadsheets/d/..." \
      -v DEBUG
  ```

## `from_gsheet.py`

### What It Does

- Downloads data from Google Sheets document and saves as CSV
- Protects against accidental overwrites with `--overwrite` flag requirement
- Reports source sheet metadata (name, tabs, folder path)
- Supports specific tab selection or default first sheet
- Downloads all the tabs with `--tabname _ALL_`, one CSV file per tab
  - The files are named `<output_file without .csv>.<ID>.<tab_name>.csv`, where
    `<ID>` is the position of the tab, starting from 0
  - The tab name is kept, e.g., `data.1.My Data.csv`; only the characters that
    are not safe in a file name are encoded as `%XX`, e.g., `a/b` is `a%2Fb`
  - Empty tabs give empty files, so files and tabs are in 1-1 relationship

### Examples

- Download first tab to CSV:
  ```bash
  > from_gsheet.py \
      --url "https://docs.google.com/spreadsheets/d/..." \
      --output_file data.csv
  ```

- Download specific tab:
  ```bash
  > from_gsheet.py \
      --url "https://docs.google.com/spreadsheets/d/..." \
      --tabname "my_data" \
      --output_file data.csv
  ```

- Download all the tabs, one CSV file per tab (e.g., `data.0.Sheet1.csv`,
  `data.1.My Data.csv`):
  ```bash
  > from_gsheet.py \
      --url "https://docs.google.com/spreadsheets/d/..." \
      --tabname _ALL_ \
      --output_file data.csv
  ```

- Overwrite existing file:
  ```bash
  > from_gsheet.py \
      --url "https://docs.google.com/spreadsheets/d/..." \
      --tabname "my_data" \
      --output_file data.csv \
      --overwrite
  ```

- Run with verbose output:
  ```bash
  > from_gsheet.py \
      --url "https://docs.google.com/spreadsheets/d/..." \
      --output_file data.csv \
      -v DEBUG
  ```

## `gdrive_backup.py`

### What It Does

- Lists, backs up, exports, or imports a Google Drive directory via `rclone`
- `backup` clones data locally, then compresses it into a timestamped `.tgz`
- `export`/`import` move data between the local filesystem and Drive without
  archiving
- Requires `rclone` to be configured with a remote pointing at the Drive
  account (see script header comments)

### Examples

- List the content of a Google Drive directory:
  ```bash
  > gdrive_backup.py \
      --action ls \
      --src_dir gp_drive:alphamatic \
      -v DEBUG
  ```

- Back up a Google Drive directory to a local, compressed archive:
  ```bash
  > gdrive_backup.py \
      --action backup \
      --src_dir gp_drive:alphamatic \
      --dst_dir gdrive_backup
  ```

- Export a subdirectory to plain local files:
  ```bash
  > gdrive_backup.py \
      --action export \
      --src_dir gp_drive:alphamatic/LLC \
      --dst_dir tmp.LLC
  ```

- Import previously exported data back into a Google Drive directory:
  ```bash
  > gdrive_backup.py \
      --action import \
      --src_dir tmp.alphamatic \
      --dst_dir alphamatic_drive:alphamatic
  ```

## `from_gdoc.py`

### What It Does

- Downloads a Google Doc, format inferred from the output extension (`pdf`,
  `docx`, `odt`, `rtf`, `txt`, `html`, `md`, `epub`, `zip`)
- Selects what to download:
  - `--tabname _WHOLE_` (default): the whole document in one file
  - `--tabname <name>`: one tab
  - `--tabname _ALL_`: one file per tab, `<prefix>.<ID>.<tab_name>.<ext>`
  - `--use_tab_id`: the tab in the URL
- Selects how to access Google Drive with `--backend`:
  - `service_account` (default): key in
    `~/.config/gspread_pandas/google_secret.json`. `uv` installs the Python
    packages on the fly. The Google Docs API must be enabled to find the tabs
  - `gws`: `gws` CLI. It downloads only the whole document
  - `claude`: Google Drive connector of claude.ai through `claude -p`. It
    downloads only the whole document and uses LLM tokens
- A single tab is exported with the export URL of the Google Docs web
  application, which is not documented
- With `--tabname _ALL_`, `--download_mode` limits the rate of the requests
  - `all_at_once` (default): exports the whole doc once and splits it at the
    headings of the tabs. It downloads alone only the tabs with links to other
    tabs, images or footnotes, or all of them if the doc can't be split
  - `one_tab`: downloads each tab alone
- Derives the file name from the document title with `--to_dir` and
  `--extension`
- Saves the images of a Markdown export in `<name>.figs` with `--extract_images`
- Does not replace existing files without `--overwrite`

### Examples

- Download the whole document:
  ```bash
  > from_gdoc.py \
      --url "https://docs.google.com/document/d/ABC123/edit" \
      --output_file document.md
  ```

- Download only the tab in the URL:
  ```bash
  > from_gdoc.py \
      --url "https://docs.google.com/document/d/ABC123/edit?tab=t.abc123" \
      --use_tab_id \
      --output_file document.md
  ```

- Download all the tabs:
  ```bash
  > from_gdoc.py \
      --url "https://docs.google.com/document/d/ABC123/edit" \
      --tabname _ALL_ \
      --output_file document.md
  ```

- Download with `gws`:
  ```bash
  > from_gdoc.py \
      --url "https://docs.google.com/document/d/ABC123/edit" \
      --output_file document.md \
      --backend gws
  ```

## `to_gdoc.py`

### What It Does

- Writes a Markdown file to a tab of a Google Doc, using a service account
- Converts headings, bold, italic, strikethrough, links, code, lists, block
  quotes and tables. The other elements are written as plain text
- Uploads `<prefix>.<ID>.<tab_name>.md` to one tab each with `--tabname _ALL_`
- Creates a temporary Google Doc if `--url` is not specified
- Does not replace existing tabs without `--overwrite`
  - Replacing a tab removes its images and comment anchors
- Requires the Google Docs API to be enabled

### Examples

- Upload a file to a new temporary Google Doc:
  ```bash
  > to_gdoc.py \
      --input_file document.md \
      --open
  ```

- Replace a tab:
  ```bash
  > to_gdoc.py \
      --input_file document.md \
      --url "https://docs.google.com/document/d/ABC123/edit" \
      --tabname "My Tab" \
      --overwrite
  ```

- Upload all the tabs:
  ```bash
  > to_gdoc.py \
      --input_file document.md \
      --url "https://docs.google.com/document/d/ABC123/edit" \
      --tabname _ALL_
  ```

## `sync_gdoc.py`

### What It Does

- Works as `sync_gsheet.py`, with one Markdown file for each tab
- Runs three phases, selected with `--action` (can be repeated; default: all)
  - `download`: downloads all the tabs
  - `compare`: decides the content of the local files
  - `upload`: uploads the local files to the tabs
- `compare` and `upload` without `download` use the tabs of the last download
- Downloads all the tabs with `from_gdoc.py` to `tmp.sync_gdoc.<name>/`, in the
  dir of the local files
  - Passes `--download_mode` to `from_gdoc.py`
- With `--tabname <name>` or `--use_tab_id`, syncs one tab with the Markdown file
  `--input_file`
- With `--tabname _ALL_`, `--input_file` is the prefix of the files
  `<input_file without .md>.<ID>.<tab_name>.md`, matched to the tabs by name
- Prints the status of each tab and the last modification times (Google stores
  only the time of the whole document)
- For each tab that is different, decides the content of the local file:
  - `--accept ours` keeps the local file
  - `--accept theirs` overwrites the local file with the tab and never writes the
    Google Doc
  - Without `--accept`, runs `vimdiff` with the downloaded tab read-only
- After confirmation, replaces the tab with the local file using `to_gdoc.py`
  - Only if the local file is different from the tab, since this removes the
    images and the comment anchors of the tab
  - Never uploads an empty or missing local file
  - Deletes a tab only with `--delete_other_tabs`
- `--no_confirm` uploads without asking. With `compare` it requires `--accept`
- `--dry_run` only reports the differences
- Does not write if the Google Doc changed after the download
- Requires the Google Docs API to be enabled

### Examples

- Sync a file with a tab:
  ```bash
  > sync_gdoc.py \
      --input_file document.md \
      --url "https://docs.google.com/document/d/ABC123/edit" \
      --tabname "My Tab"
  ```

- Sync all the tabs:
  ```bash
  > sync_gdoc.py \
      --input_file document.md \
      --url "https://docs.google.com/document/d/ABC123/edit" \
      --tabname _ALL_
  ```

- Only report the differences with the tab in the URL:
  ```bash
  > sync_gdoc.py \
      --input_file document.md \
      --url "https://docs.google.com/document/d/ABC123/edit?tab=t.abc123" \
      --use_tab_id \
      --dry_run
  ```

- Merge the changes without uploading them:
  ```bash
  > sync_gdoc.py \
      --input_file document.md \
      --url "https://docs.google.com/document/d/ABC123/edit" \
      --tabname _ALL_ \
      --action download \
      --action compare
  ```

## `sync_gsheet.py`

### What It Does

- Runs three phases, selected with `--action` (can be repeated; default: all)
  - `download`: downloads all the tabs
  - `compare`: decides the content of the local files
  - `upload`: uploads the local files to the tabs
- `compare` and `upload` without `download` use the tabs of the last download
- Downloads all the tabs with `from_gsheet.py` to `tmp.sync_gsheet.<name>/`, in
  the dir of the local files
- With `--tabname <name>` or `--use_gid`, syncs one tab with the CSV file
  `--input_file`
- With `--tabname _ALL_`, `--input_file` is the prefix of the files
  `<input_file without .csv>.<ID>.<tab_name>.csv`, matched to the tabs by name
- Prints the status of each tab and the last modification times
- For each tab that is different, decides the content of the local file:
  - `--accept ours` keeps the local file
  - `--accept theirs` overwrites the local file with the tab and never writes the
    Google Sheet
  - Without `--accept`, runs `vimdiff` with the downloaded tab read-only
- After confirmation, replaces the tab with the local file using `to_gsheet.py`
  - Only if the local file is different from the tab, since this removes the
    formulas of the tab
  - Never uploads an empty or missing local file
  - Deletes a tab only with `--delete_other_tabs`
- `--no_confirm` uploads without asking. With `compare` it requires `--accept`
- `--dry_run` only reports the differences
- Does not write if the Google Sheet changed after the download

### Examples

- Sync a file with a tab:
  ```bash
  > sync_gsheet.py \
      --input_file data.csv \
      --url "https://docs.google.com/spreadsheets/d/ABC123/edit" \
      --tabname "My Tab"
  ```

- Sync all the tabs:
  ```bash
  > sync_gsheet.py \
      --input_file data.csv \
      --url "https://docs.google.com/spreadsheets/d/ABC123/edit" \
      --tabname _ALL_
  ```

- Only report the differences:
  ```bash
  > sync_gsheet.py \
      --input_file data.csv \
      --url "https://docs.google.com/spreadsheets/d/ABC123/edit" \
      --tabname _ALL_ \
      --dry_run
  ```

- Merge the changes without uploading them:
  ```bash
  > sync_gsheet.py \
      --input_file data.csv \
      --url "https://docs.google.com/spreadsheets/d/ABC123/edit" \
      --tabname _ALL_ \
      --action download \
      --action compare
  ```

## Rename and Delete Tabs

- The options of `to_gdoc.py`, `to_gsheet.py`, `sync_gdoc.py` and
  `sync_gsheet.py`, which need `--url`
- `--rename_tabs_file <file>`: rename tabs, keeping their links
  - The file has a line `"old tab","new tab name"` for each tab
  - The tabs are renamed before anything is written
  - A rename already applied is skipped, so the command can be run again
- `--delete_other_tabs`: delete the tabs that are not written and order the other
  ones as the local files
  - The tabs with the same name of a file are overwritten and keep their links
  - The links to the deleted tabs stop working, and so do the formulas of a
    Google Sheet using them
  - The deleted content is only in the version history of the document
- With `to_gdoc.py` and `to_gsheet.py`
  - Without an input, only rename the tabs
  - `--delete_other_tabs` needs many tabs to write, e.g., `--tabname _ALL_`, and
    does not ask for confirmation
- With `sync_gdoc.py` and `sync_gsheet.py`
  - Both options need `--tabname _ALL_`
  - The local files with the old names are renamed too
  - With `--action`, `--rename_tabs_file` needs the `download` phase if
    `compare` or `upload` run
  - `--delete_other_tabs` asks before deleting each tab, unless `--no_confirm`
- Google Docs limitation: the API can't rename or move the tabs of a Doc whose
  first default tab `t.0` was deleted (HTTP 500)
  - The scripts fail before renaming and skip the reordering
  - Rename and move these tabs in the web UI
  - Deleting that tab with `--delete_other_tabs` causes this for the Doc

### Examples

- Only rename tabs:
  ```bash
  > to_gdoc.py \
      --url "https://docs.google.com/document/d/ABC123/edit" \
      --rename_tabs_file renames.csv
  ```

- Make the tabs of a Doc match the local files, renaming some of them:
  ```bash
  > sync_gdoc.py \
      --input_file document.md \
      --url "https://docs.google.com/document/d/ABC123/edit" \
      --tabname _ALL_ \
      --rename_tabs_file renames.csv \
      --delete_other_tabs
  ```

## `create_google_drive_map.py`

### What It Does

- Runs `tree` on each subdirectory of `--input_dir` and summarizes it with an LLM
  (`gpt-4o-mini`)
- Combines all per-directory summaries into a single `google_drive_map.md`
- Optionally builds a `directory_table.md` with owner/department/content
  metadata
- Actions (`tree`, `llm`, `combine`, `table`) can be selected, skipped, or
  restricted to a subset

### Examples

- Process a directory using the default actions (tree and llm):
  ```bash
  > create_google_drive_map.py --input_dir /path/to/process
  ```

- Run all available actions (tree, llm, combine, table):
  ```bash
  > create_google_drive_map.py \
      --input_dir /path/to/process \
      --all_actions
  ```

- Process only the first 3 directories, saving to a custom output directory:
  ```bash
  > create_google_drive_map.py \
      --input_dir /path/to/process \
      --limit 1:3 \
      --out_dir analysis
  ```

- Combine existing per-directory LLM outputs into one markdown file:
  ```bash
  > create_google_drive_map.py \
      --input_dir /path/to/process \
      --clear_actions --action combine \
      --out_dir existing_results
  ```

- Start fresh by deleting the existing output directory first:
  ```bash
  > create_google_drive_map.py --input_dir /path/to/process --from_scratch
  ```

## `to_local_dir.py`

### What It Does

- Converts a Google Drive URL (Doc, Sheet, file, or folder) to its local
  CloudStorage path under one of two configured accounts (`gmail`, `umd`)
- Auto-detects the account by searching each account's local folder tree when
  `--account` is not given, and falls back to `gmail`
- Also accepts a bare `--file_name` to search for instead of a URL

### Examples

- Automatic account detection for a document:
  ```bash
  > to_local_dir.py \
      --url "https://docs.google.com/document/d/1DK-ZWp4EhY-EpdfH66SOsdZcWkM1VE9o/edit"
  ```

- Automatic account detection for a folder:
  ```bash
  > to_local_dir.py \
      --url "https://drive.google.com/drive/u/0/folders/15eHDd9GUCJp8Y5YSpxJXZGqP0xiGvjfP"
  ```

- Specify the account explicitly:
  ```bash
  > to_local_dir.py \
      --url "https://docs.google.com/document/d/1DK-ZWp4EhY-EpdfH66SOsdZcWkM1VE9o/edit" \
      --account umd
  ```

- Look up a local path by file name instead of URL:
  ```bash
  > to_local_dir.py --file_name "My Document" --account gmail
  ```
