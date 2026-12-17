from shared import require, rows, run


def check(data):
    """Flag Terraform deletions, distinguishing replacements from removals."""
    for i, r in enumerate(rows(data["resource_changes"], empty=True), 1):
        actions = r["change"]["actions"]
        require(
            isinstance(actions, list)
            and actions
            and all(isinstance(a, str) for a in actions)
        )
        if "delete" in actions:
            action = "replacement" if "create" in actions else "removal"
            yield f"Change {i} schedules a {action}. Check backups and downtime"


if __name__ == "__main__":
    run(check)
