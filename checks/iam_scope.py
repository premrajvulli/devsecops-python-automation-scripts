from shared import require, rows, run


def check(data):
    """Flag broad Allow statements with wildcard actions and resources."""
    statements = data["Statement"]
    for i, s in enumerate(
        rows(statements if isinstance(statements, list) else [statements]), 1
    ):
        require(s["Effect"] in ("Allow", "Deny"))
        if s["Effect"] == "Deny":
            continue
        if "NotAction" in s or "NotResource" in s:
            yield f"Statement {i} uses exclusion logic. Review its effective scope"
            continue
        actions, resources = s["Action"], s["Resource"]
        actions = [actions] if isinstance(actions, str) else actions
        resources = [resources] if isinstance(resources, str) else resources
        for group in (actions, resources):
            require(
                isinstance(group, list)
                and group
                and all(isinstance(v, str) and v for v in group)
            )
        if "*" in resources and any("*" in a or "?" in a for a in actions):
            yield f"Statement {i} allows wildcard operations on all resources"


if __name__ == "__main__":
    run(check)
