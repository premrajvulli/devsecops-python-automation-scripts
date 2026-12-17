from shared import require, rows, run


def check(data):
    """Detect public principals in Google Cloud IAM bindings."""
    for i, binding in enumerate(rows(data["bindings"], empty=True), 1):
        members = binding["members"]
        require(isinstance(members, list) and all(isinstance(m, str) for m in members))
        for principal in ("allUsers", "allAuthenticatedUsers"):
            if principal in members:
                yield f"Binding {i} grants a role to {principal}. Review public access"


if __name__ == "__main__":
    run(check)
