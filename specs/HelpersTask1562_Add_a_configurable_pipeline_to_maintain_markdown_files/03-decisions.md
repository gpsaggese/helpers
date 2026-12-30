# Markdown Pipeline Decisions

- Follows `.claude/skills/sw_project.rules.md`

## Config

### `D1` (One TOML file per repo)

- **Decision**: the options are in `md_pipeline.toml`, in the root of the repo
- **Why**: `ruff` uses TOML, and Python 3.11 reads it with `tomllib`, with no new
  dependency
- **Alternatives**:
  - `pyproject.toml`: in `umd_classes` it is a symlink to the one in `helpers`, so
    the two repos could not have different options
  - [`config_root/`](/config_root/): its configs are built in Python, while this one
    is edited by hand
- **Status**: proposed

### `D2` (Priority of the options)

- **Decision**: from low to high: defaults in the code, config file, `[[overrides]]`,
  command line
- **Why**: each script works with no config, and one run can change any option with
  `--set "KEY = VALUE"`, like `ruff --config "KEY = VALUE"`
- **Alternatives**: the closest config file wins, as in `ruff`: harder to tell which
  file is used
- **Status**: proposed

### `D3` (An unknown option is an error)

- **Decision**: a wrong name or value stops the script, with the valid values
- **Why**: a typo is not ignored; `ruff` does the same
- **Alternatives**: a warning, which is easy to miss
- **Status**: proposed

### `D4` (An excluded file is always skipped)

- **Decision**: also when the file is passed by hand
- **Why**: `pre-commit` passes the files by hand
- **Alternatives**: `ruff` checks it, unless there is `--force-exclude`
- **Status**: proposed

## Links

### `D5` (Follow the rule for links)

- **Decision**: the form of a link is the one in
  [`markdown.rules.md`](/.claude/skills/markdown.rules.md#links-to-files-and-dirs)
  - E.g., path from the root of the repo, no link in a header, no link in a file for
    agents
- **Why**: the rule and the script give the same result
- **Alternatives**: the first specs in #1136, which used a GitHub URL for the files
  in a submodule, see
  [Open Questions](/specs/HelpersTask1562_Add_a_configurable_pipeline_to_maintain_markdown_files/04-plan.md#open-questions)
- **Status**: proposed

### `D6` (Report instead of guessing)

- **Decision**: these are reported and not changed:
  - A path that does not exist
  - A file name with no dir, unless the file is next to the markdown
  - A path that exists both from the root and next to the markdown
- **Why**: in the trial, `README.md` in a blog post was linked to the `README.md` of
  the repo
- **Alternatives**: pick the first match
- **Status**: proposed

### `D7` (Link all the mentions)

- **Decision**: link every mention of a file, not only the first one in a section
- **Why**: linking only the first one removes just 6% of the links
- **Alternatives**: `mentions = "first_per_section"`
- **Status**: proposed

### `D8` (Separate the code from running it)

- **Decision**: the PRs with the code do not change other files; each dir is fixed in
  its own PR
- **Why**: each PR is easy to review
- **Alternatives**: fix all the files at once: 1,501 links in 150 files of `helpers`
- **Status**: accepted, by GP in #1136
