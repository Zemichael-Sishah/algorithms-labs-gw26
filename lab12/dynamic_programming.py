"""Complete the two Lab 12 TODOs. Keep inputs unchanged."""


def floyd_warshall(weights):
    """Return all-pairs distances, or None if a negative cycle exists."""
    n = len(weights)
    distance = [row[:] for row in weights]
    for k in range(n):
        for i in range(n):
            for j in range(n):
                candidate = distance[i][k] + distance[k][j]
                if candidate < distance[i][j]:
                    distance[i][j] = candidate
    for v in range(n):
        if distance[v][v] < 0:
            return None
    return distance


def edit_distance(a, b):
    """Return the minimum number of insertions, deletions, and substitutions."""
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            dp[i][j] = min(
                dp[i - 1][j] + 1,
                dp[i][j - 1] + 1,
                dp[i - 1][j - 1] + cost,
            )
    return dp[m][n]


if __name__ == "__main__":
    from lab_checks import check_dp

    raise SystemExit(check_dp(floyd_warshall, edit_distance))
