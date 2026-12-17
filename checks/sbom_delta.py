from shared import require, rows, run, words


def check(data):
    """Compare two CycloneDX inventories for newly introduced component versions."""

    def inventory(bom):
        require(bom["bomFormat"] == "CycloneDX")
        for component in rows(bom["components"], empty=True):
            yield (
                component.get("group", ""),
                words(component["name"]),
                words(component["version"]),
                component.get("purl"),
            )

    old = set(inventory(data["before"]))
    new = set(inventory(data["after"]))
    if new - old:
        yield f"Review {len(new - old)} new component identities or versions"


if __name__ == "__main__":
    run(check)
