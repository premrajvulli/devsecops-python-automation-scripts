"""Exercise each script as a CI runner would, including its exit status."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
SCRIPTS = {f.stem for f in (ROOT / "checks").glob("*.py")} - {"pods", "shared"}


class TestCommands(unittest.TestCase):
    def invoke(self, name, source, expected):
        path = ROOT / "checks" / f"{name}.py"
        cmd = [sys.executable, str(path), "--json"]
        if isinstance(source, Path):
            cmd.append(str(source))
            raw = None
        else:
            cmd.append("-")
            raw = source
        result = subprocess.run(
            cmd, check=False, input=raw, capture_output=True, text=True, timeout=10
        )
        self.assertEqual(
            result.returncode, expected, (name, result.stderr, result.stdout)
        )
        self.assertFalse(result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["check"], name)
        self.assertEqual(report["status"], ("pass", "review", "error")[expected])
        self.assertEqual(bool(report["findings"]), bool(expected))
        return report

    def test_duplicate_keys(self):
        self.invoke("rollout", '{"kind":"Pod","kind":"Deployment"}', 2)

    def test_inventory(self):
        for folder in ("pass", "review"):
            self.assertEqual(
                SCRIPTS, {x.stem for x in (EXAMPLES / folder).glob("*.json")}
            )
        self.assertTrue(SCRIPTS)

    def test_scale_to_zero(self):
        data = json.loads((EXAMPLES / "pass" / "rollout.json").read_text())
        data["spec"]["replicas"] = 0
        data["status"] = {"observedGeneration": 2}
        self.invoke("rollout", json.dumps(data), 0)

    def test_container_id_not_leaked(self):
        self.assertNotIn(
            "private-repo",
            str(
                self.invoke(
                    "image_digests",
                    json.dumps(
                        {
                            "kind": "Pod",
                            "spec": {"containers": [{"image": "private-repo:stable"}]},
                        }
                    ),
                    1,
                )
            ),
        )


def scenario(name, case, status):
    def test(self):
        source = EXAMPLES / case / (name + ".json") if case != "invalid" else "{}"
        self.invoke(name, source, status)

    return test


for tool in sorted(SCRIPTS):
    for index, case in enumerate(("pass", "review", "invalid")):
        setattr(TestCommands, f"test_{tool}_{case}", scenario(tool, case, index))
