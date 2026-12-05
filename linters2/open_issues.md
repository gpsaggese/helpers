# EPIC: Deploy Linter2

Open issues: 5

## 1. Fix `amp_fix_md_links` Linter to Preserve Valid Links Instead of Rewriting Them

The linter was designed when all docs lived under a single `/docs` root, so
converting every link to an absolute path was safe. Now that MD files also live
in their respective module subdirectories, the linter breaks valid relative links
(e.g., `./sibling.md` → `/sibling.md`) and fails to rewrite same repo GitHub blob
URLs to their correct local paths.

Notes:

- The work needs to be done under `linter2` since the old linter is being
  deprecated

## 2. Fix Import Converter Adding Import to Exec Scripts

Fix the import converter, which adds the following to executable scripts:

```text
Import as:

import dev_scripts_helpers.documentation.convert_table as dsdccotbl
```

E.g.,

```python
#!/usr/bin/env python
"""
Convert markdown tables, CSV, and TSV formats.

Supports file I/O and stdin/stdout with mode specification.

Example:
# CSV to markdown
> python convert_table.py -i table.csv -o table.md

# TSV to CSV
> python convert_table.py -i table.tsv -o table.csv

# stdin to stdout with mode flags
> python convert_table.py -i - -o - --input_mode md --output_mode csv

# Copy to clipboard
> python convert_table.py -i table.csv --output_mode md --pbcopy

Import as:

import dev_scripts_helpers.documentation.convert_table as dsdccotbl
"""
```

## 3. Remove Dead Code

Look for dead code:

```bash
pip install vulture
vulture your_project/
```

Or:

```bash
uvx vulture --exclude "test_*.py" --min-confidence 70 . | tee cfile
```

Notes:

- Unused imports (F401), unused variables (F841), redefined imports (F811), and
  unreachable code have been fixed
- The `if False:` / `if True:` blocks are intentionally left as they are, since
  they contain real code that was disabled
- The tool does not find much of interest: it could become part of the linter, to
  give feedback on the code being worked on
- Status: paused

## 4. Linter2 Adds Frames That Are Not Needed

Fix the linter bug visible on `helpers_root/helpers/test/test_hunit_test_utils.py`.

The original issue includes a screenshot, not reproduced here.

## 5. Release Linter2

We want to switch from `linters` to `linters2`.

- [x] Read the code under `linters2/` and understand the changes
  - Use `.pre-commit-config.yaml`
  - Keep using our Git hooks (although there is some overlap)
  - No `pylint`, `black` → `ruff`
  - For the phases not covered by `pre-commit`, our code is reused
    (`normalize_import.py`, `add_class_frame.py`)
- [x] Look for all the documentation to update, e.g., from
  `helpers_root/docs/tools/all.precommit.how_to_guide.md` to `linter2/docs/...`
- [ ] Prepare a plan to transition for the team
- [ ] Change the GH actions to use the new flow
- [ ] Think about how to integrate `ty` (`dockerized_ty.py`) besides `pyright`,
  ...
- [ ] Start using `uv` instead of dockerized executables when possible
  (`#!/usr/bin/env -S uv run`)

TODO(gp): Find my notes

# EPIC: Improve Dev System

Open issues: 11

## 1. Mac Build Is Broken

Something changed between 2 weeks ago and the day the issue was filed:

```text
> i docker_bash --base-image=<registry>/<image> --skip-pull --debug
...
# invoke print_env
docker: Cannot connect to the Docker daemon at unix:///var/run/docker.sock. Is the docker daemon running?.
...
  File "/app/helpers_root/helpers/hserver.py", line 994, in use_docker_db_container_name_to_connect
    assert use_docker_sibling_containers()
AssertionError
```

To rewind the `master` branch of the repos:

```bash
git checkout $(git log --before="2 week ago" --oneline | head -1 | awk '{ print $1 }')
```

Changes to the runnable dirs might be the culprit.

Notes:

- The break was traced to a recent change
- A fix is proposed and works on one Mac: it still needs to be tried by the
  reporter

## 2. Fix Tests for Dockerized Containers

- The tests pass on macOS, but there are some weird failures on Linux CI
- We should have a separate flow to build these containers and push them to the
  repo as part of CD and not unit tests
- For now we will disable them

## 3. Extend `invoke` to Handle the Lifecycle of PRs

We should have a clear policy for creating and merging local and remote branches,
e.g., using `i git_branch_create` to create local and remote at the same time
plus a draft PR, and an equivalent approach for merging.

There is no use case for creating a local branch without a remote and a PR: git
allows this flexibility, but it only creates a chance of getting things into
weird states.

## 4. Create a Mechanism to Align Dev Container and Thin Env With Codebase

We want to version the thin env so that we can control when devs need to rebuild
it.

- Containers and thin env have a version when they are built
- The code requires a certain version of the container and of the thin env
- When the code starts, it checks that the minimal versions for the container and
  the thin env are satisfied, otherwise it requires a rebuild

## 5. Get All Tests to Pass on macOS

Notes:

- Some tests in
  `helpers_root/dev_scripts_helpers/documentation/test/test_lint_txt.py` don't
  pass

## 6. Survey and Enable All Failing or Disabled Unit Tests

Survey and enable all the unit tests that do not pass in all the repos.

- Come up with a list of files
- Decide what to do
- Fix

## 7. Find Tests That Can Run Inside the Dev Container

- Find and mark which tests need to be run inside the container
- This is an extension of the unit test framework and runnable dirs

## 8. Increase Code Coverage to 80%

- Increase the coverage of the unit tests for each repo to reach ~80%
- Do a run of the coverage to understand which dirs and repos need love
- File issues for components to different persons
- Use the `/testing.reach_coverage` Claude Code skill

## 9. Get Allure Back Online

The problem is how to track the health of the regression, e.g., if by mistake one
disables a big chunk of regressions, or the tests become very slow.

We want to get Allure back as part of the Buildmeister duties.

- [ ] Understand the current state
- [ ] Check that the documentation is up to date
- [ ] Create an official doc with all the services available with IP, pointers to
  docs, who is in charge of what, etc.

Notes:

- The three Allure workflows are back online
- Service URLs, storage paths, ownership, and tuning knobs are in a reference doc
- Slow tests ran fully green
- Superslow tests published the report and passed the regression health gate: the
  run failed only at the final "fail if pytest failed" step, which is intended
- A comment says the issue is good to close

## 10. Improve Thin Env Build and Dev Container

Switch the thin env to `uv` and pin the version of Python (e.g., 3.11).

This is probably a good idea to do after we have a mechanism to version the thin
env.

Notes:

- Keep the thin env and the container in sync as much as possible, both for
  packages and for Python version
- Start with a plan for the thin env, make sure it works, and then continue to
  the dev containers

## 11. Upgrade the Entire System to the Latest Python

- [ ] Update to the latest Python possible (ideally 3.12)
- [ ] Control the version of Python everywhere (dev container, thin env, lambda)
  - Put the version of Python in `repo_config.yaml`
- [ ] Create a procedure for updating Python
  - Ideally bump the version in `repo_config.yaml`, run all the tests in all the
    repos, and update if everything passes

# EPIC: Release and Publish `hcache2.0`

Open issues: 2

## 1. Write a Paper About `hcache`

We have built many interesting components that solve problems that devs have and
that are not solved elsewhere, e.g., caching, linter, unit testing framework.

In an ideal world we would have created one repo for each of these systems, but
maintaining them would have been a nightmare (GitHub subrepos, pointers,
releasing them as packages, etc.).

The solution was to put everything we use to make development simpler in
`//helpers`. To document all of this, we started a dev system paper.

Question: is the doc of the cache its own paper, or just a section of the dev
system paper?

Current take: keep `//helpers` and the dev system paper together.

- Peel off chunks that can go by themselves as separate papers
- Create tutorials and blogs

Tasks:

- [ ] Write a paper on `hcache_simple` explaining the architecture choices and why
  it is pretty cool
- [ ] Check the docs we started writing in the dev system paper

## 2. Write a Blog and Tutorials About `hcache`

Extract a blog about `hcache`, with tutorials, etc.

We already have all the materials: we just have to polish and publish.
