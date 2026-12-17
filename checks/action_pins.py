import re

from shared import require, rows, run, words


def check(data):
    """Require full commit pins on remote Actions and reusable workflows."""
    jobs = data["jobs"]
    require(isinstance(jobs, dict) and jobs)
    for i, job in enumerate(jobs.values(), 1):
        steps = [job] if "uses" in job else rows(job["steps"])
        for j, step in enumerate(steps, 1):
            if "uses" not in step:
                require("run" in step)
                continue
            reference = words(step["uses"])
            if reference.startswith("./"):
                continue
            pattern = (
                r"docker://[^@]+@sha256:[0-9a-f]{64}"
                if reference.startswith("docker://")
                else r"[^@]+@[a-fA-F0-9]{40}"
            )
            if not re.fullmatch(pattern, reference):
                yield f"Job {i} entry {j} needs an immutable reference"


if __name__ == "__main__":
    run(check)
