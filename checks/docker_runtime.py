from shared import require, rows, run


def check(data):
    """Check the effective Docker runtime configuration for risky defaults."""
    host = data["HostConfig"]
    user = data["Config"]["User"]
    require(isinstance(user, str))
    account = user.split(":")[0]
    if account in ("", "root") or (account.isdecimal() and int(account) == 0):
        yield "Container runs as root or has no explicit user"
    if host["Privileged"] is not False or host["ReadonlyRootfs"] is not True:
        yield "Disable privileged mode and use a read-only root filesystem"
    if host.get("CapAdd"):
        yield "Review explicitly added capabilities"
    for mount in rows(data["Mounts"], empty=True):
        if any(
            str(mount.get(key, "")).endswith("/docker.sock")
            for key in ("Source", "Destination")
        ):
            yield "Container receives a Docker socket mount"


if __name__ == "__main__":
    run(check)
