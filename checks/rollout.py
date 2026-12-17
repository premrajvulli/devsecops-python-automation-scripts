from shared import require, rows, run, whole


def check(data):
    """Detect stale, incomplete or stalled Deployment rollouts."""
    require(data["kind"] == "Deployment")
    target = whole(data["spec"].get("replicas", 1))
    status = data["status"]
    if whole(status.get("observedGeneration", 0)) < whole(
        data["metadata"]["generation"]
    ):
        yield "Controller has not observed this generation"
    for field in ("replicas", "updatedReplicas", "availableReplicas"):
        observed = whole(status.get(field, 0))
        if observed != target:
            yield f"{field} is {observed}, expected {target}"
    for condition in rows(status.get("conditions", []), empty=True):
        if (
            condition.get("reason") == "ProgressDeadlineExceeded"
            and condition.get("status") == "False"
        ):
            yield "Progress deadline exceeded"


if __name__ == "__main__":
    run(check)
