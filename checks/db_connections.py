from shared import require, run, whole


def check(data):
    """Estimate PostgreSQL connection demand during a rolling update."""
    replicas = whole(data["replicas"])
    surge = whole(data["max_surge"])
    workers = whole(data["workers_per_pod"])
    per_worker = whole(data["pool_size"]) + whole(data["max_overflow"])
    capacity = whole(data["max_connections"]) - whole(data["reserved"])
    require(min(workers, per_worker, capacity) > 0)
    peak = (replicas + surge) * workers * per_worker + whole(data["other_clients"])
    if peak > capacity:
        yield f"Peak demand {peak} exceeds usable connections {capacity} by {peak - capacity}"


if __name__ == "__main__":
    run(check)
