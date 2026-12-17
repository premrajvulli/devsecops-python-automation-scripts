from pods import workloads
from shared import require, run


def check(data):
    """Check readiness and liveness handlers for long-running services."""
    for label, spec in workloads(data):
        require(label.split()[0] not in ("Job", "CronJob"))
        for index, c in enumerate(spec["containers"], 1):
            for key in ("readinessProbe", "livenessProbe"):
                p = c.get(key, {})
                handlers = [
                    k for k in ("httpGet", "exec", "grpc", "tcpSocket") if p.get(k)
                ]
                if len(handlers) != 1:
                    yield f"{label} container {index} needs one {key} handler"


if __name__ == "__main__":
    run(check)
