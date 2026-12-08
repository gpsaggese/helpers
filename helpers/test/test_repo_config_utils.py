import logging
import os

import helpers.hio as hio
import helpers.hprint as hprint
import helpers.hunit_test as hunitest
import helpers.repo_config_utils as hrecouti

_LOG = logging.getLogger(__name__)


# #############################################################################
# Test_repo_config1
# #############################################################################


class Test_repo_config1(hunitest.TestCase):
    def _create_test_file(self) -> str:
        yaml_txt = """
        repo_info:
          repo_name: helpers
          github_repo_account: gpsaggese
          github_host_name: github.com
          invalid_words:
          issue_prefix: HelpersTask

        docker_info:
          docker_image_name: helpers

        s3_bucket_info:
          unit_test_bucket_name: s3://myorg-unit-test
          html_bucket_name: s3://myorg-html
          html_ip: http://172.30.2.44

        container_registry_info:
          ecr: 123456789012.dkr.ecr.eu-north-1.amazonaws.com
          ghcr: ghcr.io/gpsaggese

        runnable_dir_info:
          use_helpers_as_nested_module: False
          venv_tag: helpers
          dir_suffix: helpers
        """
        yaml_txt = hprint.dedent(yaml_txt)
        file_name = os.path.join(self.get_scratch_space(), "yaml.txt")
        hio.to_file(file_name, yaml_txt)
        return file_name

    def _get_repo_config(self) -> hrecouti.RepoConfig:
        file_name = self._create_test_file()
        return hrecouti.RepoConfig.from_file(file_name)

    def test1(self) -> None:
        """
        Test get_name() method.
        """
        # Prepare inputs.
        repo_config = self._get_repo_config()
        expected = "//helpers"
        # Run test.
        actual = repo_config.get_name()
        # Check outputs.
        self.assert_equal(actual, expected)

    def test2(self) -> None:
        """
        Test get_repo_map() method.
        """
        # Prepare inputs.
        repo_config = self._get_repo_config()
        expected = {
            "helpers": "gpsaggese/helpers",
        }
        # Run test.
        actual = repo_config.get_repo_map()
        # Check outputs.
        self.assert_equal(str(actual), str(expected))

    # TODO(gp): Test all the methods of the RepoConfig class.


# #############################################################################
# Test_get_container_registry_url
# #############################################################################


class Test_get_container_registry_url(hunitest.TestCase):
    """
    Test `RepoConfig.get_container_registry_url()`.
    """

    def test1(self) -> None:
        """
        Test that a listed registry returns its URL.
        """
        # Prepare inputs.
        data = {
            "container_registry_info": {
                "ghcr": "ghcr.io/test_owner",
                "ecr": "123.dkr.ecr.eu-north-1.amazonaws.com",
            }
        }
        repo_config = hrecouti.RepoConfig(data)
        # Prepare outputs.
        expected = "ghcr.io/test_owner"
        # Run test.
        actual = repo_config.get_container_registry_url("ghcr")
        # Check outputs.
        self.assert_equal(actual, expected)

    def test2(self) -> None:
        """
        Test that a registry that is not listed fails with the name of its key.
        """
        # Prepare inputs.
        data = {"container_registry_info": {"ghcr": "ghcr.io/test_owner"}}
        repo_config = hrecouti.RepoConfig(data)
        # Prepare outputs.
        expected = (
            "Can't find 'container_registry_info.ecr' in repo_config.yaml: the "
            "registries are ['ghcr']"
        )
        # Run test.
        with self.assertRaises(AssertionError) as cm:
            repo_config.get_container_registry_url("ecr")
        # Check outputs.
        actual = str(cm.exception)
        self.assert_equal(actual, expected)


# #############################################################################
# Test_get_container_registries
# #############################################################################


class Test_get_container_registries(hunitest.TestCase):
    """
    Test `RepoConfig.get_container_registries()`.
    """

    def test1(self) -> None:
        """
        Test that the registries are returned in the order of the file.
        """
        # Prepare inputs.
        data = {
            "container_registry_info": {
                "ghcr": "ghcr.io/test_owner",
                "ecr": "123.dkr.ecr.eu-north-1.amazonaws.com",
                "quay": "quay.io/test_owner",
            }
        }
        repo_config = hrecouti.RepoConfig(data)
        # Prepare outputs.
        expected = ["ghcr", "ecr", "quay"]
        # Run test.
        actual = repo_config.get_container_registries()
        # Check outputs.
        self.assertEqual(actual, expected)

    def test2(self) -> None:
        """
        Test that a missing `container_registry_info` section fails.
        """
        # Prepare inputs.
        data = {"repo_info": {"repo_name": "helpers"}}
        repo_config = hrecouti.RepoConfig(data)
        # Prepare outputs.
        expected = "Can't find a non-empty 'container_registry_info' in repo_config.yaml"
        # Run test.
        with self.assertRaises(AssertionError) as cm:
            repo_config.get_container_registries()
        # Check outputs.
        actual = str(cm.exception)
        self.assert_equal(actual, expected)

    def test3(self) -> None:
        """
        Test that an empty `container_registry_info` section fails.
        """
        # Prepare inputs.
        data = {"container_registry_info": None}
        repo_config = hrecouti.RepoConfig(data)
        # Prepare outputs.
        expected = "Can't find a non-empty 'container_registry_info' in repo_config.yaml"
        # Run test.
        with self.assertRaises(AssertionError) as cm:
            repo_config.get_container_registries()
        # Check outputs.
        actual = str(cm.exception)
        self.assert_equal(actual, expected)


# #############################################################################
# Test_get_default_container_registry
# #############################################################################


class Test_get_default_container_registry(hunitest.TestCase):
    """
    Test `RepoConfig.get_default_container_registry()`.
    """

    def test1(self) -> None:
        """
        Test that the default registry is the first one of the file.
        """
        # Prepare inputs.
        data = {
            "container_registry_info": {
                "ecr": "123.dkr.ecr.eu-north-1.amazonaws.com",
                "ghcr": "ghcr.io/test_owner",
            }
        }
        repo_config = hrecouti.RepoConfig(data)
        # Prepare outputs.
        expected = "ecr"
        # Run test.
        actual = repo_config.get_default_container_registry()
        # Check outputs.
        self.assert_equal(actual, expected)


# #############################################################################
# Test__read_yaml_file
# #############################################################################


class Test__read_yaml_file(hunitest.TestCase):
    """
    Test the _read_yaml_file() function.
    """

    def _helper(self, yaml_txt: str, expected: dict, test_name: str) -> None:
        """
        Helper method to test YAML file parsing.

        :param yaml_txt: YAML content to test
        :param expected: expected parsed result
        :param test_name: name for the test file
        """
        # Prepare inputs.
        yaml_txt = hprint.dedent(yaml_txt)
        file_name = os.path.join(self.get_scratch_space(), f"{test_name}.yaml")
        hio.to_file(file_name, yaml_txt)
        # Run test.
        actual = hrecouti._read_yaml_file(file_name)
        # Check outputs.
        self.assert_equal(str(actual), str(expected))

    def test1(self) -> None:
        """
        Test basic string values parsing.
        """
        yaml_txt = """
        name: test
        repo: helpers
        """
        expected = {
            "name": "test",
            "repo": "helpers",
        }
        self._helper(yaml_txt, expected, "test1")

    def test2(self) -> None:
        """
        Test nested dictionary parsing.
        """
        yaml_txt = """
        repo_info:
          repo_name: helpers
          github_repo_account: gpsaggese
        docker_info:
          docker_image_name: helpers
        """
        expected = {
            "repo_info": {
                "repo_name": "helpers",
                "github_repo_account": "gpsaggese",
            },
            "docker_info": {
                "docker_image_name": "helpers",
            },
        }
        self._helper(yaml_txt, expected, "test2")

    def test3(self) -> None:
        """
        Test boolean and null value parsing.
        """
        yaml_txt = """
        enabled: True
        disabled: False
        empty_value:
        null_value: null
        none_value: None
        """
        expected = {
            "enabled": True,
            "disabled": False,
            "empty_value": None,
            "null_value": None,
            "none_value": None,
        }
        self._helper(yaml_txt, expected, "test3")

    def test4(self) -> None:
        """
        Test numeric value parsing (int and float).
        """
        yaml_txt = """
        integer_value: 42
        float_value: 3.14
        negative_int: -100
        """
        expected = {
            "integer_value": 42,
            "float_value": 3.14,
            "negative_int": -100,
        }
        self._helper(yaml_txt, expected, "test4")

    def test5(self) -> None:
        """
        Test comments and empty lines are ignored.
        """
        yaml_txt = """
        # This is a comment
        name: test

        # Another comment
        repo: helpers
        """
        expected = {
            "name": "test",
            "repo": "helpers",
        }
        self._helper(yaml_txt, expected, "test5")

    def test6(self) -> None:
        """
        Test complex nested structure with all types.
        """
        yaml_txt = """
        repo_info:
          repo_name: helpers
          enabled: True
          count: 42
        s3_bucket_info:
          unit_test_bucket_name: s3://test-bucket
          html_ip: http://172.30.2.44
          shared_configs_bucket_name:
            prod: s3://prod-bucket
            test:
        """
        expected = {
            "repo_info": {
                "repo_name": "helpers",
                "enabled": True,
                "count": 42,
            },
            "s3_bucket_info": {
                "unit_test_bucket_name": "s3://test-bucket",
                "html_ip": "http://172.30.2.44",
                "shared_configs_bucket_name": {
                    "prod": "s3://prod-bucket",
                    "test": None,
                },
            },
        }
        self._helper(yaml_txt, expected, "test6")

    def test7(self) -> None:
        """
        Test with the actual repo_config.yaml structure.
        """
        # Prepare inputs.
        yaml_txt = """
        repo_info:
          repo_name: helpers
          github_repo_account: gpsaggese
          github_host_name: github.com
          invalid_words:
          issue_prefix: HelpersTask
          enable_git_commit_hook: True

        docker_info:
          docker_image_name: helpers
          use_sibling_container_in_unit_tests: True
          release_team: dev_system

        s3_bucket_info:
          unit_test_bucket_name: s3://myorg-unit-test
          html_bucket_name: s3://myorg-html
          html_ip: http://172.30.2.44
          shared_configs_bucket_name:
            prod:
            preprod:
            test:

        container_registry_info:
          ecr: 123456789012.dkr.ecr.eu-north-1.amazonaws.com
          ghcr: ghcr.io/gpsaggese

        runnable_dir_info:
          use_helpers_as_nested_module: False
          venv_tag: helpers
          dir_suffix: helpers
        """
        expected = {
            "repo_info": {
                "repo_name": "helpers",
                "github_repo_account": "gpsaggese",
                "github_host_name": "github.com",
                "invalid_words": None,
                "issue_prefix": "HelpersTask",
                "enable_git_commit_hook": True,
            },
            "docker_info": {
                "docker_image_name": "helpers",
                "use_sibling_container_in_unit_tests": True,
                "release_team": "dev_system",
            },
            "s3_bucket_info": {
                "unit_test_bucket_name": "s3://myorg-unit-test",
                "html_bucket_name": "s3://myorg-html",
                "html_ip": "http://172.30.2.44",
                "shared_configs_bucket_name": {
                    "prod": None,
                    "preprod": None,
                    "test": None,
                },
            },
            "container_registry_info": {
                "ecr": "123456789012.dkr.ecr.eu-north-1.amazonaws.com",
                "ghcr": "ghcr.io/gpsaggese",
            },
            "runnable_dir_info": {
                "use_helpers_as_nested_module": False,
                "venv_tag": "helpers",
                "dir_suffix": "helpers",
            },
        }
        self._helper(yaml_txt, expected, "repo_config")


# #############################################################################
# Test_s3_bucket_info
# #############################################################################


class Test_s3_bucket_info(hunitest.TestCase):
    """
    Test the optional `s3_bucket_info` section of `RepoConfig`.
    """

    def _get_repo_config(self, s3_bucket_info_txt: str) -> hrecouti.RepoConfig:
        """
        Return a `RepoConfig` with the given `s3_bucket_info` section.

        :param s3_bucket_info_txt: the YAML lines of the section, or an empty
            string for no section
        """
        yaml_txt = f"""
        repo_info:
          repo_name: helpers
        {s3_bucket_info_txt}
        """
        yaml_txt = hprint.dedent(yaml_txt)
        file_name = os.path.join(self.get_scratch_space(), "yaml.txt")
        hio.to_file(file_name, yaml_txt)
        return hrecouti.RepoConfig.from_file(file_name)

    def _get_full_section(self) -> str:
        """
        Return a `s3_bucket_info` section with all the keys.
        """
        txt = """
        s3_bucket_info:
          unit_test_bucket_name: s3://myorg-unit-test
          html_bucket_name: s3://myorg-html
          html_ip: http://172.30.2.44
          shared_configs_bucket_name:
            prod: s3://myorg-prod-configs
        """
        return txt

    def test1(self) -> None:
        """
        Test that each accessor returns the value of its key.
        """
        # Prepare inputs.
        repo_config = self._get_repo_config(self._get_full_section())
        # Run test.
        actual = [
            repo_config.get_unit_test_bucket_path(),
            repo_config.get_html_bucket_path(),
            repo_config.get_html_bucket_path_v2(),
            repo_config.get_html_ip(),
            repo_config.get_html_ip_v2(),
            repo_config.get_shared_configs_bucket_name("prod"),
            repo_config.has_html_bucket(),
        ]
        # Check outputs.
        expected = [
            "s3://myorg-unit-test",
            "s3://myorg-html",
            "s3://myorg-html/v2",
            "http://172.30.2.44",
            "http://172.30.2.44/v2",
            "s3://myorg-prod-configs",
            True,
        ]
        self.assert_equal(str(actual), str(expected))

    def test2(self) -> None:
        """
        Test that the accessors assert with the key name when the section is
        missing.
        """
        # Prepare inputs.
        repo_config = self._get_repo_config("")
        # Run test.
        accessor_key_pairs = [
            (repo_config.get_unit_test_bucket_path, "unit_test_bucket_name"),
            (repo_config.get_html_bucket_path, "html_bucket_name"),
            (repo_config.get_html_ip, "html_ip"),
        ]
        for accessor, key in accessor_key_pairs:
            with self.assertRaises(AssertionError) as cm:
                accessor()
            # Check outputs.
            self.assertIn(f"'s3_bucket_info.{key}'", str(cm.exception))

    def test3(self) -> None:
        """
        Test that an empty key asserts with its name.
        """
        # Prepare inputs.
        s3_bucket_info_txt = """
        s3_bucket_info:
          html_bucket_name:
          html_ip: http://172.30.2.44
        """
        repo_config = self._get_repo_config(s3_bucket_info_txt)
        # Run test.
        with self.assertRaises(AssertionError) as cm:
            repo_config.get_html_bucket_path()
        # Check outputs.
        self.assertIn(
            "Can't find 's3_bucket_info.html_bucket_name'", str(cm.exception)
        )
        self.assertFalse(repo_config.has_html_bucket())

    def test4(self) -> None:
        """
        Test that `get_shared_configs_bucket_name()` returns `None` with no
        section.
        """
        # Prepare inputs.
        repo_config = self._get_repo_config("")
        # Run test.
        actual = repo_config.get_shared_configs_bucket_name("prod")
        # Check outputs.
        self.assertIsNone(actual)

    def test5(self) -> None:
        """
        Test that the commented-out section of `repo_config.yaml` is ignored by
        the YAML reader, both by PyYAML and by the custom parser.
        """
        # Prepare inputs.
        yaml_txt = """
        repo_info:
          repo_name: helpers
        # s3_bucket_info:
        #   html_bucket_name: s3://myorg-html
        """
        yaml_txt = hprint.dedent(yaml_txt)
        file_name = os.path.join(self.get_scratch_space(), "yaml.txt")
        hio.to_file(file_name, yaml_txt)
        # Run test.
        repo_config = hrecouti.RepoConfig.from_file(file_name)
        custom_data = hrecouti._read_yaml_file(file_name)
        # Check outputs.
        self.assertFalse(repo_config.has_html_bucket())
        self.assertNotIn("s3_bucket_info", custom_data)


# #############################################################################
# Test_aws_info1
# #############################################################################


class Test_aws_info1(hunitest.TestCase):
    """
    Test the optional `aws_info`, `airflow_info`, and data bucket accessors.
    """

    def _get_repo_config(self, yaml_txt: str) -> hrecouti.RepoConfig:
        """
        Return a `RepoConfig` from the given YAML text.
        """
        yaml_txt = hprint.dedent(yaml_txt)
        file_name = os.path.join(self.get_scratch_space(), "yaml.txt")
        hio.to_file(file_name, yaml_txt)
        return hrecouti.RepoConfig.from_file(file_name)

    def _get_full_yaml(self) -> str:
        """
        Return a YAML text with all the optional keys.
        """
        yaml_txt = """
        aws_info:
          profile_by_environment:
            test: myprofile_test
            preprod:
            prod: myprofile_prod
        airflow_info:
          dags_dir:
            test: /test/dags
            EC2: /ec2/dags
            K8: /k8/dags
        s3_bucket_info:
          data_bucket_name:
            test: myorg-data-test
            preprod: myorg-data.preprod
            prod: myorg-data
        """
        return yaml_txt

    def test1(self) -> None:
        """
        Test that each accessor returns the value of its key, and that a
        profile set to empty is the default profile.
        """
        # Prepare inputs.
        repo_config = self._get_repo_config(self._get_full_yaml())
        # Run test.
        actual = [
            repo_config.get_aws_profile("test"),
            repo_config.get_aws_profile("preprod"),
            repo_config.get_aws_profile("prod"),
            repo_config.get_airflow_dags_dir("EC2"),
            repo_config.get_airflow_dags_dir("test"),
            repo_config.get_data_bucket_name("preprod"),
        ]
        # Check outputs.
        expected = [
            "myprofile_test",
            None,
            "myprofile_prod",
            "/ec2/dags",
            "/test/dags",
            "myorg-data.preprod",
        ]
        self.assert_equal(str(actual), str(expected))

    def test2(self) -> None:
        """
        Test that each accessor asserts with the key name when the key is
        missing, with no section at all.
        """
        # Prepare inputs.
        repo_config = self._get_repo_config("repo_info:\n  repo_name: helpers\n")
        # Run test.
        for call, key in [
            (
                lambda: repo_config.get_aws_profile("test"),
                "aws_info.profile_by_environment",
            ),
            (
                lambda: repo_config.get_airflow_dags_dir("EC2"),
                "airflow_info.dags_dir",
            ),
            (
                lambda: repo_config.get_data_bucket_name("test"),
                "s3_bucket_info.data_bucket_name",
            ),
        ]:
            with self.assertRaises(AssertionError) as cm:
                call()
            # Check outputs.
            self.assertIn(f"'{key}'", str(cm.exception))

    def test3(self) -> None:
        """
        Test that an environment missing from a map asserts with its name.
        """
        # Prepare inputs.
        repo_config = self._get_repo_config(self._get_full_yaml())
        # Run test.
        with self.assertRaises(AssertionError) as cm:
            repo_config.get_aws_profile("staging")
        # Check outputs.
        self.assertIn(
            "'aws_info.profile_by_environment.staging'", str(cm.exception)
        )
