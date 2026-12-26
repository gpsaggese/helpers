"""
Import as:

import helpers.repo_config_utils as hrecouti
"""

import logging
import os
from typing import Any, Dict, List, Optional, Union

_LOG = logging.getLogger(__name__)

# Simple YAML parser when `yaml` package is not available (e.g., when
# bootstrapping the system through thin environment).


def _parse_value(value_str: str) -> Any:
    """
    Parse a YAML value string.
    """
    value_str = value_str.strip()
    if value_str.lower() in ("true", "yes"):
        return True
    if value_str.lower() in ("false", "no"):
        return False
    if value_str.lower() in ("null", "none", "~"):
        return None
    try:
        if "." in value_str:
            return float(value_str)
        return int(value_str)
    except ValueError:
        return value_str


def _get_indent_level(line: str) -> int:
    """
    Get the indentation level of a line.
    """
    return len(line) - len(line.lstrip())


def _parse_yaml_lines(
    lines: List[str], start_idx: int = 0, parent_indent: int = -2
) -> tuple:
    """
    Recursively parse YAML lines into a dictionary.
    """
    result = {}
    current_list = None
    current_key = None
    i = start_idx

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped or stripped.startswith("#"):
            i += 1
            continue

        indent = _get_indent_level(line)

        if indent <= parent_indent:
            return result, i

        if stripped.startswith("- "):
            if current_list is None:
                current_list = []
                if current_key:
                    result[current_key] = current_list
            item_value = stripped[2:].strip()
            current_list.append(_parse_value(item_value))
            i += 1
        elif ":" in stripped:
            colon_idx = stripped.index(":")
            key = stripped[:colon_idx].strip()
            value_part = stripped[colon_idx + 1 :].strip()
            current_list = None
            current_key = key

            if value_part:
                result[key] = _parse_value(value_part)
            else:
                next_i = i + 1
                if next_i < len(lines):
                    next_indent = _get_indent_level(lines[next_i])
                    if next_indent > indent:
                        sub_dict, next_i = _parse_yaml_lines(
                            lines, next_i, indent
                        )
                        result[key] = sub_dict
                        i = next_i - 1
                    else:
                        result[key] = None
                else:
                    result[key] = None
            i += 1
        else:
            i += 1

    return result, len(lines)


def _read_yaml_file(file_path: str) -> Dict[str, Any]:
    """
    Read and parse a YAML file without external dependencies.

    Supports the basic YAML structure needed for repo_config.yaml:
    - Nested dictionaries (keys with : values)
    - Strings, numbers, booleans, None
    - Lists (items starting with -)

    :param file_path: path to the YAML file
    :return: parsed YAML as a dictionary
    """
    with open(file_path, "r") as f:
        lines = f.readlines()
    data, _ = _parse_yaml_lines(lines)
    return data


# Copied from hprint to avoid import cycles.
# TODO(gp): It should use *.
def indent(txt: str, num_spaces: int = 2) -> str:
    """
    Add `num_spaces` spaces before each line of the passed string.
    """
    spaces = " " * num_spaces
    txt_out = []
    for curr_line in txt.split("\n"):
        if curr_line.lstrip().rstrip() == "":
            # Do not prepend any space to a line with only white characters.
            txt_out.append("")
            continue
        txt_out.append(spaces + curr_line)
    res = "\n".join(txt_out)
    return res


# #############################################################################


def _find_config_file(file_name: str) -> str:
    """
    Find recursively the dir of config file.

    This function traverses the directory hierarchy upward from a
    specified starting path to find the directory that contains the
    config file.

    :param file_name: name of the file to find
    :return: path to the file
    """
    curr_dir = os.getcwd()
    while True:
        path = os.path.join(curr_dir, file_name)
        if os.path.exists(path):
            break
        parent = os.path.dirname(curr_dir)
        if parent == curr_dir:
            # We cannot use helpers since it creates circular import.
            raise FileNotFoundError(
                f"Could not find '{file_name}' in current directory or any parent directories"
            )
        curr_dir = parent
    return path


def _get_env_var(
    env_name: str,
    as_bool: bool = False,
    default_value: Any = None,
    abort_on_missing: bool = True,
) -> Union[str, bool]:
    """
    Get an environment variable by name.

    :param env_name: name of the env var
    :param as_bool: convert the value into a Boolean
    :param default_value: the default value to use in case it's not
        defined
    :param abort_on_missing: if the env var is not defined aborts,
        otherwise use the default value
    :return: value of env var
    """
    if env_name not in os.environ:
        if abort_on_missing:
            assert 0, f"Can't find env var '{env_name}' in '{os.environ!s}'"
        else:
            return default_value
    value = os.environ[env_name]
    if as_bool:
        # Convert the value into a boolean.
        if value in ("0", "", "None", "False"):
            value = False
        else:
            value = True
    return value


# #############################################################################
# RepoConfig
# #############################################################################


class RepoConfig:
    def __init__(self, data: Dict[str, Any]) -> None:
        """
        Set the data to be used by the module.
        """
        self._data = data

    def set_repo_config_data(self, data: Dict[str, Any]) -> None:
        self._data = data

    @classmethod
    def from_file(cls, file_name: Optional[str] = None) -> "RepoConfig":
        """
        Return the text of the code stored in `repo_config.yaml`.
        """
        if file_name is None:
            file_name = RepoConfig._get_repo_config_file()
        assert os.path.exists(file_name), f"File '{file_name}' doesn't exist"
        _LOG.debug("Reading file_name='%s'", file_name)
        try:
            try:
                import yaml

                with open(file_name, "r") as f:
                    data = yaml.safe_load(f)
            except ImportError:
                data = _read_yaml_file(file_name)
            assert isinstance(data, dict), (
                "data=\n%s\nis not a dict but %s",
                str(data),
                type(data),
            )
        except Exception as e:
            raise ValueError(f"Error reading YAML file {file_name}: {e}") from e
        return cls(data)

    # TODO(gp): -> __str__?
    def config_func_to_str(self) -> str:
        """
        Return the string representation of the config function.
        """
        ret: List[str] = []
        ret.append(f"get_host_name='{self.get_host_name()}'")
        if self.has_html_bucket():
            ret.append(
                f"get_html_dir_to_url_mapping='{self.get_html_dir_to_url_mapping()}'"
            )
        ret.append(f"get_invalid_words='{self.get_invalid_words()}'")
        ret.append(
            f"get_docker_base_image_name='{self.get_docker_base_image_name()}'"
        )
        ret.append(f"get_release_team='{self.get_release_team()}'")
        txt = "\n".join(ret)
        return txt

    # repo_info

    # TODO(gp): -> get_repo_name
    def get_name(self) -> str:
        """
        Return the name of the repo, e.g., in `//amp`.
        """
        value = self._data["repo_info"]["repo_name"]
        return f"//{value}"

    def get_github_repo_account(self) -> str:
        """
        Return the account name of the repo on GitHub, e.g., `myorg`,
        `gpsaggese`.
        """
        value = self._data["repo_info"]["github_repo_account"]
        return value

    def get_repo_short_name(self) -> str:
        """
        Return the short name of the repo, e.g., `amp`.
        """
        value = self._data["repo_info"]["repo_name"]
        return value

    def get_repo_full_name(self) -> str:
        """
        Return the full name of the repo, e.g., `myorg/amp`,
        `gpsaggese/notes`.
        """
        github_repo_account = self._data["repo_info"]["github_repo_account"]
        repo_name = self._data["repo_info"]["repo_name"]
        value = f"{github_repo_account}/{repo_name}"
        return value

    def get_repo_full_name_with_hostname(self) -> str:
        """
        Return the full name of the repo, e.g., `github.com/myorg/amp`.
        """
        repo_full_name = self.get_repo_full_name()
        host_name = self.get_host_name()
        value = f"{host_name}/{repo_full_name}"
        return value

    # TODO(gp): We should replace this with `get_full_repo_name()`, since
    # the mapping is not needed.
    def get_repo_map(self) -> Dict[str, str]:
        """
        Return a mapping of short repo name -> long repo name.

        E.g.,
        ```
        {"amp": "myorg/amp"}
        {"helpers": "gpsaggese/helpers"}
        ```
        """
        repo_name = self._data["repo_info"]["repo_name"]
        github_repo_account = self._data["repo_info"]["github_repo_account"]
        repo_map = {repo_name: f"{github_repo_account}/{repo_name}"}
        return repo_map

    # TODO(gp): -> get_github_host_name
    def get_host_name(self) -> str:
        """
        Return the host name of the repo, e.g., `github.com`.
        """
        value = self._data["repo_info"]["github_host_name"]
        return value

    def get_invalid_words(self) -> List[str]:
        """
        Return a list of words that are considered invalid in the repo.
        """
        values = self._data["repo_info"]["invalid_words"]
        if values is None:
            invalid_words = []
        else:
            invalid_words = values.split(",")
        return invalid_words

    def get_issue_prefix(self) -> str:
        """
        Return the prefix for the issue, e.g., `CmampTask`, `HelpersTask`.
        """
        value = self._data["repo_info"]["issue_prefix"]
        return value

    # docker_info

    def get_docker_base_image_name(self) -> str:
        """
        Return a base name for docker image.

        E.g., `helpers`.
        """
        value = self._data["docker_info"]["docker_image_name"]
        return value

    def get_release_team(self) -> str:
        """
        Return the release team name for docker image.

        E.g., `dev_system`.
        """
        value = self._data["docker_info"].get("release_team")
        return value

    # s3_bucket_info

    def get_unit_test_bucket_path(self) -> str:
        """
        Return the path to the unit test bucket.
        """
        value = self._get_s3_bucket_info_value("unit_test_bucket_name")
        return value

    def get_html_bucket_path(self) -> str:
        """
        Return the path to the bucket where published HTMLs are stored.
        """
        value = self._get_s3_bucket_info_value("html_bucket_name")
        return value

    def get_html_bucket_path_v2(self) -> str:
        """
        Return the path to the bucket with published HTMLs.

        "v2" version allows for the published HTMLs to be browsed.
        """
        html_bucket = self.get_html_bucket_path()
        html_bucket_path = os.path.join(html_bucket, "v2")
        return html_bucket_path

    def get_html_ip(self) -> str:
        """
        Return the IP of the bucket where published HTMLs are stored.
        """
        value = self._get_s3_bucket_info_value("html_ip")
        return value

    def get_html_ip_v2(self) -> str:
        """
        Return the IP of the bucket with published HTMLs.

        "v2" version allows for the published HTMLs to be browsed.
        """
        ip = self.get_html_ip()
        ip_v2 = f"{ip}/v2"
        return ip_v2

    def get_html_dir_to_url_mapping(self) -> Dict[str, str]:
        """
        Return a mapping between directories mapped on URLs.

        This is used when we have web servers serving files from
        specific directories.
        """
        dir_to_url = {
            self.get_html_bucket_path(): self.get_html_ip(),
            self.get_html_bucket_path_v2(): self.get_html_ip_v2(),
        }
        return dir_to_url

    def has_html_bucket(self) -> bool:
        """
        Return whether the repo publishes HTMLs on an S3 bucket.

        A repo with no `s3_bucket_info.html_bucket_name` in `repo_config.yaml`
        publishes no HTML.
        """
        s3_bucket_info = self._data.get("s3_bucket_info") or {}
        has_bucket = bool(s3_bucket_info.get("html_bucket_name"))
        return has_bucket

    def get_shared_configs_bucket_name(self, environment: str) -> str:
        """
        Return the name of the shared configs bucket.

        :return: the bucket name, or `None` if the repo has no bucket for the
            environment
        """
        s3_bucket_info = self._data.get("s3_bucket_info") or {}
        if "shared_configs_bucket_name" not in s3_bucket_info:
            return None
        value: Dict[str, str] = s3_bucket_info["shared_configs_bucket_name"]
        bucket_name = value.get(environment, None)
        return bucket_name

    def _get_s3_bucket_info_value(self, key: str) -> str:
        """
        Return a value of the `s3_bucket_info` section of `repo_config.yaml`.

        The section is optional for the repo: a task that needs a bucket fails
        here with the name of the missing key.

        :param key: the key of the section (e.g., `html_bucket_name`)
        :return: the value of the key
        """
        s3_bucket_info = self._data.get("s3_bucket_info") or {}
        # We can't use `hdbg` since it creates a circular import.
        assert s3_bucket_info.get(key), (
            f"Can't find 's3_bucket_info.{key}' in repo_config.yaml"
        )
        value: str = s3_bucket_info[key]
        return value

    # aws_info, airflow_info, and the data bucket of s3_bucket_info.

    def get_aws_profile(self, environment: str) -> Optional[str]:
        """
        Return the AWS profile of an environment.

        :param environment: the environment (e.g., `test`, `preprod`, `prod`)
        :return: the profile, or `None` for the default profile of the user
        """
        profile_by_environment = self._get_optional_map(
            "aws_info", "profile_by_environment"
        )
        assert environment in profile_by_environment, (
            f"Can't find 'aws_info.profile_by_environment.{environment}' in "
            "repo_config.yaml"
        )
        profile: Optional[str] = profile_by_environment[environment]
        return profile

    def get_airflow_dags_dir(self, name: str) -> str:
        """
        Return the Airflow DAGs dir of a platform or of a test release.

        :param name: the platform (`EC2`, `K8`) or `test`
        :return: the dir of the DAGs on the Airflow host
        """
        dags_dir = self._get_optional_map("airflow_info", "dags_dir")
        assert name in dags_dir, (
            f"Can't find 'airflow_info.dags_dir.{name}' in repo_config.yaml"
        )
        value: str = dags_dir[name]
        return value

    def get_data_bucket_name(self, stage: str) -> str:
        """
        Return the name of the data bucket of a stage.

        :param stage: the stage (e.g., `test`, `preprod`, `prod`)
        :return: the bucket name, without the `s3://` prefix
        """
        data_bucket_name = self._get_optional_map(
            "s3_bucket_info", "data_bucket_name"
        )
        assert stage in data_bucket_name, (
            f"Can't find 's3_bucket_info.data_bucket_name.{stage}' in "
            "repo_config.yaml"
        )
        value: str = data_bucket_name[stage]
        return value

    def _get_optional_map(self, section: str, key: str) -> Dict[str, Any]:
        """
        Return a map of an optional section of `repo_config.yaml`.

        :param section: the section (e.g., `aws_info`)
        :param key: the key of the map in the section
        :return: the map
        """
        value = (self._data.get(section) or {}).get(key)
        # We can't use `hdbg` since it creates a circular import.
        assert value, f"Can't find '{section}.{key}' in repo_config.yaml"
        return value

    def get_dir_suffix(self) -> str:
        """
        Return the suffix of the dev_scripts_{dir_suffix} dir for the repo.

        E.g., `helpers` for `dev_scripts_helpers` in //helpers repo.
        """
        value = self._data["runnable_dir_info"]["dir_suffix"]
        return value

    def use_helpers_as_nested_module(self) -> bool:
        """
        Return whether the helpers repo is used as a nested module.
        """
        value = bool(
            self._data["runnable_dir_info"]["use_helpers_as_nested_module"]
        )
        return value

    def get_container_registries(self) -> List[str]:
        """
        Return the names of the container registries of the repo.

        E.g., `["ghcr"]` for `container_registry_info: {ghcr: ghcr.io/gpsaggese}`.

        :return: the registry names, in the order of `repo_config.yaml`
        """
        registry_info = self._get_container_registry_info()
        registries = list(registry_info.keys())
        return registries

    def get_default_container_registry(self) -> str:
        """
        Return the name of the registry to pull from and to build on.

        It is the first registry of `container_registry_info`.

        :return: the registry name (e.g., `ghcr`)
        """
        registries = self.get_container_registries()
        registry = registries[0]
        return registry

    def get_container_registry_url(self, registry: str) -> str:
        """
        Return the URL of a container registry.

        :param registry: the name of the container registry (e.g., `ghcr`)
        :return: the URL of the container registry (e.g., `ghcr.io/gpsaggese`)
        """
        registry_info = self._get_container_registry_info()
        # We can't use `hdbg` since it creates a circular import.
        assert registry in registry_info, (
            f"Can't find 'container_registry_info.{registry}' in "
            f"repo_config.yaml: the registries are {list(registry_info.keys())}"
        )
        url: str = registry_info[registry]
        return url

    def _get_container_registry_info(self) -> Dict[str, str]:
        """
        Return the `container_registry_info` section of `repo_config.yaml`.

        :return: the map from registry name to registry URL
        """
        registry_info: Dict[str, str] = self._data.get(
            "container_registry_info", {}
        )
        assert registry_info, (
            "Can't find a non-empty 'container_registry_info' in repo_config.yaml"
        )
        return registry_info

    # Utils.

    @staticmethod
    def _get_repo_config_file() -> str:
        """
        Return the absolute path to `repo_config.yml` that should be used.

        The `repo_config.yml` is determined based on an overriding env var or
        based on the root of the Git path.
        """
        env_var = "HELPERS_REPO_CONFIG_PATH"
        file_path = _get_env_var(env_var, abort_on_missing=False)
        if file_path:
            _LOG.warning(
                "Using value '%s' for %s from env var", file_path, env_var
            )
        else:
            # client_root = _find_git_root()
            # We cannot use git root here because the config file doesn't always
            # reside in the root of the repo (e.g., it can be in subdir such as
            # //cmamp/infra for runnable dir).
            file_path = _find_config_file("repo_config.yaml")
            file_path = os.path.abspath(file_path)
            _LOG.debug("Reading file_name='%s'", file_path)
        # Check if path exists.
        # We can't use helpers since it creates circular import.
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File '{file_path}' doesn't exist")
        return file_path


_REPO_CONFIG = None


def get_repo_config() -> RepoConfig:
    """
    Return the repo config object.
    """
    global _REPO_CONFIG
    if _REPO_CONFIG is None:
        _REPO_CONFIG = RepoConfig.from_file()
    return _REPO_CONFIG
