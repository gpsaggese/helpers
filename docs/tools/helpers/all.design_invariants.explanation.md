# Helpers Design Invariants

- This doc lists the rules that every change to `helpers` must keep
- An "including repo" is a repo that includes `helpers`, e.g., as a Git submodule in
  `helpers_root/`
- Use the rules to design and review changes
  - A change that must break a rule needs a written decision with the reason
- The rules describe the target: the code may still break some of them

# Boundary With the Including Repos

## `I1` (No dependency on an including repo)

- Dependencies point one way: including repo -> `helpers`
- `helpers` does not:
  - Import a module of an including repo, not even inside `try` / `except`
  - Branch on the name of an including repo
  - Require a file, a config key, or an env var that only one including repo has
- **Check**: a test parses the imports and fails on a module of an including repo

## `I2` (Helpers provides mechanisms, the including repo decides)

- `helpers` knows how to do something; the including repo chooses what, where, and
  with which provider
- Decisions that belong to the including repo:
  - Cloud provider, account, region, and bucket
  - Container registry and image name
  - CI system, issue tracker, and chat notifications
  - Which optional tasks and checks run
- **Bad**: `helpers` supports one container registry, or hardcodes its address
- **Good**: the including repo names its registry in `repo_config.yaml`
  ```yaml
  container_registry_info:
    ecr: <ACCOUNT>.dkr.ecr.<REGION>.amazonaws.com
  ```
- Removing a provider that an including repo can choose removes a mechanism
- **Check**: a new provider needs new code behind the same interface, and no change
  in the callers

## `I3` (Decisions come in through explicit interfaces)

- An including repo configures `helpers` only through:
  - Function parameters and CLI options
  - `repo_config.yaml`
  - Documented env vars
  - Code that it passes in or registers, e.g., its own tasks in its own `tasks.py`
- `helpers` does not probe for the code of an including repo to discover a behavior
- **Check**: each setting is documented in one place

## `I4` (Defaults are neutral)

- No company name, account, host, bucket, or credential in the code or in a default
- A missing setting fails only the operation that needs it, with a message that names
  the setting
  - Import time and `invoke --list` never fail for a missing setting
- **Check**: `invoke --list` works with an empty environment

# Independence

## `I5` (Helpers works standalone)

- A new contributor clones `helpers`, runs the invoke tasks, and runs the tests with
  no including repo, no company account, and no cloud account
- The settings of the `helpers` repo itself (e.g., its `repo_config.yaml`) apply to
  `helpers` only
- **Check**: CI of `helpers` runs with no cloud credentials

## `I6` (Optional integrations stay optional)

- A cloud SDK, a database, or an LLM client is needed only by the code that uses it
- Importing a general module (I/O, strings, system, data) needs no cloud SDK and no
  credentials
- Tests of an integration use mocks or local services
- **Check**: import the general modules in an environment without the optional
  packages
  - `helpers/test/test_design_invariants.py::Test_design_invariants1::test_optional_packages1`
    imports them in a subprocess that blocks `boto3`, `botocore`, `moto`,
    `openai`, `psycopg2`, and `s3fs`
  - A new optional package must be added to `_OPTIONAL_PACKAGES` of the test

## `I7` (Helpers works at any location)

- `helpers` can be the repo root or a submodule at any depth
- Find paths from the Git root and the location of `helpers`, never from the current
  dir or a fixed parent layout
- **Check**: the tests pass both standalone and inside an including repo

# Evolution

## `I8` (Public names are an interface)

- Including repos import the modules, call the invoke tasks, and set the config keys
  and env vars
- A rename or a removal comes with a migration note: old name -> new name
- **Check**: the PR description lists the breaking changes

## `I9` (Dependencies inside helpers point one way)

- A low-level module (e.g., `hdbg`, `hprint`, `hio`) does not import a higher-level
  module
- No import cycles
- See `ARCH1` in
  [`architecture.rules.md`](/.claude/skills/architecture.rules.md)
- **Check**: a test parses the imports and fails on a forbidden one
  - `helpers/test/test_design_invariants.py` parses the module-level imports of
    `helpers/*.py` with `ast` (imports inside functions are lazy and skipped)
  - `test_no_import_cycles1`: no import cycle among `helpers/*.py`
  - `test_low_level_modules1`: the low-level modules (`_LOW_LEVEL_MODULES`:
    `hclipboard`, `hdbg`, `hintrospection`, `hio`, `hlogging`, `hprint`,
    `hserver`, `hsystem`, `hwarnings`) import only each other
  - Adding a module to `_LOW_LEVEL_MODULES` is a reviewed change
