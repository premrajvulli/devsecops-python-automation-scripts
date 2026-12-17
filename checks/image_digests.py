import re

from pods import containers, workloads
from shared import run, words


def check(data):
    """Require immutable SHA-256 image references."""
    for label, spec in workloads(data):
        for pos, c in containers(spec):
            if not re.fullmatch(r"[^@\s]+@sha256:[0-9a-f]{64}", words(c["image"])):
                yield f"{label} {pos} needs a pinned digest"


if __name__ == "__main__":
    run(check)
