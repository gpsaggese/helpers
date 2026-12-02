import logging
import os
import unittest.mock as umock

import pytest

import helpers.hprint as hprint
import helpers.hserver as hserver
import helpers.hunit_test as hunitest

_LOG = logging.getLogger(__name__)


# #############################################################################
# _TestCase1
# #############################################################################


class _TestCase1:
    # def test_config_func_to_str1(self) -> None:
    #     val = hserver.config_func_to_str()
    #     _LOG.info("val=\n%s", val)
    #     if self.exp_config_func_to_str is not None:
    #         self.assert_equal(val, self.exp_config_func_to_str)

    def test_consistency1(self) -> None:
        hserver._dassert_setup_consistency()

    def test_is_host_csfy_server1(self) -> None:
        val = hserver.is_host_csfy_server()
        _LOG.info("val=\n%s", val)
        if self.exp_is_host_csfy_server is not None:
            self.assertEqual(val, self.exp_is_host_csfy_server)

    def test_is_host_mac1(self) -> None:
        val = hserver.is_host_mac()
        _LOG.info("val=\n%s", val)
        if self.exp_is_host_mac is not None:
            self.assertEqual(val, self.exp_is_host_mac)

    def test_get_docker_info1(self) -> None:
        val = hserver.get_docker_info()
        _LOG.info("val=\n%s", val)
        # Remove the docker version since it is not stable.
        val = hprint.filter_text("docker_version=", val)
        if self.exp_get_docker_info is not None:
            self.assert_equal(val, self.exp_get_docker_info)

    def test_get_setup_settings1(self) -> None:
        setups = hserver._get_setup_settings()
        val = hserver._setup_to_str(setups)
        _LOG.info("val=\n%s", val)
        if self.exp_get_setup_settings is not None:
            self.assert_equal(val, self.exp_get_setup_settings)

    # def test_get_setup_signature1(self) -> None:
    #     val = hserver._get_setup_signature()
    #     _LOG.info("val=\n%s", val)
    #     if self.exp_get_setup_signature is not None:
    #         self.assert_equal(val, self.exp_get_setup_signature)

    def test_is_inside_ci1(self) -> None:
        val = hserver.is_inside_ci()
        _LOG.info("val=\n%s", val)
        if self.exp_is_inside_ci is not None:
            self.assertEqual(val, self.exp_is_inside_ci)


# #############################################################################
# Test_hserver1
# #############################################################################


class Test_hserver1(_TestCase1, hunitest.TestCase):
    """
    Smoke test without checking anything.
    """

    def setUp(self) -> None:
        super().setUp()
        self.exp_config_func_to_str = None
        self.exp_get_docker_info = None
        self.exp_get_setup_settings = None
        self.exp_get_setup_signature = None
        self.exp_is_host_csfy_server = None
        self.exp_is_host_mac = None
        self.exp_is_inside_ci = None


# #############################################################################
# Test_hserver_inside_ci1
# #############################################################################


@pytest.mark.skipif(
    not hserver.is_inside_ci(),
    reason="Config not matching",
)
class Test_hserver_inside_ci1(_TestCase1, hunitest.TestCase):
    """
    Run tests inside CI.
    """

    def setUp(self) -> None:
        super().setUp()
        self.exp_config_func_to_str = None
        self.exp_get_docker_info = hprint.dedent(r"""
            Docker info
              has_docker=True
              docker_needs_sudo=False
              has_privileged_mode=True
              is_inside_docker=True
              has_docker_sibling_containers_support=True
              has_docker_children_containers_support=True
            """)
        self.exp_get_setup_settings = hprint.dedent(r"""
            is_inside_docker_container_on_csfy_server     False
            is_outside_docker_container_on_csfy_server    False
            is_inside_docker_container_on_host_mac        False
            is_outside_docker_container_on_host_mac       False
            is_inside_docker_container_on_external_linux  False
            is_outside_docker_container_on_external_linux False
            is_dev4                                       False
            is_ig_prod                                    False
            is_prod_csfy                                  False
            is_inside_ci                                  True
            """)
        self.exp_get_setup_signature = None
        self.exp_is_host_csfy_server = False
        self.exp_is_host_mac = False
        self.exp_is_inside_ci = True


# #############################################################################
# Test_hserver_inside_docker_container_on_csfy_server1
# #############################################################################


@pytest.mark.skipif(
    not hserver.is_inside_docker_container_on_csfy_server(),
    reason="Config not matching",
)
class Test_hserver_inside_docker_container_on_csfy_server1(
    _TestCase1, hunitest.TestCase
):
    """
    Run tests inside Docker container on a Causify dev server.
    """

    def setUp(self) -> None:
        super().setUp()
        self.exp_config_func_to_str = ""
        self.exp_get_docker_info = hprint.dedent(r"""
            Docker info
              has_docker=True
              docker_needs_sudo=False
              has_privileged_mode=True
              is_inside_docker=True
              has_docker_sibling_containers_support=True
              has_docker_children_containers_support=True
            """)
        self.exp_get_setup_settings = hprint.dedent(r"""
            is_inside_docker_container_on_csfy_server     True
            is_outside_docker_container_on_csfy_server    False
            is_inside_docker_container_on_host_mac        False
            is_outside_docker_container_on_host_mac       False
            is_inside_docker_container_on_external_linux  False
            is_outside_docker_container_on_external_linux False
            is_dev4                                       False
            is_ig_prod                                    False
            is_prod_csfy                                  False
            is_inside_ci                                  False
            """)
        self.exp_get_setup_signature = ""
        self.exp_is_host_csfy_server = True
        self.exp_is_host_mac = False
        self.exp_is_inside_ci = False


# #############################################################################
# Test_hserver_outside_docker_container_on_csfy_server1
# #############################################################################


@pytest.mark.skipif(
    not hserver.is_outside_docker_container_on_csfy_server(),
    reason="Config not matching",
)
class Test_hserver_outside_docker_container_on_csfy_server1(
    _TestCase1, hunitest.TestCase
):
    """
    Run tests outside Docker container on a Causify dev server.
    """

    def setUp(self) -> None:
        super().setUp()
        self.exp_config_func_to_str = ""
        self.exp_get_docker_info = hprint.dedent(r"""
            Docker info
              has_docker=True
              docker_needs_sudo=False
              has_privileged_mode=True
              is_inside_docker=False
              has_docker_sibling_containers_support=*undef*
              has_docker_children_containers_support=*undef*
            """)
        self.exp_get_setup_settings = hprint.dedent(r"""
            is_inside_docker_container_on_csfy_server     False
            is_outside_docker_container_on_csfy_server    True
            is_inside_docker_container_on_host_mac        False
            is_outside_docker_container_on_host_mac       False
            is_inside_docker_container_on_external_linux  False
            is_outside_docker_container_on_external_linux False
            is_dev4                                       False
            is_ig_prod                                    False
            is_prod_csfy                                  False
            is_inside_ci                                  False
            """)
        self.exp_get_setup_signature = ""
        self.exp_is_host_csfy_server = True
        self.exp_is_host_mac = False
        self.exp_is_inside_ci = False


# #############################################################################
# Test_hserver_inside_docker_container_on_gp_mac1
# #############################################################################


@pytest.mark.skipif(
    not (hserver.is_inside_docker() and hserver.is_host_gp_mac()),
    reason="Config not matching",
)
class Test_hserver_inside_docker_container_on_gp_mac1(
    _TestCase1, hunitest.TestCase
):
    """
    Run tests inside Docker container on GP's Mac.
    """

    def setUp(self) -> None:
        super().setUp()
        self.exp_config_func_to_str = ""
        self.exp_get_docker_info = hprint.dedent(r"""
            Docker info
              has_docker=True
              docker_needs_sudo=False
              has_privileged_mode=True
              is_inside_docker=True
              has_docker_sibling_containers_support=True
              has_docker_children_containers_support=True
            """)
        self.exp_get_setup_settings = hprint.dedent(r"""
            is_inside_docker_container_on_csfy_server     False
            is_outside_docker_container_on_csfy_server    False
            is_inside_docker_container_on_host_mac        True
            is_outside_docker_container_on_host_mac       False
            is_inside_docker_container_on_external_linux  False
            is_outside_docker_container_on_external_linux False
            is_dev4                                       False
            is_ig_prod                                    False
            is_prod_csfy                                  False
            is_inside_ci                                  False
            """)
        self.exp_get_setup_signature = ""
        self.exp_is_host_csfy_server = False
        self.exp_is_host_mac = True
        self.exp_is_inside_ci = False


# #############################################################################
# Test_hserver_outside_docker_container_on_gp_mac1
# #############################################################################


@pytest.mark.skipif(
    not (not hserver.is_inside_docker() and hserver.is_host_gp_mac()),
    reason="Config not matching",
)
@pytest.mark.need_dev_container
class Test_hserver_outside_docker_container_on_gp_mac1(
    _TestCase1, hunitest.TestCase
):
    """
    Run tests outside Docker container on GP's Mac.
    """

    def setUp(self) -> None:
        super().setUp()
        self.exp_config_func_to_str = ""
        self.exp_get_docker_info = hprint.dedent(r"""
            Docker info
              has_docker=True
              docker_needs_sudo=False
              has_privileged_mode=True
              is_inside_docker=False
              has_docker_sibling_containers_support=*undef*
              has_docker_children_containers_support=*undef*
            """)
        self.exp_get_setup_settings = hprint.dedent(r"""
            is_inside_docker_container_on_csfy_server     False
            is_outside_docker_container_on_csfy_server    False
            is_inside_docker_container_on_host_mac        False
            is_outside_docker_container_on_host_mac       True
            is_inside_docker_container_on_external_linux  False
            is_outside_docker_container_on_external_linux False
            is_dev4                                       False
            is_ig_prod                                    False
            is_prod_csfy                                  False
            is_inside_ci                                  False
            """)
        self.exp_get_setup_signature = ""
        self.exp_is_host_csfy_server = False
        self.exp_is_host_mac = True
        self.exp_is_inside_ci = False


# #############################################################################


# TODO(gp): Add test mocking the environment variables in _get_setup_signature.
# We should have one class for each set up (e.g., outside Mac, outside Linux,
# inside Docker, inside CI, etc.)


# #############################################################################
# Test_get_host_mac_version1
# #############################################################################


class Test_get_host_mac_version1(hunitest.TestCase):
    """
    Test the macOS version functions with a mocked Darwin kernel version.
    """

    def helper(self, host_os_version: str, expected: str) -> None:
        """
        Check `get_host_mac_version()` for a Darwin kernel version.
        """
        # Run test.
        with umock.patch.object(
            hserver, "_get_host_os_version", return_value=host_os_version
        ):
            actual = hserver.get_host_mac_version()
        # Check outputs.
        self.assert_equal(actual, expected)

    def test1(self) -> None:
        """
        Test that a known Darwin version returns its macOS name.
        """
        self.helper("25.2.0", "Tahoe")

    def test2(self) -> None:
        """
        Test that Darwin 23 returns Sonoma.
        """
        self.helper("23.6.0", "Sonoma")

    def test3(self) -> None:
        """
        Test that a Darwin version newer than the mapping does not fail.
        """
        self.helper("27.2.0", "Darwin27")

    def test4(self) -> None:
        """
        Test that an unsupported old Darwin version fails.
        """
        # Run test.
        with (
            umock.patch.object(
                hserver, "_get_host_os_version", return_value="18.7.0"
            ),
            self.assertRaises(ValueError) as cm,
        ):
            hserver.get_host_mac_version()
        # Check outputs.
        self.assertIn("Darwin version 18", str(cm.exception))


# #############################################################################
# Test_is_mac_version_with_sibling_containers1
# #############################################################################


class Test_is_mac_version_with_sibling_containers1(hunitest.TestCase):
    """
    Test `_is_mac_version_with_sibling_containers()`.
    """

    def helper(self, host_os_version: str, expected: bool) -> None:
        """
        Check the function on a Mac with a Darwin kernel version.
        """
        # Run test.
        with (
            umock.patch.object(hserver, "is_host_mac", return_value=True),
            umock.patch.object(
                hserver, "_get_host_os_version", return_value=host_os_version
            ),
        ):
            actual = hserver._is_mac_version_with_sibling_containers()
        # Check outputs.
        self.assertEqual(actual, expected)

    def test1(self) -> None:
        """
        Test that Catalina has no sibling containers.
        """
        self.helper("19.6.0", False)

    def test2(self) -> None:
        """
        Test that Tahoe has sibling containers.
        """
        self.helper("25.2.0", True)

    def test3(self) -> None:
        """
        Test that a macOS newer than the mapping has sibling containers.
        """
        self.helper("27.2.0", True)


# #############################################################################
# Test_is_host_mac_version1
# #############################################################################


class Test_is_host_mac_version1(hunitest.TestCase):
    """
    Test `is_host_mac_version()`.
    """

    def test1(self) -> None:
        """
        Test that a Linux host is not a Mac of any version.
        """
        # Run test.
        with (
            umock.patch.object(hserver, "is_host_mac", return_value=False),
            umock.patch.object(
                hserver, "_get_host_os_version", return_value="5.15.0-1081-aws"
            ),
        ):
            actual = hserver.is_host_mac_version("Tahoe")
        # Check outputs.
        self.assertFalse(actual)

    def test2(self) -> None:
        """
        Test that a Mac with Darwin 25 is Tahoe.
        """
        # Run test.
        with (
            umock.patch.object(hserver, "is_host_mac", return_value=True),
            umock.patch.object(
                hserver, "_get_host_os_version", return_value="25.2.0"
            ),
        ):
            actual = hserver.is_host_mac_version("Tahoe")
        # Check outputs.
        self.assertTrue(actual)


# #############################################################################
# Test_is_inside_ci_without_aws1
# #############################################################################


class Test_is_inside_ci_without_aws1(hunitest.TestCase):
    """
    Test `is_inside_ci_without_aws()` and its use in `is_CK_S3_available()`.
    """

    def helper(
        self, csfy_ci: str, region: str, expected: bool, expected_s3: bool
    ) -> None:
        """
        Check both functions with the CI and AWS region env vars.
        """
        # Prepare inputs.
        env = {"HELPERS_CI": csfy_ci, "HELPERS_AWS_DEFAULT_REGION": region}
        # Run test.
        with (
            umock.patch.dict(os.environ, env),
            umock.patch.object(hserver, "is_dev4", return_value=False),
        ):
            actual = hserver.is_inside_ci_without_aws()
            actual_s3 = hserver.is_CK_S3_available()
        # Check outputs.
        self.assertEqual(actual, expected)
        self.assertEqual(actual_s3, expected_s3)

    def test1(self) -> None:
        """
        Test the CI of a repo with no AWS account.
        """
        self.helper("true", "", True, False)

    def test2(self) -> None:
        """
        Test the CI of a repo with an AWS account.
        """
        self.helper("true", "eu-north-1", False, True)

    def test3(self) -> None:
        """
        Test outside CI, where the region doesn't matter.
        """
        self.helper("", "", False, True)
