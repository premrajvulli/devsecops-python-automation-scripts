from datetime import datetime, timezone

from shared import require, run, words


def check(data):
    """Catch expired, not-yet-valid and near-expiry certificates."""

    def stamp(key):
        t = datetime.fromisoformat(words(data[key]).replace("Z", "+00:00"))
        require(t.tzinfo is not None)
        return t.astimezone(timezone.utc)

    start, end, now = stamp("not_before"), stamp("not_after"), stamp("checked_at")
    require(start < end)
    if now < start:
        yield "Certificate is not yet valid. Check clock and activation date"
    elif now >= end:
        yield "Certificate has expired"
    elif (end - now).days < 30:
        yield f"Renew in time. Only {(end - now).days} full days remain"


if __name__ == "__main__":
    run(check)
