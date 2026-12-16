---
layout: default
title: Lab 12
nav_order: 13
---

# CSCI 3212 Lab 12: Shortest Paths and Edit Distance

We will use dynamic programming to answer two questions: how far is every
vertex from every other vertex, and how many edits turn one string into
another? In each problem, the table stores answers that later updates reuse.

1. **Part 1: Floyd–Warshall:** Find shortest distances between all pairs of vertices.
2. **Part 2: Edit Distance:** Find the fewest insertions, deletions, and substitutions needed to transform a string.

## Files and deliverables

| File | Your work |
|---|---|
| `README.md` | Two short traces and analysis questions |
| `dynamic_programming.py` | Two implementation TODOs |
| `lab_checks.py` | Provided checks |

- [x] Trace and implement Floyd–Warshall.
- [x] Trace and implement edit distance.

---

## Part 1: Floyd–Warshall

### Background: Allow one more intermediate vertex

Floyd–Warshall finds shortest distances between **every pair** of vertices.
Start with a matrix `distance`: the diagonal is zero, direct edges contain
their weights, and missing edges contain `inf`.

In round `k`, we allow vertex `k` as another intermediate stop. For each
pair `(i, j)`, compare the current distance with a route through `k`:

```text
distance[i][k] + distance[k][j]
```

Before round `k`, distances allow only vertices `0` through `k-1` as
intermediate stops. After the round, they also allow `k`. This is why
**`k` is the outer loop**. The endpoints `i` and `j` may be any vertices.

For example, if `A -> C` costs 7, `A -> B` costs 3, and `B -> C` costs 2,
allowing `B` improves the distance from `A` to `C` to `3 + 2 = 5`.

Negative edge weights are allowed. A **negative cycle** has a negative
total weight; going around it repeatedly keeps reducing the cost of a
route. After the algorithm, a negative diagonal entry detects such a cycle.
Our function returns `None` if any negative cycle exists.

### Pseudocode

```text
FLOYD-WARSHALL(weights)
  distance = copy each row of weights
  for k = 0 to n-1
    for i = 0 to n-1
      for j = 0 to n-1
        candidate = distance[i][k] + distance[k][j]
        if candidate < distance[i][j]
          distance[i][j] = candidate
  if any distance[v][v] < 0
    return NONE
  return distance
```

Python's `float("inf")` represents an unreachable distance. Adding a
finite weight to it still gives infinity. Copying each row lets the
function update its table while preserving the input matrix.

### 1.1 Trace

Use the lecture's undirected edges `A--B: 3`, `B--C: 2`, `A--C: 7`, and
`C--D: 1`. Process intermediate vertices in order `A, B, C, D`.
The `A` round makes no changes.

**TODO 1.1:** Complete these updates in order. Show the sum used for each
candidate. Use values available in that round.

| Round | Entry | Old value | Candidate | New value |
|---|---|---|---|---|
| `B` | `A -> C` | 7 | `3 + 2 = 5` | 5 |
| `C` | `A -> D` | infinity | `5 + 1 = 6` | 6 |
| `C` | `B -> D` | infinity | `2 + 1 = 3` | 3 |

Give a shortest path from `A` to `D` and its length. 

* **Shortest path:** `A -> B -> C -> D`
* **Length:** `6` (`3 + 2 + 1 = 6`)

### 1.2 Implementation and analysis

**TODO 1.2:** Complete `floyd_warshall`. The input is a square matrix with
zero diagonal entries. Other entries are finite edge weights or `inf`.
The graph may be directed. Return the distance matrix, or `None` if a
negative cycle exists. An empty matrix returns `[]`.

**TODO 1.3:** Derive the time and auxiliary space bounds from the loops
and copied matrix. Explain why a route found through `B` can be reused
in the later `C` round. 

* **Time complexity:** $\Theta(V^3)$ (or $\Theta(n^3)$ for an $n \times n$ matrix) — there are three nested loops (`k`, `i`, and `j`), each running $n$ times, with $\Theta(1)$ work inside the innermost loop.
* **Auxiliary space complexity:** $\Theta(V^2)$ (or $\Theta(n^2)$) — copying each row of the $n \times n$ input matrix into `distance` allocates $n^2$ entries, and no other significant extra memory is used.
* **Why a route found through `B` can be reused in the `C` round:** Because `k` is the outer loop and vertices are processed in order `A, B, C, D`, the `B` round finishes before the `C` round starts. By the end of round `B`, `distance[i][j]` already holds the shortest path between every pair `(i, j)` using intermediate vertices from `{A, B}`. When round `C` later evaluates `distance[A][C] + distance[C][D]`, `distance[A][C]` already stores the improved length `5` (`A -> B -> C`), allowing `C` to extend that subpath directly to `D` (`5 + 1 = 6`).

---

## Part 2: Levenshtein Edit Distance

### Background: Which edit finishes the transformation?

Edit distance counts the fewest single-character edits needed to turn
string `a` into string `b`. Each **insertion**, **deletion**, or
**substitution** costs 1. Keeping a matching character costs 0.

Let `dp[i][j]` be the distance from the first `i` characters of `a` to the
first `j` characters of `b`. The last operation gives three possibilities:

| Operation | Cost from a smaller problem |
|---|---|
| Delete `a[i-1]` | `dp[i-1][j] + 1` |
| Insert `b[j-1]` | `dp[i][j-1] + 1` |
| Substitute or match | `dp[i-1][j-1] + cost` |

Here `cost` is 0 when the characters match and 1 otherwise. Take the
smallest of the three values. The base cases also count edits:
`dp[i][0] = i` deletions and `dp[0][j] = j` insertions.

For example, turning `"cat"` into `"cut"` costs 1: substitute `a` with `u`.

### Pseudocode

```text
EDIT-DISTANCE(a, b)
  m = length(a), n = length(b)
  dp = (m+1) by (n+1) table of zeros
  for i = 0 to m: dp[i][0] = i
  for j = 0 to n: dp[0][j] = j
  for i = 1 to m
    for j = 1 to n
      cost = 0 if a[i-1] = b[j-1], otherwise 1
      dp[i][j] = min(dp[i-1][j] + 1,
                     dp[i][j-1] + 1,
                     dp[i-1][j-1] + cost)
  return dp[m][n]
```

### 2.1 Trace

Use `a = "cat"` and `b = "cut"`. The first two rows are provided.

| Prefix of `a` | Empty | c | cu | cut |
|---|---|---|---|---|
| Empty | 0 | 1 | 2 | 3 |
| c | 1 | 0 | 1 | 2 |
| ca | 2 | 1 | 1 | 2 |
| cat | 3 | 2 | 2 | 1 |

**TODO 2.1:** Fill the six cells. For `dp[2][2]`, show all three candidate
costs and identify the operation that produces the minimum. 

* **Candidate costs for `dp[2][2]` (`"ca"` $\rightarrow$ `"cu"`, where `a[1] = 'a' != b[1] = 'u'`, so `cost = 1`):**
  * **Delete `'a'`:** `dp[1][2] + 1 = 1 + 1 = 2`
  * **Insert `'u'`:** `dp[2][1] + 1 = 1 + 1 = 2`
  * **Substitute `'a'` with `'u'`:** `dp[1][1] + 1 = 0 + 1 = 1`
* **Minimum and operation:** The minimum cost is **`1`**, produced by **substituting** `'a'` with `'u'`.

### 2.2 Implementation and analysis

**TODO 2.2:** Complete `edit_distance`. Return the integer distance.
Empty strings are valid inputs. Character comparisons are case-sensitive.

**TODO 2.3:** Derive time and space bounds for lengths `m` and `n`.
Explain why transforming an empty string into a nonempty string requires
a nonzero base-case value.

* **Time complexity:** $\Theta(mn)$ — the table has $(m + 1)(n + 1)$ cells; initializing the base row and column takes $\Theta(m + n)$ time, and filling the $m \times n$ interior cells takes $\Theta(1)$ work per cell, giving $\Theta(mn)$ total time.
* **Space complexity:** $\Theta(mn)$ — storing the full $(m + 1) \times (n + 1)$ DP table requires $\Theta(mn)$ memory. *(Note: If only the final distance is needed, keeping only the previous and current rows reduces auxiliary space to $\Theta(\min(m, n))$.)*
* **Why transforming an empty string into a nonempty string requires a nonzero base-case value:** An empty prefix of length `0` has no characters, so turning `""` into a prefix of length `j > 0` requires inserting all `j` characters one by one—each costing `1` edit—for a minimum total cost of `dp[0][j] = j`.

---

## Check your implementations

From the `lab12` folder, run:

```bash
python3 dynamic_programming.py
```

The provided checks cover shortest paths, unreachable vertices, negative
edges and cycles, and string edits. Unfinished functions report `[TODO]`.
Complete both implementations and the written answers.
