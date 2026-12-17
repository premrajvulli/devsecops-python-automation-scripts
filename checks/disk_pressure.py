from shared import require, run, whole


def check(data):
    """Check byte and inode headroom on a Linux filesystem snapshot."""
    for resource in ("bytes", "inodes"):
        total = whole(data[resource]["total"])
        available = whole(data[resource]["available"])
        require(0 < total and available <= total)
        if available * 100 < 15 * total:
            yield f"Only {available / total:.1%} of {resource} available. Check growth before rollout"


if __name__ == "__main__":
    run(check)
