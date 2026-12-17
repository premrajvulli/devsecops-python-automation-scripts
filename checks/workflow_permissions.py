from shared import require, run


def check(data):
    """Require explicit read-only permissions for unprivileged CI jobs."""
    jobs = data["jobs"]
    require(isinstance(jobs, dict) and jobs)
    for i, job in enumerate(jobs.values(), 1):
        permissions = job.get("permissions", data.get("permissions"))
        if permissions == "read-all":
            continue
        if not isinstance(permissions, dict) or any(
            v not in ("read", "none") for v in permissions.values()
        ):
            yield f"Job {i} inherits unknown permissions or requests write access"


if __name__ == "__main__":
    run(check)
