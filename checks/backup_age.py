from datetime import datetime, timezone

from shared import require, rows, run, words


def check(data):
    """Alert when the most recent successful backup is over 24 hours old."""

    def stamp(s):
        t = datetime.fromisoformat(words(s).replace("Z", "+00:00"))
        require(t.tzinfo is not None)
        return t.astimezone(timezone.utc)

    now = stamp(data["checked_at"])
    times = [
        stamp(j["finished_at"])
        for j in rows(data["jobs"], empty=True)
        if j["status"] == "success"
    ]
    if not times:
        yield "No successful backup recorded"
    else:
        seconds = (now - max(times)).total_seconds()
        require(seconds >= 0)
        if seconds > 86400:
            yield f"Last successful backup is {seconds / 3600:.1f} hours old"


if __name__ == "__main__":
    run(check)
