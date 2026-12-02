import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest


class Test_no_company_env_vars1(hunitest.TestCase):
    """
    Check that no Causify-era env var name is left in the code and docs.
    """

    def test1(self) -> None:
        """
        Check that `git grep` finds no `CSFY_`, `AM_`, or `CK_` name outside
        `specs/`, except the old -> new table of the migration note.
        """
        # Prepare inputs.
        cmd = (
            'git grep -I -w -E "(CSFY|AM|CK)_[A-Z0-9_]*" -- . '
            "':!specs' "
            "':!docs/tools/dev_system/all.devops_docker.reference.md'"
        )
        # Run test.
        rc, actual = hsystem.system_to_string(cmd, abort_on_error=False)
        # Check outputs: `git grep` returns 1 when nothing matches.
        self.assertEqual(rc, 1, actual)
