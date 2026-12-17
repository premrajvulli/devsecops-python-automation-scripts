# DevSecOps automation in Python

25 read-only command-line checks for the questions I ask before a release. Each takes a JSON file or standard input. Run them with Python 3.10+ and the standard library. No cluster, cloud account or package install is needed for the examples.

## Can the database handle one extra pod?

The API has three pods. Each runs two workers, and each worker can open five pooled connections plus five overflow connections. Another 15 clients share PostgreSQL. The database has 100 slots, with ten held in reserve.

Steady state needs **75** connections. One surge pod raises that to **95**, five above the usable budget. A healthy deployment can still fail during its next rollout.

```bash
python3 checks/db_connections.py examples/review/db_connections.json
# db_connections  REVIEW
#  - Peak demand 95 exceeds usable connections 90 by 5

python3 checks/db_connections.py --json examples/pass/db_connections.json
# {"check": "db_connections", "status": "pass", "findings": []}

python3 -m unittest discover -s tests -v
```

The passing example reduces overflow from five to three. That lowers peak demand to 79. Before adopting this change, load-test queue times. Long-running terminating pods and other clients can consume more than this simple estimate allows.

## Use in a pipeline

| Exit | Meaning | Next action |
| --- | --- | --- |
| 0 | No findings under the checked rules | Continue to the next check |
| 1 | Review needed | Inspect the finding and decide whether to hold the release |
| 2 | Missing input, invalid JSON or incompatible fields | Fix data collection before relying on the result |

Use `--json` to capture a report. Inputs should be trusted, bounded snapshots. The checks do not run shell commands, contact cloud APIs or change resources. They avoid printing input values such as image names, identities and secret contents. Keep live plans, policies and reports outside Git. The fixtures here are synthetic.

### Try real inputs

```bash
# Run only in an environment you administer. Set your own namespace and workload.
set -o pipefail
kubectl -n staging get deployment api -o json | python3 checks/rollout.py -
kubectl -n staging get pods -o json | python3 checks/restart_watch.py --json -
docker inspect --format '{{json .}}' api | python3 checks/docker_runtime.py -
terraform show -json plan.bin | python3 checks/plan_deletes.py -
```

To check filesystem headroom on Linux, try this from the project root.

```bash
python3 - <<'PYTHON' | python3 checks/disk_pressure.py -
import json
import os
fs = os.statvfs(".")
print(json.dumps({
    "bytes": {"total": fs.f_blocks * fs.f_frsize, "available": fs.f_bavail * fs.f_frsize},
    "inodes": {"total": fs.f_files, "available": fs.f_favail}
}))
PYTHON
```

## Check directory

Each row links to the implementation and two complete input examples. Change a field and rerun the command to see which rule fired.

### Kubernetes

| Script | Decision | Input | Examples |
| --- | --- | --- | --- |
| [pod_privileges](checks/pod_privileges.py) | Check privilege escalation, non-root identity and dropped capabilities. | Pod or rendered workload JSON, including init containers | [Pass](examples/pass/pod_privileges.json) · [Review](examples/review/pod_privileges.json) |
| [host_access](checks/host_access.py) | Review host namespaces, host mounts and host ports. | Pod or workload list from kubectl | [Pass](examples/pass/host_access.json) · [Review](examples/review/host_access.json) |
| [image_digests](checks/image_digests.py) | Require immutable SHA-256 image references. | Pod, Job or Deployment, including registry ports | [Pass](examples/pass/image_digests.json) · [Review](examples/review/image_digests.json) |
| [resource_budget](checks/resource_budget.py) | Find missing CPU and memory requests and limits. | Per-container field presence only, for teams requiring both limits | [Pass](examples/pass/resource_budget.json) · [Review](examples/review/resource_budget.json) |
| [probe_review](checks/probe_review.py) | Check readiness and liveness handlers for long-running services. | Service pods, excluding batch workloads | [Pass](examples/pass/probe_review.json) · [Review](examples/review/probe_review.json) |
| [rollout](checks/rollout.py) | Detect stale, incomplete or stalled Deployment rollouts. | kubectl get deployment NAME -o json | [Pass](examples/pass/rollout.json) · [Review](examples/review/rollout.json) |
| [restart_watch](checks/restart_watch.py) | Find crash loops, OOM exits and frequent container restarts. | kubectl get pods -o json, cumulative counts since pod creation | [Pass](examples/pass/restart_watch.json) · [Review](examples/review/restart_watch.json) |

### Cloud and Terraform

| Script | Decision | Input | Examples |
| --- | --- | --- | --- |
| [plan_deletes](checks/plan_deletes.py) | Flag Terraform deletions, distinguishing replacements from removals. | terraform show -json PLAN, all resources | [Pass](examples/pass/plan_deletes.json) · [Review](examples/review/plan_deletes.json) |
| [plan_drift](checks/plan_drift.py) | Surface out-of-band changes recorded during Terraform refresh. | Plan JSON with explicit resource_drift. Missing evidence is an input error | [Pass](examples/pass/plan_drift.json) · [Review](examples/review/plan_drift.json) |
| [s3_block](checks/s3_block.py) | Require all four S3 public access block settings on a bucket. | aws s3api get-public-access-block output. Bucket settings only | [Pass](examples/pass/s3_block.json) · [Review](examples/review/s3_block.json) |
| [iam_scope](checks/iam_scope.py) | Flag broad Allow statements with wildcard actions and resources. | IAM policy document. Conditions, boundaries and effective permissions need review | [Pass](examples/pass/iam_scope.json) · [Review](examples/review/iam_scope.json) |
| [admin_ingress](checks/admin_ingress.py) | Review unrestricted EC2 ingress to SSH or RDP. | aws ec2 describe-security-groups JSON. Checks direct default routes | [Pass](examples/pass/admin_ingress.json) · [Review](examples/review/admin_ingress.json) |
| [gcp_public](checks/gcp_public.py) | Detect public principals in Google Cloud IAM bindings. | IAM policy exported with gcloud in JSON. Checks explicit bindings only | [Pass](examples/pass/gcp_public.json) · [Review](examples/review/gcp_public.json) |

### Builds, dependencies and containers

| Script | Decision | Input | Examples |
| --- | --- | --- | --- |
| [action_pins](checks/action_pins.py) | Require full commit pins on remote Actions and reusable workflows. | GitHub Actions workflow converted to JSON. Local actions are skipped | [Pass](examples/pass/action_pins.json) · [Review](examples/review/action_pins.json) |
| [workflow_permissions](checks/workflow_permissions.py) | Require explicit read-only permissions for unprivileged CI jobs. | Workflow JSON. Use for build jobs, separate publishing jobs | [Pass](examples/pass/workflow_permissions.json) · [Review](examples/review/workflow_permissions.json) |
| [trivy_gate](checks/trivy_gate.py) | Review high, critical and unclassified vulnerabilities in a Trivy report. | Trivy JSON with vulnerability scanning enabled. No suppression logic | [Pass](examples/pass/trivy_gate.json) · [Review](examples/review/trivy_gate.json) |
| [sarif_gate](checks/sarif_gate.py) | Flag SARIF errors, warnings and failed tool invocations. | SARIF JSON with explicit results arrays. Suppression decisions stay with reviewers | [Pass](examples/pass/sarif_gate.json) · [Review](examples/review/sarif_gate.json) |
| [sbom_delta](checks/sbom_delta.py) | Compare two CycloneDX inventories for newly introduced component versions. | Pair of CycloneDX documents under before and after. Top-level components only | [Pass](examples/pass/sbom_delta.json) · [Review](examples/review/sbom_delta.json) |
| [docker_runtime](checks/docker_runtime.py) | Check the effective Docker runtime configuration for risky defaults. | One docker inspect object, for example docker inspect --format '{{json .}}' NAME | [Pass](examples/pass/docker_runtime.json) · [Review](examples/review/docker_runtime.json) |

### Operations and reliability

| Script | Decision | Input | Examples |
| --- | --- | --- | --- |
| [disk_pressure](checks/disk_pressure.py) | Check byte and inode headroom on a Linux filesystem snapshot. | Linux statvfs block and inode counts. See the live example | [Pass](examples/pass/disk_pressure.json) · [Review](examples/review/disk_pressure.json) |
| [cert_window](checks/cert_window.py) | Catch expired, not-yet-valid and near-expiry certificates. | ISO timestamps with timezone. No host requests or trust chain verification | [Pass](examples/pass/cert_window.json) · [Review](examples/review/cert_window.json) |
| [backup_age](checks/backup_age.py) | Alert when the most recent successful backup is over 24 hours old. | Backup job history in any order. Restore verification is a separate check | [Pass](examples/pass/backup_age.json) · [Review](examples/review/backup_age.json) |
| [slo_burn](checks/slo_burn.py) | Measure fast error budget burn across two traffic windows. | 5-minute and 1-hour good-request SLO counters. Zero traffic returns input error | [Pass](examples/pass/slo_burn.json) · [Review](examples/review/slo_burn.json) |
| [canary_latency](checks/canary_latency.py) | Compare canary p95 latency against a stable release with an absolute floor. | At least 100 observations per cohort for a matched endpoint and interval | [Pass](examples/pass/canary_latency.json) · [Review](examples/review/canary_latency.json) |
| [db_connections](checks/db_connections.py) | Estimate PostgreSQL connection demand during a rolling update. | Fixed surge count and bounded pools, one pool per worker | [Pass](examples/pass/db_connections.json) · [Review](examples/review/db_connections.json) |

## Operating limits

- **Scope.** Rules are narrow and intentionally opinionated. The Kubernetes checks cover selected fields. IAM findings need context, including inherited policies and conditions. A clear report cannot establish compliance or prove an environment secure.
- **Input quality.** Use one JSON object per invocation. Input checks catch common shape errors and duplicate keys. They do not implement every vendor schema. A report generated with a scanner disabled can omit evidence. Confirm scan completion and coverage in the pipeline.
- **Thresholds.** Adjust the checks and tests together. The disk rule reserves 15% headroom. Canary p95 must regress by both 20% and 25 ms to trigger a review. The fast-burn rule requires a rate of at least 14.4 times budget in both windows for a 30-day objective.
- **Traceability.** Findings use one-based positions in the original arrays. Keep the exact snapshot in approved temporary storage for investigation. Avoid committing credentials or raw customer data.

## References

[Kubernetes Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/) · [Terraform JSON format](https://developer.hashicorp.com/terraform/internals/json-format) · [S3 Block Public Access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html) · [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use) · [Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/)
