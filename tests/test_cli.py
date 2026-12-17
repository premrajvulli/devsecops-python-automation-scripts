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

    def example(self, name, kind="pass"):
        return json.loads((EXAMPLES / kind / (name + ".json")).read_text())

    def test_network_ipv6_and_all_protocols(self):
        rule = {"IpProtocol": "-1", "Ipv6Ranges": [{"CidrIpv6": "::/0"}]}
        report = self.invoke(
            "admin_ingress",
            json.dumps({"SecurityGroups": [{"IpPermissions": [rule]}]}),
            1,
        )
        self.assertEqual(len(report["findings"]), 2)

    def test_null_and_malformed_scan(self):
        self.invoke("trivy_gate", '{"Results":[{"Vulnerabilities":null}]}', 0)
        self.invoke("trivy_gate", '{"Results":[{"Vulnerabilities":{}}]}', 2)
        self.invoke("trivy_gate", '{"Results":[]}', 2)

    def test_no_traffic(self):
        obj = self.example("slo_burn")
        obj["5m"] = {"requests": 0, "errors": 0}
        self.invoke("slo_burn", json.dumps(obj), 2)

    def test_spike_alone_does_not_page(self):
        obj = self.example("slo_burn", "review")
        obj["5m"]["errors"] = 0
        self.invoke("slo_burn", json.dumps(obj), 0)

    def test_small_sample(self):
        obj = self.example("canary_latency")
        obj["canary_ms"].pop()
        self.invoke("canary_latency", json.dumps(obj), 2)

    def test_pool_ceiling(self):
        obj = self.example("db_connections", "review")
        obj["other_clients"] = 10
        self.invoke("db_connections", json.dumps(obj), 0)
        obj["other_clients"] = 11
        self.invoke("db_connections", json.dumps(obj), 1)

    def test_future_backup(self):
        obj = self.example("backup_age")
        obj["jobs"][0]["finished_at"] = "2028-12-01T08:00:00Z"
        self.invoke("backup_age", json.dumps(obj), 2)

    def test_exact_expiry(self):
        obj = self.example("cert_window")
        obj["checked_at"] = obj["not_after"]
        self.invoke("cert_window", json.dumps(obj), 1)

    def test_missing_file(self):
        self.invoke("disk_pressure", ROOT / "missing-fixture.json", 2)

    def test_job_override(self):
        obj = self.example("workflow_permissions")
        obj["jobs"]["build"]["permissions"] = {"contents": "write"}
        self.invoke("workflow_permissions", json.dumps(obj), 1)

    def test_init_and_ephemeral(self):
        pod = self.example("image_digests")
        pod["spec"]["ephemeralContainers"] = [{"image": "debug:latest"}]
        self.invoke("image_digests", json.dumps({"kind": "List", "items": [pod]}), 1)

    def test_both_replacement_orders(self):
        doc = self.example("plan_deletes", "review")
        doc["resource_changes"][0]["change"]["actions"].reverse()
        self.assertIn(
            "replacement", str(self.invoke("plan_deletes", json.dumps(doc), 1))
        )


def scenario(name, case, status):
    def test(self):
        source = EXAMPLES / case / (name + ".json") if case != "invalid" else "{}"
        self.invoke(name, source, status)

    return test


for tool in sorted(SCRIPTS):
    for index, case in enumerate(("pass", "review", "invalid")):
        setattr(TestCommands, f"test_{tool}_{case}", scenario(tool, case, index))
