"""
Check the design invariants `I6` and `I9` of `helpers`.

See `docs/tools/helpers/all.design_invariants.explanation.md`.
"""

import ast
import glob
import os
import subprocess
import sys
from typing import Dict, List, Optional, Set

import helpers.hgit as hgit
import helpers.hio as hio
import helpers.hprint as hprint
import helpers.hunit_test as hunitest

# Low-level modules of `I9`: they import, at the top level, only the standard
# library and each other.
# Adding a module to this set is a reviewed change of `I9`.
_LOW_LEVEL_MODULES = {
    "hclipboard",
    "hdbg",
    "hintrospection",
    "hio",
    "hlogging",
    "hprint",
    "hserver",
    "hsystem",
    "hwarnings",
}

# Optional packages of `I6`: importing a general module must not need them.
# A new optional dependency must be added to this list.
_OPTIONAL_PACKAGES = [
    "boto3",
    "botocore",
    "moto",
    "openai",
    "psycopg2",
    "s3fs",
]

# General modules of `I6` (I/O, strings, system, data).
_GENERAL_MODULES = [
    "hcache_simple",
    "hcsv",
    "hdataframe",
    "hdbg",
    "henv",
    "hgit",
    "hio",
    "hpandas",
    "hpickle",
    "hprint",
    "hserver",
    "hstring",
    "hsystem",
    "hunit_test",
]


def _get_module_level_statements(body: List[ast.stmt]) -> List[ast.stmt]:
    """
    Get the statements that run at import time.

    Recurse into the `if` and `try` blocks at the module level, except
    `if TYPE_CHECKING:`, and skip the bodies of functions and classes, whose
    imports are lazy.

    :param body: statements of a module
    :return: statements that run when the module is imported
    """
    statements: List[ast.stmt] = []
    for node in body:
        if isinstance(node, ast.If):
            is_type_checking = (
                isinstance(node.test, ast.Name)
                and node.test.id == "TYPE_CHECKING"
            ) or (
                isinstance(node.test, ast.Attribute)
                and node.test.attr == "TYPE_CHECKING"
            )
            if not is_type_checking:
                statements.extend(_get_module_level_statements(node.body))
                statements.extend(_get_module_level_statements(node.orelse))
        elif isinstance(node, ast.Try):
            statements.extend(_get_module_level_statements(node.body))
            for handler in node.handlers:
                statements.extend(_get_module_level_statements(handler.body))
            statements.extend(_get_module_level_statements(node.orelse))
            statements.extend(_get_module_level_statements(node.finalbody))
        else:
            statements.append(node)
    return statements


def _get_helpers_imports(file_path: str) -> Set[str]:
    """
    Get the `helpers` modules that a file imports at the module level.

    E.g., `import helpers.hdbg as hdbg` and `from helpers.hio import to_file`
    give `{"hdbg", "hio"}`.

    :param file_path: path to a Python file
    :return: names of the imported modules of `helpers`, without the
        `helpers.` prefix
    """
    code = hio.from_file(file_path)
    tree = ast.parse(code)
    imports: Set[str] = set()
    for node in _get_module_level_statements(tree.body):
        if isinstance(node, ast.Import):
            for alias in node.names:
                chunks = alias.name.split(".")
                if len(chunks) > 1 and chunks[0] == "helpers":
                    imports.add(chunks[1])
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            module = node.module or ""
            chunks = module.split(".")
            if module == "helpers":
                # E.g., `from helpers import hdbg`.
                imports.update(alias.name for alias in node.names)
            elif len(chunks) > 1 and chunks[0] == "helpers":
                imports.add(chunks[1])
    return imports


def _find_cycle(graph: Dict[str, Set[str]]) -> Optional[List[str]]:
    """
    Find a cycle in a directed graph with a depth-first search.

    :param graph: node -> nodes it points to
    :return: the first cycle found, e.g., `["a", "b", "a"]`, or None if the
        graph has no cycle
    """
    # Nodes on the current path, in order.
    path: List[str] = []
    on_path: Set[str] = set()
    done: Set[str] = set()
    cycle: Optional[List[str]] = None

    def _visit(node: str) -> bool:
        nonlocal cycle
        path.append(node)
        on_path.add(node)
        for next_node in sorted(graph.get(node, set())):
            if next_node in on_path:
                # Close the cycle from the first occurrence of `next_node`.
                cycle = path[path.index(next_node) :] + [next_node]
                return True
            if next_node not in done and _visit(next_node):
                return True
        path.pop()
        on_path.remove(node)
        done.add(node)
        return False

    for node in sorted(graph):
        if node not in done and _visit(node):
            break
    return cycle


def _get_helpers_import_graph() -> Dict[str, Set[str]]:
    """
    Get the graph of the module-level imports among the `helpers/*.py` files.

    :return: module -> `helpers` modules it imports
    """
    helpers_dir = os.path.join(hgit.find_helpers_root(), "helpers")
    file_paths = sorted(glob.glob(os.path.join(helpers_dir, "*.py")))
    modules = {
        os.path.splitext(os.path.basename(file_path))[0]
        for file_path in file_paths
    }
    graph: Dict[str, Set[str]] = {}
    for file_path in file_paths:
        module = os.path.splitext(os.path.basename(file_path))[0]
        # Keep only the edges to the `helpers/*.py` modules, without
        # self-edges.
        imports = _get_helpers_imports(file_path) & modules
        imports.discard(module)
        graph[module] = imports
    return graph


# #############################################################################
# Test_get_helpers_imports1
# #############################################################################


class Test_get_helpers_imports1(hunitest.TestCase):
    def test1(self) -> None:
        """
        Check that module-level imports are found and lazy ones are skipped.
        """
        # Prepare inputs.
        code = """
        import os
        import helpers.hdbg as hdbg
        from helpers.hio import to_file
        from helpers import hprint
        try:
            import helpers.hserver as hserver
        except ImportError:
            pass
        from typing import TYPE_CHECKING
        if TYPE_CHECKING:
            import helpers.hpandas as hpandas


        def _func() -> None:
            import helpers.hsystem as hsystem
        """
        file_path = os.path.join(self.get_scratch_space(), "file.py")
        hio.to_file(file_path, hprint.dedent(code))
        # Run test.
        actual = _get_helpers_imports(file_path)
        # Check outputs.
        expected = {"hdbg", "hio", "hprint", "hserver"}
        self.assertEqual(actual, expected)


# #############################################################################
# Test_find_cycle1
# #############################################################################


class Test_find_cycle1(hunitest.TestCase):
    def test1(self) -> None:
        """
        Check that a 2-module cycle is found.
        """
        # Prepare inputs.
        graph = {"a": {"b"}, "b": {"a"}}
        # Run test.
        actual = _find_cycle(graph)
        # Check outputs.
        expected = ["a", "b", "a"]
        self.assertEqual(actual, expected)

    def test2(self) -> None:
        """
        Check that a graph with no cycle gives None.
        """
        # Prepare inputs.
        graph = {"a": {"b", "c"}, "b": {"c"}, "c": set()}
        # Run test.
        actual = _find_cycle(graph)
        # Check outputs.
        self.assertIsNone(actual)


# #############################################################################
# Test_design_invariants1
# #############################################################################


class Test_design_invariants1(hunitest.TestCase):
    def test_no_import_cycles1(self) -> None:
        """
        Check `I9`: the `helpers/*.py` modules have no import cycle.
        """
        # Prepare inputs.
        graph = _get_helpers_import_graph()
        # Run test.
        cycle = _find_cycle(graph)
        # Check outputs.
        msg = "" if cycle is None else "Import cycle: " + " -> ".join(cycle)
        self.assertIsNone(cycle, msg=msg)

    def test_low_level_modules1(self) -> None:
        """
        Check `I9`: a low-level module imports only low-level modules.
        """
        # Prepare inputs.
        graph = _get_helpers_import_graph()
        # Run test.
        violations = []
        for module in sorted(_LOW_LEVEL_MODULES):
            forbidden = sorted(graph[module] - _LOW_LEVEL_MODULES)
            if forbidden:
                violations.append(f"{module} imports {', '.join(forbidden)}")
        # Check outputs.
        self.assertEqual(violations, [], msg="\n".join(violations))

    def test_optional_packages1(self) -> None:
        """
        Check `I6`: the general modules import without the optional packages.
        """
        # Prepare inputs.
        imports = "\n".join(
            f"import helpers.{module}" for module in _GENERAL_MODULES
        )
        # Block the optional packages in a subprocess, so that the blocked
        # imports stay out of the `sys.modules` of pytest.
        code = f"""
import importlib.abc
import sys

_BLOCKED = {sorted(_OPTIONAL_PACKAGES)!r}


class _Blocker(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        if fullname.split(".")[0] in _BLOCKED:
            raise ModuleNotFoundError(f"blocked optional package: {{fullname}}")
        return None


sys.meta_path.insert(0, _Blocker())
{imports}
print("imported")
"""
        helpers_root = hgit.find_helpers_root()
        env = dict(os.environ)
        env["PYTHONPATH"] = os.pathsep.join(
            [helpers_root, env.get("PYTHONPATH", "")]
        )
        # Run test.
        result = subprocess.run(
            [sys.executable, "-c", code],
            cwd=helpers_root,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        # Check outputs.
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("imported", result.stdout)
