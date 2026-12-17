"""Read one rendered workload, or the items of a Kubernetes list."""

from shared import require, rows


def workloads(data):
    objects = rows(data["items"]) if "items" in data else [data]
    for index, item in enumerate(objects, 1):
        kind, spec = item["kind"], item["spec"]
        if kind == "CronJob":
            spec = spec["jobTemplate"]["spec"]
        else:
            require(
                kind
                in (
                    "Pod",
                    "Deployment",
                    "ReplicaSet",
                    "StatefulSet",
                    "DaemonSet",
                    "Job",
                )
            )
        if kind != "Pod":
            spec = spec["template"]["spec"]
        rows(spec["containers"])
        yield f"{kind} #{index}", spec


def containers(spec):
    for group in ("containers", "initContainers", "ephemeralContainers"):
        for index, container in enumerate(rows(spec.get(group, []), empty=True), 1):
            yield f"{group}[{index}]", container
