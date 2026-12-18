# IN PROGRESS

## Build system (IN PROGRESS)

### [.] Understand GH stack flow

draft.how_to.Use_GitHub_Stacked_PR_workflow.md

### [.] Make the unit tests pass in `umd_classes`

- [x] Run `pytest_log msml610/test/test_gen_slides.py`
- [x] Run `pytest_log data605/test/test_gen_slides.py`
- [.] Run `linters2/lint.py --action pyright`
- [x] PASS `pytest_log class_scripts`
- [ ] Run `pytest_log msml610/test data605/test class_scripts`
- [ ] Do a run of all the tests in `pytest_log .` (with the 3 builds)
- [ ] Run coverage

data605/test/test_gen_slides.py::Test_Data605_Run_notes_to_pdf_py::test_tex_output msml610/test/test_gen_slides.py::Test_Msml610_Run_notes_to_pdf_py::test_tex_output msml610/test/test_gen_slides.py::Test_Msml610_Run_notes_to_pdf_py::test_typ_output

data605/test/test_gen_slides.py::Test_Data605_Run_notes_to_pdf_py::test_tex_pdf

Test_Msml610_Run_notes_to_pdf_py

  ```
  pytest msml610/test

  msml610/test/test_gen_slides.py::Test_Msml610_Run_gen_slides_py::test_gen_slides_first_lesson
  msml610/test/test_gen_slides.py::Test_Msml610_Run_gen_slides_py::test_render_all_lessons
  msml610/test/test_gen_slides.py::Test_Msml610_Run_notes_to_pdf_py::test_notes_to_pdf_md
  msml610/test/test_gen_slides.py::Test_Msml610_Run_notes_to_pdf_py::test_notes_to_pdf_tex
  ```

- [x] IN PROGRESS Save tex and typ files for all the lessons
  - [x] pytest_log msml610/test/test_gen_slides.py::Test_Msml610_Run_notes_to_pdf_py::test_tex_output
  - [x] pytest_log msml610/test/test_gen_slides.py::Test_Msml610_Run_notes_to_pdf_py::test_typ_output
- [x] Make all the lessons compile to latex
  - [x] pytest_log msml610/test/test_gen_slides.py::Test_Msml610_Run_notes_to_pdf_py::test_typ_pdf
  - [x] pytest_log msml610/test/test_gen_slides.py::Test_Msml610_Run_notes_to_pdf_py::test_tex_pdf

### [.] Getting all tests to run on GitHub

```
gh run list --workflow fast_tests.yml --limit 1 --json databaseId -q '.[0].databaseId' | xargs gh run view --log >output.txt
pytest_failed.py -i output.txt

Build      | Status | Passed | Skipped | Failed | Total | Duration |
---------- | ------ | ------ | ------- | ------ | ----- | -------- |
output.txt | PASS   | 3534   | 188     | 0      | 3722  | 259.08s  |

But there are more skipped by apple which is weird

Also there are warning when parsing
16:32:23 - WARN  hpytest.py parse_failed_tests:621                      Could not parse test status from line='helpers/test/test_hllm_cli.py::Test_llm1::test1 SKIPPED (Test requires'

> grep "SKIPPED" output.txt  | wc -l
     288
```

### [.] Improve the .github

- [ ] Clean up .github/workflows/
  - Survey which are still useful and update documentation

- [ ] Clean the documentation
  vi helpers_root/docs/build_system/all.linter_gh_workflow.explanation.md helpers_root/docs/build_system/all.gitleaks_workflow.explanation.md helpers_root/docs/tools/all.invoke_workflows.how_to_guide.md helpers_root/docs/work_organization/all.github_projects_process.reference.md ./helpers_root/docs/work_organization/all.buildmeister.how_to_guide.md ./helpers_root/docs/tools/git/all.gitleaks.reference.md

- [ ] Add a yamllint to pre-commit
  - repo: https://github.com/adrienverge/yamllint

- [ ] Add

## pytest tooling (IN PROGRESS)

### [.] Improve documentation

- Update the files
./dev_scripts_helpers/testing/README.md
./dev_scripts_helpers/testing/pytest_testing_system.README.md
./helpers/test/docs/all.unit_test_framework.explanation.md
./helpers/test/docs/all.write_unit_tests.how_to_guide.md

tmp.pytest_repro.sh
tmp.diff.sh
...

- There are several scripts
  - pytest_failed.py
  - pytest_multi_build.py
  - pytest_failed_multi_build.py

- Run a short test

  ```
  > pytest_multi_build.py --target dev_scripts_helpers/documentation/test/test_split_text_in_chapters.py
  > pytest_multi_build.py --target dev_scripts_helpers/documentation/test/
  ```
  - This generates `tmp.pytest_multi_build.<build_name>.txt`, one for each build

- Analyze for a single build
  ```
  > pytest_failed.py -i tmp.pytest_multi_build.apple.txt
  ```

- Analyze for all builds
  ```
  > pytest_failed_multi_build.py
  ```
  generates `tmp.pytest_failed.<build_name>.<tag>.txt` for each build and then
  files
  `tmp.pytest_failed_multi_build.failed_tests.txt`
  `tmp.pytest_failed_multi_build.repro.sh`

- To diagnose the problems for locally run tests
  ```
  claude> /pytest.triage_local_unit_tests tmp.pytest_failed_multi_build.repro.sh
  ```

- It is possible to "concat" debugging sessions (e.g., run pytest, then run the
  repro, then extract the failing tests from the repro)

  // TODO(ai_gp): Improve
  ```
  > pytest_failed.py -i tmp.pytest_multi_build.apple.txt --in_build_tag ... --out_build_tag
  > tmp.pytest_failed_multi_build.repro.sh
  > pytest_failed.py -i tmp.pytest_multi_build.apple.txt --in_build_tag ... --out_build_tag
  > tmp.pytest_failed_multi_build.repro.sh
  ```

- Check on GH CI
  ```
  i gh_workflow_list
  i gh_watch
  ```
  which generates a log like `tmp.failure.check_if_the_linter_was_run.helperstask1273_get_mac_tests_to_pass.txt`
  ```
  > pytest_failed.py -i tmp.failure.fast_tests.helperstask1273_get_mac_tests_to_pass.txt
  20:17:32 - INFO  pytest_failed.py _process_single_file:227              Created 'passed_tests.txt' 20:17:32 - INFO  pytest_failed.py _process_single_file:233              Created 'failed_tests.txt'
  20:17:32 - INFO  pytest_failed.py _process_single_file:239              Created 'skipped_tests.txt'
  20:17:32 - INFO  pytest_failed.py _process_single_file:245              Created 'updated_tests.txt'
  20:17:32 - INFO  pytest_failed.py _process_single_file:252              Created 'tests_by_duration.txt'
  20:17:32 - INFO  pytest_failed.py _process_single_file:258              Created 'duration_stats.txt'
  20:17:32 - INFO  pytest_failed.py _process_single_file:264              Created 'stacktraces.txt'
  20:17:32 - INFO  pytest_failed.py _process_single_file:270              Created 'info.json'

  ################################################################################
  Test Outcome Summary
  ################################################################################
  Build                                                            | Status | Passed | Skipped | Failed | Total | Duration |
  ---------------------------------------------------------------- | ------ | ------ | ------- | ------ | ----- | -------- |
  tmp.failure.fast_tests.helperstask1273_get_mac_tests_to_pass.txt | FAIL   | 3106   | 172     | 3      | 3281  | 263.28s  |
  ```

./pytest.triage_local_unit_tests tmp.pytest_failed_multi_build.repro.sh

/github.triage_bug tmp.failure.fast_tests.gp_scratch_31.txt

./dev_scripts_helpers/testing/pytest_failed_multi_build.py ./dev_scripts_helpers/testing/pytest_failed.py ./dev_scripts_helpers/testing/pytest_multi_build.py
./dev_scripts_helpers/testing/test/test_pytest_failed_multi_build.py ./dev_scripts_helpers/testing/test/test_pytest_failed.py ./dev_scripts_helpers/testing/test/test_pytest_multi_build.py

- In umd_classes
  > pytest --ignore=helpers_root --collect-only -qqq

> invoke pytest_repro

### [.] Audit of unit tests

- Figure out what are the tests that are runned locally but not in the CI

audit.ci_tests.md

# HIGH PRIORITY

## Build system (HIGH PRIORITY)

### [ ] Publish Docker Containers on Docker (or GitHub)
- So we can enable lots of unit tests (see audit.ci_tests.md)
- Use GitHub Container Registry (GHCR)
  - Build and push the images using GitHub Actions

### [ ] Debug password requested by Docker

helpers/test/test_amp_dev_scripts.py::Test_env1::test_get_system_signature1 Password:
Sorry, try again.
Password:

Make docker_cmd.sh not be interactive so hopefully it will crash

### [ ] Debug unit test framework failure

The actual variable from check_string seems incorrect, since it is before the
purify_text
```
ACTUAL VARIABLE: Test_notes_to_pdf_toc_options.test2
```

# BACKLOG

## Build system (BACKLOG)

### [ ] Add container unit tests for tutorials

- The tests that build a container should only be run in superslow mode (or maybe
  with a different test list), otherwise they need to pull the container from github
  and check that exists and it's runnable

- E.g., tutorials/causalnex/test/test_docker_causalnex.py

### [ ] Check / disable Builds

> ci_state.py
08:21:19 - INFO  hdbg.py init_logger:1167                               Saving log to file '/Users/saggese/src/umd_classes3/helpers_root/dev_scripts_helpers/github/ci_state.py.log'
08:21:19 - INFO  hdbg.py init_logger:1177                               > /Users/saggese/src/umd_classes3/helpers_root/dev_scripts_helpers/github/ci_state.py
08:21:24 - INFO  ci_state.py _build_table_rows:179                      Downloaded log for 'Gitleaks Scan' to 'tmp.ci_state.gitleaks_scan.master.txt'
08:21:26 - INFO  ci_state.py _build_table_rows:179                      Downloaded log for 'Publish MkDocs' to 'tmp.ci_state.publish_mkdocs.master.txt'
08:21:28 - INFO  ci_state.py _build_table_rows:179                      Downloaded log for 'Superslow tests' to 'tmp.ci_state.superslow_tests.master.txt'
| Workflow                                                          | Status  | Time  | Duration | Date       | Log                                     |
|-------------------------------------------------------------------|---------|-------|----------|------------|-----------------------------------------|
| Claude Code                                                       | skipped | 23:11 | 0m       | 0 days ago | -                                       |
| Fast tests                                                        | success | 00:10 | 6m       | 0 days ago | -                                       |
| Gitleaks Scan                                                     | failure | 00:41 | 3m       | 0 days ago | tmp.ci_state.gitleaks_scan.master.txt   |
| Graph Update: pip in /dev_scripts_helpers/thin_client #1580418405 | success | 15:25 | 0m       | 0 days ago | -                                       |
| Publish MkDocs                                                    | failure | 01:16 | 1m       | 0 days ago | tmp.ci_state.publish_mkdocs.master.txt  |
| Push on master                                                    | success | 20:00 | 2m       | 0 days ago | -                                       |
| Scheduled                                                         | success | 11:01 | 2m       | 0 days ago | -                                       |
| Slow tests                                                        | success | 00:18 | 4m       | 0 days ago | -                                       |
| Superslow tests                                                   | failure | 00:11 | 4m       | 0 days ago | tmp.ci_state.superslow_tests.master.txt |
| Test coverage                                                     | success | 00:59 | 13m      | 0 days ago | -                                       |
08:21:28 - INFO  ci_state.py _print_summary:243                         Issues found:
08:21:28 - INFO  ci_state.py _print_summary:245                           Failed: Publish MkDocs, Gitleaks Scan, Superslow tests

### [ ] Fix the helpers break

https://docs.google.com/document/d/1hrhHCl8NjTz0aU5qyP2_pF66WylG72cAz90azcEHuVk/edit?tab=t.0#heading=h.lut0m0qul78n

maybe encrypted?

## pytest tooling (BACKLOG)

### [ ] Improve the output

tmp.pytest_log.txt
tmp.pytest_repro.sh
tmp.pytest.log

### [ ] Add a duration limit (is it in invoke?)

msml610/tutorials/L09_multi_armed_bandits/test/test_docker_all.py::Test_docker::test1
...

### [ ] Order alphabetically apple -> dev_container -> docker

### [ ] It should always save the results in a dir
- Even for a single run
- Maybe replace --build_name BUILD_NAME with an --output_dir?

### [ ] Use a shorter build tag

Build                                                           | Status | Passed | Skipped | Failed | Total | Duration |
--------------------------------------------------------------- | ------ | ------ | ------- | ------ | ----- | -------- |
tmp.failure.slow_tests.umdtask517_get_regressions_to_pass_1.txt | FAIL   | 41     | 51      | 4      | 96    | 140.34s  |

saggese@gpmac.local venv:(client_venv.helpers) branch:'UmdTask517_Get_regressions_to_pass_1' ~/src/helpers1
> pytest_failed.py -i tmp.failure.slow_tests.umdtask517_get_regressions_to_pass_1.txt

### [ ] Add --daemon option to wait (not it's by default)

### [ ] Unit test the hunittest

### [ ] Extend playback to classes and create a mock

### [ ] Mock system calls

- Create an approach to mock system calls (e.g., hsystem.)
  - Record the input and the output
  - Play it back when requested
  - Assert for the queries not done
  - Enforce order or not

- E.g., if we call gh pr list we want to have a way to return what the gh pr list
  would do

  gh pr list | jq | sed | sort | head

### [ ] Organize / improve pytest skip decorators

P0

Reorganize all the @pytest.mark.skipif( in the code
into test lists and update ./pytest_skip_conditions.md

### [ ] Fix garbage from unit tests

1) E.g., for

?? tmp.lint_text.tmp.md_to_speech.extract.05a6295d.md
?? tmp.lint_text.tmp.md_to_speech.extract.06bff714.md
?? tmp.lint_text.tmp.md_to_speech.extract.1c436c62.md
?? tmp.lint_text.tmp.md_to_speech.extract.247024cc.md
?? tmp.lint_text.tmp.md_to_speech.extract.3095e28e.md
?? tmp.lint_text.tmp.md_to_speech.extract.39de857e.md

use a scratch space in the test env so that tmp files are written there

2) Why are not deleted?

ls helpers/test/outcomes/TestGenerateAwsFiles.test1/tmp.scratch/.aws/c

### [ ] Improving mocking

Create a way to mock all this stuff, add comments explaining why, make sure
they are all called

  ```
  # Run test.
  with (
      umock.patch.object(hltltagh, "gh_login"),
      umock.patch.object(
          hgit,
          "get_repo_full_name_from_dirname",
          return_value="causify-ai/helpers",
      ),
      umock.patch.object(
          hplayba, "recording", return_value=contextlib.nullcontext()
      ),
      umock.patch.object(hltltagh, "gh_get_open_prs") as mock_open_prs,
      umock.patch.object(
          hltltagh, "gh_get_workflow_type_names"
      ) as mock_type_names,
      umock.patch.object(
          hltltagh, "gh_get_workflows", return_value=workflows
      ),
      umock.patch.object(
          hltltagh, "gh_get_workflow_details"
      ) as mock_details,
  ):
      hltltagh.gh_create_mock_fixture(ctx)
  ```

# DONE
