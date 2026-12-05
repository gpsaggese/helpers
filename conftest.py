import logging
import pathlib
from typing import Any, Optional

import pytest

import helpers.hdbg as dbg

# import helpers.hllm as hllm
import helpers.hpytest as hpytest
import helpers.hunit_test as hut

# Hack to workaround pytest not happy with multiple redundant conftest.py
# (bug #34).
if not hasattr(hut, "_CONFTEST_ALREADY_PARSED"):
    # import helpers.hversion as hversi
    # hversi.check_version()

    # pylint: disable=protected-access
    hut._CONFTEST_ALREADY_PARSED = True

    # Store whether we are running unit test through pytest.
    # pylint: disable=line-too-long
    # From https://docs.pytest.org/en/latest/example/simple.html#detect-if-running-from-within-a-pytest-run
    def pytest_configure(config: Any) -> None:
        _ = config
        # pylint: disable=protected-access
        hut._CONFTEST_IN_PYTEST = True

    def pytest_unconfigure(config: Any) -> None:
        _ = config
        # pylint: disable=protected-access
        hut._CONFTEST_IN_PYTEST = False

    # Create a variable to store the object used by pytest to print independently
    # of the capture mode.
    # https://stackoverflow.com/questions/41794888
    import pytest

    @pytest.fixture(autouse=True)
    def populate_globals(capsys: Any) -> None:
        hut._GLOBAL_CAPSYS = capsys

    def pytest_sessionstart(session: Any) -> None:
        """
        Reset live repro script at the start of a pytest session.
        """
        # Reset exactly once, from the master process. Under `-n` (xdist),
        # each worker also runs its own sessionstart; only the master lacks
        # `workerinput`, so this avoids a worker wiping out lines a sibling
        # worker already appended.
        if not hasattr(session.config, "workerinput"):
            hpytest.reset_live_repro_script()

    def pytest_runtest_logreport(report: Any) -> None:
        """
        Append failed tests to the live repro script.
        """
        if report.failed:
            hpytest.append_failed_test_to_live_repro_script(report.nodeid)

    # Add custom options.
    def pytest_addoption(parser: Any) -> None:
        parser.addoption(
            "--update_outcomes",
            action="store_true",
            default=False,
            help="Update golden outcomes of test",
        )
        parser.addoption(
            "--update_llm_cache",
            action="store_true",
            default=False,
            help="Update LLM shared cache",
        )
        parser.addoption(
            "--incremental",
            action="store_true",
            default=False,
            help="Reuse and not clean up test artifacts",
        )
        parser.addoption(
            "--dbg_verbosity",
            dest="log_level",
            choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
            help="Set the logging level",
        )
        parser.addoption(
            "--dbg",
            action="store_true",
            help="Set the logging level to TRACE",
        )
        parser.addoption(
            "--image_version",
            action="store",
            help="Version of the image to test against",
        )
        parser.addoption(
            "--image_stage",
            action="store",
            help="Stage of the image to test against",
        )

    def pytest_collection_modifyitems(config: Any, items: Any) -> None:
        _ = items
        # import helpers.henv as henv

        _WARNING = "\033[33mWARNING\033[0m"
        # Skip expensive system signature during collection-only mode.
        # if not config.option.collectonly:
        #     try:
        #         print(henv.get_system_signature()[0])
        #     except Exception:
        #         print(f"\n{_WARNING}: Can't print system_signature")
        if config.getoption("--update_outcomes"):
            print(f"\n{_WARNING}: Updating test outcomes")
            hut.set_update_tests(True)
        if config.getoption("--update_llm_cache"):
            print(f"\n{_WARNING}: Updating LLM Cache")
            import helpers.hllm as hllm

            # TODO(gp): We can't enable this until we have openai package in
            # the dev container.
            hllm.set_update_llm_cache(True)
        if config.getoption("--incremental"):
            print(f"\n{_WARNING}: Using incremental test mode")
            hut.set_incremental_tests(True)
        # Set the verbosity level.
        level = logging.INFO
        if config.getoption("--dbg_verbosity", None) or config.getoption(
            "--dbg", None
        ):
            # The debug output is shown only when the capture is off, so the
            # debug options need `-s` on the pytest command line.
            if config.getoption("capture") != "no":
                raise pytest.UsageError(
                    "--dbg and --dbg_verbosity need -s: add -s to the pytest"
                    " command"
                )
            if config.getoption("--dbg_verbosity", None):
                level = config.getoption("--dbg_verbosity")
            elif config.getoption("--dbg", None):
                # Use 5 as fallback TRACE level.
                level = getattr(logging, "TRACE", 5)
            else:
                raise ValueError("Can't get here")
            print(f"\n{_WARNING}: Setting verbosity level to {level}")
        # TODO(gp): redirect also the stderr to file.
        dbg.init_logger(level, in_pytest=True, log_filename="tmp.pytest.log")
        # Force skipped tests to be executed when --runxfail is used.
        if config.getoption("--runxfail"):
            for item in items:
                # Remove `skip` mark applied to unittest.TestCase methods
                skip_mark = item.get_closest_marker("skip")
                if skip_mark:
                    # Remove the skip marker so pytest won't skip it
                    item.own_markers = [
                        mark
                        for mark in item.iter_markers()
                        if mark.name != "skip"
                    ]

    def pytest_ignore_collect(
        collection_path: pathlib.Path, config: Any
    ) -> Optional[bool]:
        """
        Skip runnable directories.

        We use the `runnable_dir` file as a marker to identify runnable directories.

        :param collection_path: path to analyze
        :param config: pytest config object
        :return: True if the path should be ignored
        """
        _ = config
        # Ref: https://docs.pytest.org/en/stable/_modules/_pytest/hookspec.html#pytest_ignore_collect
        # Return `True` to ignore this path for collection.
        # Return `None` to let other plugins ignore the path for collection.
        if (
            collection_path.is_dir()
            and (collection_path / "runnable_dir").exists()
        ):
            # Exclude this directory.
            return True
