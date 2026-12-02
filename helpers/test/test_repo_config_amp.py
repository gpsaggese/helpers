import logging

import helpers.hserver as hserver
import helpers.hunit_test as hunitest
import helpers.repo_config_utils as hrecouti

_LOG = logging.getLogger(__name__)


# #############################################################################
# TestRepoConfig_Amp
# #############################################################################


class TestRepoConfig_Amp(hunitest.TestCase):
    # Difference between `cmamp` and `kaizenflow`.
    expected_repo_name = "//cmamp"

    def test_repo_name1(self) -> None:
        """
        Show that when importing repo_config, one doesn't get necessarily the
        outermost repo_config (e.g., for lime one gets amp.repo_config).
        """

        actual = hrecouti.get_repo_config().get_name()
        _LOG.info(
            "actual=%s expected_repo_name=%s", actual, self.expected_repo_name
        )

    def test_config_func_to_str(self) -> None:
        _LOG.info(hserver.config_func_to_str())
