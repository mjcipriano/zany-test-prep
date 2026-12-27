"""The workflows must not be able to hide a failure, and must install what the tools import."""
import ast
import re
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
PACKAGE = {"yaml": "pyyaml", "PIL": "pillow"}
# Tools run by hand, which name their own requirement in their docstring; no test needs it.
BY_HAND = {"sync_avatars.py", "gen_audio.py", "make_map_outlines.py", "make_history_outlines.py"}


class WorkflowTests(unittest.TestCase):
    def test_every_workflow_names_bash_so_pipes_fail(self):
        self.assertTrue(WORKFLOWS)
        for path in WORKFLOWS:
            with self.subTest(path.name):
                self.assertEqual(yaml.safe_load(path.read_text())["defaults"]["run"]["shell"], "bash")

    def test_no_step_swallows_the_result_of_a_test_run(self):
        for path in WORKFLOWS:
            for job in yaml.safe_load(path.read_text())["jobs"].values():
                steps = job.get("steps", [])
                for step in steps:
                    run = step.get("run", "")
                    if re.search(r"run_tests|unittest|flutter test|validate_content|automated_checks", run):
                        with self.subTest(path.name, step=step.get("name")):
                            self.assertNotRegex(run, r"\|\|\s*true")
                            # allowed only where a later step fails the job for it
                            if step.get("continue-on-error"):
                                failed = f"steps.{step.get('id')}.outcome == 'failure'"
                                self.assertTrue(any(s.get("if") == failed and "exit 1" in s["run"] for s in steps))

    def test_the_emulator_runs_every_device_test(self):
        # Up to v3.19.0 it named one file, and app_test.dart was never run anywhere.
        jobs = yaml.safe_load((ROOT / ".github" / "workflows" / "device-smoke.yml").read_text())["jobs"]
        scripts = [s["with"]["script"] for s in jobs["emulator"]["steps"] if "script" in s.get("with", {})]
        self.assertEqual(scripts, ["bash tools/dev/device_tests.sh"])
        self.assertIn("integration_test/*_test.dart", (ROOT / "tools" / "dev" / "device_tests.sh").read_text())

    def test_a_release_waits_for_the_checks(self):
        jobs = yaml.safe_load((ROOT / ".github" / "workflows" / "release.yml").read_text())["jobs"]
        self.assertEqual(jobs["checks"]["uses"], "./.github/workflows/ci.yml")
        self.assertIn("checks", jobs["build-release"]["needs"])
        self.assertIn("!failure()", jobs["build-release"]["if"])

    def test_the_content_tools_install_everything_they_import(self):
        listed = set((ROOT / "tools" / "requirements.txt").read_text().split("\n"))
        local = {p.stem for p in (ROOT / "tools").rglob("*.py")} | {"tools", "content_gen", "audit", "dev", "tests"}
        missing = {}
        for path in (ROOT / "tools").rglob("*.py"):
            if path.name in BY_HAND:
                continue
            for node in ast.walk(ast.parse(path.read_text())):
                names = [a.name for a in node.names] if isinstance(node, ast.Import) else \
                    [node.module] if isinstance(node, ast.ImportFrom) and node.module and not node.level else []
                for name in (n.split(".")[0] for n in names):
                    if name not in sys.stdlib_module_names and name not in local and PACKAGE.get(name, name) not in listed:
                        missing.setdefault(name, path.name)
        self.assertEqual(missing, {})


if __name__ == "__main__":
    unittest.main()
