from pods import containers, workloads
from shared import require, run


def check(data):
    """Check privilege escalation, non-root identity and dropped capabilities."""
    for label, spec in workloads(data):
        default = spec.get("securityContext", {}).get("runAsNonRoot")
        for pos, c in containers(spec):
            sc = c.get("securityContext", {})
            if (
                sc.get("runAsNonRoot", default) is not True
                or sc.get("runAsUser", spec.get("securityContext", {}).get("runAsUser"))
                == 0
            ):
                yield f"{label} {pos} needs a non-root identity"
            if (
                sc.get("privileged", False) is not False
                or sc.get("allowPrivilegeEscalation") is not False
            ):
                yield f"{label} {pos} must disable privileges and escalation"
            caps = sc.get("capabilities", {})
            require(
                isinstance(caps.get("drop", []), list)
                and isinstance(caps.get("add", []), list)
            )
            if "ALL" not in caps.get("drop", []) or set(caps.get("add", [])) - {
                "NET_BIND_SERVICE"
            }:
                yield f"{label} {pos} should drop ALL and limit capability additions"


if __name__ == "__main__":
    run(check)
