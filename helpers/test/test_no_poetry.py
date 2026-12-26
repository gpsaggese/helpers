import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest

# The paths whose Poetry matches stay, per `PR_U1` of
# `specs/HelpersTask1465/05-tasks.md`.
_KEPT_PATHS = [
    # The history of the cleanup project.
    "specs",
    # The old MkDocs site, until `PR_W3`.
    "docs_mkdocs",
    # The papers, per `D26`.
    "papers",
    # The release history.
    "changelog.txt",
    "dev_scripts_helpers/thin_client/changelog.txt",
    # The migration notes of the move to `uv`.
    "docs/tools/dev_system/all.devops_docker.how_to_guide.md",
    "docs/tools/thin_environment/all.thin_environment.reference.md",
    # `toml_merge.py` merges the `[tool.poetry]` tables of any TOML file, and its
    # test data and the test data of `test_hprint.py` are Poetry files.
    "dev_scripts_helpers/coding_tools/toml_merge.py",
    "dev_scripts_helpers/coding_tools/test/test_toml_merge.py",
    "helpers/test/test_hprint.py",
    "helpers/test/outcomes/Test_sort_dictionary.test1",
    # The golden copy of an old version of `all.runnable_repo.reference.md`.
    "dev_scripts_helpers/documentation/test/outcomes/Test_render_images2.test2",
    # This test.
    "helpers/test/test_no_poetry.py",
]


# #############################################################################
# Test_no_poetry1
# #############################################################################


class Test_no_poetry1(hunitest.TestCase):
    """
    Check that no Poetry file, command, or doc is left outside the kept paths.
    """

    def test1(self) -> None:
        """
        Check that `git grep` finds no `poetry` outside the kept paths.
        """
        # Prepare inputs.
        excluded_paths = " ".join(f"':!{path}'" for path in _KEPT_PATHS)
        cmd = f"git grep -I -l -i poetry -- . {excluded_paths}"
        # Run test.
        _, actual = hsystem.system_to_string(cmd, abort_on_error=False)
        # Check outputs.
        self.assert_equal(actual, "")
