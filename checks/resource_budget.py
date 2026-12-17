from pods import containers, workloads
from shared import run


def check(data):
    """Find missing CPU and memory requests and limits."""
    for label, spec in workloads(data):
        for pos, c in containers(spec):
            # Ephemeral debug containers cannot declare resource reservations.
            if pos.startswith("ephemeralContainers"):
                continue
            for group in ("requests", "limits"):
                budget = c.get("resources", {}).get(group, {})
                for resource in ("cpu", "memory"):
                    if not budget.get(resource):
                        yield f"{label} {pos} missing {group}.{resource}"


if __name__ == "__main__":
    run(check)
