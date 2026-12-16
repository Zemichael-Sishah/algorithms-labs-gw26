"""Complete the two Lab 12 TODOs. Keep inputs unchanged."""


def floyd_warshall(weights):
    """Return all-pairs distances, or None if a negative cycle exists."""
    # TODO 1.2: implement the corresponding README pseudocode
    raise NotImplementedError("Complete floyd_warshall")


def edit_distance(a, b):
    """Return the minimum number of insertions, deletions, and substitutions."""
    # TODO 2.2: implement the corresponding README pseudocode
    raise NotImplementedError("Complete edit_distance")


if __name__ == "__main__":
    from lab_checks import check_dp

    raise SystemExit(check_dp(floyd_warshall, edit_distance))
