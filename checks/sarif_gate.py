from shared import rows, run


def check(data):
    """Flag SARIF errors, warnings and failed tool invocations."""
    for i, run_data in enumerate(rows(data["runs"]), 1):
        for call in rows(run_data.get("invocations", []), empty=True):
            if call.get("executionSuccessful") is not True:
                yield f"Run {i} has an unsuccessful invocation"
        for j, result in enumerate(rows(run_data["results"], empty=True), 1):
            # A missing level is reviewed because some exporters store it on the rule.
            if result.get("level") not in ("none", "note"):
                yield f"Run {i} result {j} needs review"


if __name__ == "__main__":
    run(check)
