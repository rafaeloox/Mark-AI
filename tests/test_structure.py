"""Prevent domain drift and accidental dependency on historical prototypes."""
import ast
import importlib.util
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "mark_core"
# New domains or cross-domain dependencies require a deliberate review.
ALLOWED = {
    "contracts": set(),
    "compute": {"security"},
    "neural": {"compute", "security"},
    "security": set(),
    "cognition": set(),
    "storage": {"contracts", "neural"},
    "training": {"compute", "neural"},
    "science": set(),
    "legacy": {"science"},
    "runtime": {"contracts", "compute", "neural", "security", "cognition"},
    "__main__": {"contracts", "neural"},
    "__init__": set(),
}


def imports(path):
    relative = path.relative_to(ROOT).with_suffix("")
    package = ".".join(relative.parts[:-1])
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            name = node.module or ""
            if node.level:
                name = importlib.util.resolve_name("." * node.level + name, package)
            if name == "mark_core":
                yield from (f"{name}.{alias.name}" for alias in node.names)
            else:
                yield name


class StructureTests(unittest.TestCase):
    def test_domain_dependencies(self):
        for path in CORE.rglob("*.py"):
            domain = path.relative_to(CORE).parts[0].removesuffix(".py")
            self.assertIn(domain, ALLOWED, str(path))
            for name in imports(path):
                self.assertNotIn(name.split(".")[0], {"mark", "media_models"}, str(path))
                if name.startswith("mark_core."):
                    target = name.split(".")[1]
                    self.assertIn(target, ALLOWED[domain] | {domain}, f"{path}: {name}")

    def test_no_root_test_modules(self):
        self.assertEqual(list(ROOT.glob("test_*.py")), [])
        self.assertTrue((ROOT / "tests" / "legacy" / "__init__.py").is_file())

    def test_neural_import_does_not_load_legacy(self):
        code = ("import sys; import mark_core.neural.decoder; "
                "assert not any(m.startswith('mark_core.legacy') for m in sys.modules)")
        subprocess.run([sys.executable, "-c", code], cwd=ROOT, check=True)
