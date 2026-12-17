from pods import containers, workloads
from shared import rows, run


def check(data):
    """Review host namespaces, host mounts and host ports."""
    for label, spec in workloads(data):
        for flag in ("hostPID", "hostIPC", "hostNetwork"):
            if spec.get(flag, False) is not False:
                yield f"{label} shares {flag}"
        if any("hostPath" in v for v in rows(spec.get("volumes", []), empty=True)):
            yield f"{label} mounts a host path"
        for pos, c in containers(spec):
            if any(
                p.get("hostPort", 0) != 0 for p in rows(c.get("ports", []), empty=True)
            ):
                yield f"{label} {pos} reserves a host port"


if __name__ == "__main__":
    run(check)
