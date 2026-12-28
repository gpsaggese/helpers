import logging
import os
import shutil
import subprocess
import sys
import unittest.mock as umock
from typing import Dict

import pytest

import helpers.hio as hio
import helpers.hprint as hprint
import helpers.hserver as hserver
import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest

import dev_scripts_helpers.git.git_hooks.install_hooks as dsgghinho
import dev_scripts_helpers.git.git_hooks.utils as dsgghout  # pylint: disable=no-name-in-module

_LOG = logging.getLogger(__name__)


@pytest.mark.skipif(
    hserver.is_inside_ci(), reason="CI is not set up for committing code in GH"
)
class Test_git_hooks_utils1(hunitest.TestCase):
    def test_check_master1(self) -> None:
        abort_on_error = False
        dsgghout.check_master(abort_on_error)

    @pytest.mark.skipif(
        hserver.is_inside_docker(),
        reason="There are no Git credentials inside Docker",
    )
    def test_check_author1(self) -> None:
        abort_on_error = False
        dsgghout.check_author(abort_on_error)

    def test_check_file_size1(self) -> None:
        abort_on_error = False
        dsgghout.check_file_size(abort_on_error)

    def test_check_file_size2(self) -> None:
        """
        Test `check_file_size()` passes on a large `uv.lock`.
        """
        # Prepare inputs.
        abort_on_error = True
        file_name = os.path.join(self.get_scratch_space(), "uv.lock")
        hio.to_file(file_name, "x" * 600 * 1024)
        # Run test.
        dsgghout.check_file_size(abort_on_error, file_list=[file_name])

    def test_check_file_size3(self) -> None:
        """
        Test `check_file_size()` aborts on a large file that is not exempt.
        """
        # Prepare inputs.
        abort_on_error = True
        file_name = os.path.join(self.get_scratch_space(), "data.txt")
        hio.to_file(file_name, "x" * 600 * 1024)
        # Run test and check output.
        with self.assertRaises(SystemExit):
            dsgghout.check_file_size(abort_on_error, file_list=[file_name])

    def test_is_tmp_log_file1(self) -> None:
        """
        Test `_is_tmp_log_file()` on matching and non-matching file names.
        """
        # Prepare inputs and run test and check outputs.
        tmp_log_files = [
            "tmp.pytest.log",
            "tmp.log",
            "dir/tmp.build.log",
            # A plain `*.log` file (not prefixed with `tmp.`) also matches.
            "foo.log",
            "debug.log",
            # A `tmp.*` file without a `.log` extension also matches.
            "tmp.precommit_output.txt",
            "tmp.pytest.txt",
            "dir/tmp.cache.json",
        ]
        for file_name in tmp_log_files:
            self.assertTrue(dsgghout._is_tmp_log_file(file_name))
        other_files = ["log.tmp", "foo.py", "dir/data.csv"]
        for file_name in other_files:
            self.assertFalse(dsgghout._is_tmp_log_file(file_name))

    def test_check_tmp_log_files1(self) -> None:
        """
        Test `check_tmp_log_files()` passes when a `tmp.*.log` file is only
        deleted.
        """
        # Prepare inputs.
        abort_on_error = True
        file_statuses = [("D", "tmp.pytest.log"), ("M", "foo.py")]
        # Run test.
        dsgghout.check_tmp_log_files(abort_on_error, file_statuses)

    def test_check_tmp_log_files2(self) -> None:
        """
        Test `check_tmp_log_files()` aborts when a `tmp.*.log` file is added.
        """
        # Prepare inputs.
        abort_on_error = True
        file_statuses = [("A", "tmp.pytest.log")]
        # Run test and check output.
        with self.assertRaises(SystemExit):
            dsgghout.check_tmp_log_files(abort_on_error, file_statuses)

    def test_check_tmp_log_files3(self) -> None:
        """
        Test `check_tmp_log_files()` aborts when a `tmp.*.log` file is
        modified.
        """
        # Prepare inputs.
        abort_on_error = True
        file_statuses = [("M", "tmp.pytest.log")]
        # Run test and check output.
        with self.assertRaises(SystemExit):
            dsgghout.check_tmp_log_files(abort_on_error, file_statuses)

    def test_check_tmp_log_files4(self) -> None:
        """
        Test `check_tmp_log_files()` aborts when a plain `.log` file (not
        prefixed with `tmp.`) is added.
        """
        # Prepare inputs.
        abort_on_error = True
        file_statuses = [("A", "debug.log")]
        # Run test and check output.
        with self.assertRaises(SystemExit):
            dsgghout.check_tmp_log_files(abort_on_error, file_statuses)

    def test_check_tmp_log_files5(self) -> None:
        """
        Test `check_tmp_log_files()` aborts when a `tmp.*` file without a
        `.log` extension is added.
        """
        # Prepare inputs.
        abort_on_error = True
        file_statuses = [("A", "tmp.cache.json")]
        # Run test and check output.
        with self.assertRaises(SystemExit):
            dsgghout.check_tmp_log_files(abort_on_error, file_statuses)

    @pytest.mark.skipif(
        not hsystem.check_exec("ruff"), reason="`ruff` is not installed"
    )
    def test_check_ruff_format1(self) -> None:
        """
        Test `check_ruff_format()` reformats a badly formatted file without
        aborting.
        """
        # Prepare inputs.
        scratch_dir = self.get_scratch_space()
        file_name = os.path.join(scratch_dir, "bad_format.py")
        hio.to_file(file_name, "x=1\n")
        abort_on_error = True
        # Run test.
        dsgghout.check_ruff_format(abort_on_error, [file_name])
        # Check outputs.
        actual = hio.from_file(file_name)
        self.assertIn("x = 1", actual)

    @pytest.mark.skipif(
        not hsystem.check_exec("ruff"), reason="`ruff` is not installed"
    )
    def test_check_ruff_format2(self) -> None:
        """
        Test `check_ruff_format()` passes for an already well-formatted
        file.
        """
        # Prepare inputs.
        scratch_dir = self.get_scratch_space()
        file_name = os.path.join(scratch_dir, "good_format.py")
        hio.to_file(file_name, "x = 1\n")
        abort_on_error = True
        # Run test and check output.
        dsgghout.check_ruff_format(abort_on_error, [file_name])

    def test_caesar1(self) -> None:
        txt = """
        1 2 3 4 5 6 7 8 9 0
        This pangram contains four As, one B, two Cs, one D, thirty Es, six Fs, five
        Gs, seven Hs, eleven Is, one J, one K, two Ls, two Ms, eighteen Ns, fifteen
        Os, two Ps, one Q, five Rs, twenty-seven Ss, eighteen Ts, two Us, seven Vs,
        eight Ws, two Xs, three Ys, & one Z.
        """
        txt = hprint.dedent(txt)
        step = 3
        transformed_txt = dsgghout.caesar(txt, step)
        txt2 = dsgghout.caesar(transformed_txt, -step)
        self.assert_equal(txt, txt2)

    def test_regex1(self) -> None:
        words = "ln Ln LN lnpk LNPK sptl sltvuhkl slt jyfwav"
        for word in words.split():
            self._helper(word, False, True)
            self._helper("# " + word, False, True)
            self._helper(" " + word, False, True)
            self._helper(word + " ", False, True)
            self._helper(word + "a", False, False)
            self._helper(word + "_hello", False, True)
            self._helper("is_" + word, False, True)

    def test_regex2(self) -> None:
        decaesarify = False
        self._helper("Olssv LN", decaesarify, True)
        self._helper("LN go", decaesarify, True)
        self._helper("LN_o", decaesarify, True)
        self._helper("_LN", decaesarify, True)
        self._helper("is_LN go", decaesarify, True)
        self._helper("Olssv_TLN", decaesarify, False)
        self._helper("Olssv_LN_Hello", decaesarify, True)
        self._helper("Olssv_LNHello", decaesarify, False)
        self._helper("LNPK", decaesarify, True)
        self._helper("This is LNPK or is not", decaesarify, True)
        self._helper("This is _LNPK or is not", decaesarify, True)
        self._helper("LNPKhello", decaesarify, False)

    def test_regex3(self) -> None:
        # We can't have any found word, otherwise the pre-commit check will
        # trigger.
        decaesarify = True
        self._helper("Ego", decaesarify, False)
        self._helper("_eggo", decaesarify, False)
        self._helper("NOTIFY_JUPYTER_TOKEN", decaesarify, False)

    def test_check_words_in_text1(self) -> None:
        txt = """
        Olssv LN
        Olssv_TLN
        Olssv_LN_Hello
        Olssv LN
        """
        txt = hprint.dedent(txt)
        file_name = "foobar.txt"
        lines = txt.split("\n")
        actual = "\n".join(
            dsgghout._check_words_in_text(file_name, lines, decaesarify=False)
        )
        # Check.
        expected = r"""
        foobar.txt:1: Found 'SU'
        foobar.txt:3: Found 'SU'
        foobar.txt:4: Found 'SU'"""
        expected = hprint.dedent(expected)
        self.assert_equal(actual, expected)

    def test_find_ruff1(self) -> None:
        """
        Test `_find_ruff()` picks the `ruff` next to `sys.executable`.
        """
        # Prepare inputs.
        bin_dir = os.path.join(self.get_scratch_space(), "bin")
        ruff_path = os.path.join(bin_dir, "ruff")
        hio.to_file(ruff_path, "#!/bin/sh\n")
        os.chmod(ruff_path, 0o755)
        python_path = os.path.join(bin_dir, "python")
        # Run test.
        with umock.patch.object(sys, "executable", python_path):
            actual = dsgghout._find_ruff()
        # Check outputs.
        self.assertEqual(actual, ruff_path)

    def test_check_ruff_format3(self) -> None:
        """
        Test `check_ruff_format()` fails when no `ruff` is reachable.
        """
        # Prepare inputs.
        scratch_dir = self.get_scratch_space()
        python_path = os.path.join(scratch_dir, "no_venv", "python")
        file_name = os.path.join(scratch_dir, "good_format.py")
        hio.to_file(file_name, "x = 1\n")
        abort_on_error = True
        # Run test and check output.
        with (
            umock.patch.object(sys, "executable", python_path),
            umock.patch.dict(os.environ, {"PATH": scratch_dir}),
        ):
            self.assertIsNone(dsgghout._find_ruff())
            with self.assertRaises(SystemExit):
                dsgghout.check_ruff_format(abort_on_error, [file_name])

    def _helper(self, txt: str, decaesarify: bool, expected: bool) -> None:
        _LOG.debug(hprint.to_str("txt decaesarify expected"))
        regex = dsgghout._get_regex(decaesarify)
        m = regex.search(txt)
        _LOG.debug("  -> m=%s", bool(m))
        if m:
            val = m.group(1)
            _LOG.debug("  -> val=%s", val)
        self.assertEqual(bool(m), expected)


# #############################################################################
# Test_check_ruff_format1
# #############################################################################


class Test_check_ruff_format1(hunitest.TestCase):
    """
    Test `check_ruff_format()` on the files picked up by a commit.
    """

    def helper(self, is_merge: bool, expected: str) -> None:
        """
        Run `check_ruff_format()` in a repo with a badly formatted staged file.

        :param is_merge: if True, the file is staged by a merge in progress,
            otherwise by `git add`
        :param expected: expected content of the file after the check
        """
        # Prepare inputs.
        repo_dir = os.path.join(self.get_scratch_space(), "repo")
        hio.create_dir(repo_dir, incremental=False)
        file_name = os.path.join(repo_dir, "bad_format.py")
        # Isolate `git` from the identity, signing, and hooks of the user.
        git = (
            f"git -C {repo_dir} -c user.name=test"
            " -c user.email=test@example.com -c commit.gpgsign=false"
            f" -c core.hooksPath={os.devnull}"
        )
        hsystem.system(f"{git} init -q")
        hsystem.system(f"{git} commit -q --allow-empty -m init")
        if is_merge:
            hsystem.system(f"{git} checkout -q -b other")
        hio.to_file(file_name, "x=1\n")
        hsystem.system(f"{git} add bad_format.py")
        if is_merge:
            hsystem.system(f"{git} commit -q -m add_file")
            hsystem.system(f"{git} checkout -q -")
            hsystem.system(f"{git} merge -q --no-ff --no-commit other")
        abort_on_error = True
        # Run test.
        with hsystem.cd(repo_dir):
            dsgghout.check_ruff_format(abort_on_error)
        # Check outputs.
        actual = hio.from_file(file_name)
        self.assertEqual(actual, expected)

    def test1(self) -> None:
        """
        Test that a file staged by a merge is not rewritten.
        """
        # Prepare inputs.
        is_merge = True
        # Prepare outputs.
        expected = "x=1\n"
        # Run test and check outputs.
        self.helper(is_merge, expected)

    @pytest.mark.skipif(
        not hsystem.check_exec("ruff"), reason="`ruff` is not installed"
    )
    def test2(self) -> None:
        """
        Test that a file staged for a normal commit is reformatted.
        """
        # Prepare inputs.
        is_merge = False
        # Prepare outputs.
        expected = "x = 1\n"
        # Run test and check outputs.
        self.helper(is_merge, expected)


# #############################################################################
# Test_install_hook1
# #############################################################################


# A stub hook that records that `git commit` ran it.
_STUB_HOOK = """#!/bin/sh
touch "$(git rev-parse --show-toplevel)/hook_ran.txt"
"""
_HOOK_SUBPATH = "dev_scripts_helpers/git/git_hooks/pre-commit.py"


class Test_install_hook1(hunitest.TestCase):
    """
    Test that the hook links are relative and survive a move of the repo.
    """

    def test1(self) -> None:
        """
        Test a hook installed in `.git/hooks` of a repo.
        """
        # Prepare inputs.
        scratch_dir = self.get_scratch_space()
        repo_dir = os.path.join(scratch_dir, "src", "repo")
        self._create_repo_with_stub_hook(repo_dir)
        hooks_dir = self._get_hooks_dir(repo_dir)
        # Run test.
        target_file = os.path.join(hooks_dir, "pre-commit")
        dsgghinho._install_hook(
            os.path.join(repo_dir, _HOOK_SUBPATH), target_file
        )
        # Check outputs.
        actual = os.readlink(target_file)
        expected = "../../" + _HOOK_SUBPATH
        self.assertEqual(actual, expected)
        # Move the repo and check that `git commit` still runs the hook.
        moved_dir = os.path.join(scratch_dir, "moved", "repo")
        self._move_and_check_commit_runs_hook(repo_dir, moved_dir, moved_dir)

    def test2(self) -> None:
        """
        Test a hook installed in `.git/modules/helpers_root/hooks` of a repo
        that includes `helpers_root` as a submodule.
        """
        # Prepare inputs.
        scratch_dir = self.get_scratch_space()
        helpers_dir = os.path.join(scratch_dir, "src", "helpers")
        self._create_repo_with_stub_hook(helpers_dir)
        outer_dir = os.path.join(scratch_dir, "src", "outer")
        os.makedirs(outer_dir)
        self._git(outer_dir, "init -q")
        self._git(
            outer_dir,
            f"-c protocol.file.allow=always submodule add -q {helpers_dir}"
            " helpers_root",
        )
        self._git(outer_dir, "commit -q -m add_submodule")
        submodule_dir = os.path.join(outer_dir, "helpers_root")
        hooks_dir = self._get_hooks_dir(submodule_dir)
        # Run test.
        target_file = os.path.join(hooks_dir, "pre-commit")
        dsgghinho._install_hook(
            os.path.join(submodule_dir, _HOOK_SUBPATH), target_file
        )
        # Check outputs.
        self.assertTrue(
            os.path.realpath(hooks_dir).endswith(
                ".git/modules/helpers_root/hooks"
            )
        )
        actual = os.readlink(target_file)
        expected = "../../../../helpers_root/" + _HOOK_SUBPATH
        self.assertEqual(actual, expected)
        # Move the outer repo and check that a commit in the submodule still
        # runs the hook.
        moved_dir = os.path.join(scratch_dir, "moved", "outer")
        self._move_and_check_commit_runs_hook(
            outer_dir, moved_dir, os.path.join(moved_dir, "helpers_root")
        )

    def _get_env(self) -> Dict[str, str]:
        """
        Get an env that isolates `git` from the user's and system configs.
        """
        env = dict(os.environ)
        env["HOME"] = self.get_scratch_space()
        env["GIT_CONFIG_NOSYSTEM"] = "1"
        env["GIT_CONFIG_GLOBAL"] = os.devnull
        env["GIT_AUTHOR_NAME"] = "test"
        env["GIT_AUTHOR_EMAIL"] = "test@example.com"
        env["GIT_COMMITTER_NAME"] = "test"
        env["GIT_COMMITTER_EMAIL"] = "test@example.com"
        return env

    def _git(self, repo_dir: str, args: str) -> str:
        """
        Run `git <args>` in `repo_dir` and return its stdout.
        """
        result = subprocess.run(
            f"git {args}",
            shell=True,
            cwd=repo_dir,
            env=self._get_env(),
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()

    def _create_repo_with_stub_hook(self, repo_dir: str) -> None:
        """
        Create a Git repo with a committed stub `pre-commit.py`.
        """
        os.makedirs(repo_dir)
        self._git(repo_dir, "init -q")
        hook_file = os.path.join(repo_dir, _HOOK_SUBPATH)
        hio.to_file(hook_file, _STUB_HOOK)
        self._git(repo_dir, "add .")
        self._git(repo_dir, "commit -q --no-verify -m add_hook")

    def _get_hooks_dir(self, repo_dir: str) -> str:
        """
        Get the absolute path of the hooks dir of a repo.
        """
        hooks_dir = self._git(repo_dir, "rev-parse --git-path hooks")
        hooks_dir = os.path.join(repo_dir, hooks_dir)
        os.makedirs(hooks_dir, exist_ok=True)
        return hooks_dir

    def _move_and_check_commit_runs_hook(
        self, src_dir: str, dst_dir: str, commit_dir: str
    ) -> None:
        """
        Move `src_dir` to `dst_dir`, commit in `commit_dir`, and check that the
        hook ran.
        """
        os.makedirs(os.path.dirname(dst_dir))
        shutil.move(src_dir, dst_dir)
        self._git(commit_dir, "commit -q --allow-empty -m after_move")
        marker_file = os.path.join(commit_dir, "hook_ran.txt")
        self.assertTrue(os.path.exists(marker_file))
