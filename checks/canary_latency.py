from math import ceil

from shared import number, require, run


def check(data):
    """Compare canary p95 latency against a stable release with an absolute floor."""

    def p95(values):
        require(isinstance(values, list) and len(values) >= 100)
        ordered = sorted(number(v) for v in values)
        return ordered[ceil(0.95 * len(ordered)) - 1]

    baseline = p95(data["stable_ms"])
    candidate = p95(data["canary_ms"])
    # Allow tiny absolute increases on very fast endpoints.
    if candidate > baseline * 1.2 and candidate - baseline > 25:
        yield f"Investigate p95 regression from {baseline:.1f} to {candidate:.1f} ms"


if __name__ == "__main__":
    run(check)
