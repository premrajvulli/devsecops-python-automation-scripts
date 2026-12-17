from shared import number, require, run, whole


def check(data):
    """Measure fast error budget burn across two traffic windows."""
    target = number(data["target"])
    require(0 < target < 1)

    def burn(window):
        total = whole(window["requests"])
        errors = whole(window["errors"])
        require(0 < total and errors <= total)
        return (errors / total) / (1 - target)

    # For a 30-day SLO, 14.4x sustained for an hour uses 2% of the budget.
    short, long = burn(data["5m"]), burn(data["1h"])
    if min(short, long) >= 14.4 - 1e-10:
        yield f"Fast burn on both windows, {short:.1f}x over 5m and {long:.1f}x over 1h"


if __name__ == "__main__":
    run(check)
