import logging
import os
from unittest import mock

import helpers.henv as henv
import helpers.hunit_test as hunitest

_LOG = logging.getLogger(__name__)


# #############################################################################
# Test_env1
# #############################################################################


class Test_env1(hunitest.TestCase):
    def test_get_system_signature1(self) -> None:
        txt = henv.get_system_signature()
        _LOG.debug(txt)


class Test_get_helpers_env_vars1(hunitest.TestCase):
    def test1(self) -> None:
        """
        Check that `get_helpers_env_vars()` returns only `HELPERS_*` names.
        """
        # Prepare inputs.
        env = {
            "HELPERS_CI": "1",
            "HELPERS_HOST_NAME": "host",
            "CSFY_CI": "1",
            "AM_CI": "1",
            "PATH": "/usr/bin",
        }
        # Run test.
        with mock.patch.dict(os.environ, env, clear=True):
            actual = henv.get_helpers_env_vars()
        # Check outputs.
        self.assertEqual(sorted(actual), ["HELPERS_CI", "HELPERS_HOST_NAME"])
