from shared import require, rows, run


def check(data):
    """Surface out-of-band changes recorded during Terraform refresh."""
    for i, r in enumerate(rows(data["resource_drift"], empty=True), 1):
        actions = r["change"]["actions"]
        require(isinstance(actions, list) and actions)
        if actions != ["no-op"]:
            yield f"Drift record {i} differs from state. Check with the resource owner"


if __name__ == "__main__":
    run(check)
