from shared import require, rows, run, whole


def check(data):
    """Find crash loops, OOM exits and frequent container restarts."""
    for i, p in enumerate(rows(data["items"]), 1):
        require(p["kind"] == "Pod")
        status = p["status"]
        if status.get("phase") == "Succeeded":
            continue
        groups = status.get("containerStatuses", []) + status.get(
            "initContainerStatuses", []
        )
        if not groups:
            yield f"Pod {i} has no status yet"
        for j, c in enumerate(rows(groups, empty=True), 1):
            state = c["state"]
            last = c.get("lastState", {})
            if state.get("waiting", {}).get("reason") in (
                "CrashLoopBackOff",
                "ImagePullBackOff",
            ):
                yield f"Pod {i} container {j} is in backoff"
            if any(
                s.get("terminated", {}).get("reason") == "OOMKilled"
                for s in (state, last)
            ):
                yield f"Pod {i} container {j} ran out of memory"
            if whole(c["restartCount"]) >= 3:
                yield f"Pod {i} container {j} has restarted at least three times"


if __name__ == "__main__":
    run(check)
