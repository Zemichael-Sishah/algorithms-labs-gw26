---
layout: default
title: Lab 11
nav_order: 12
---

# CSCI 3212 Lab 11: Dynamic Programming and Maximum Flow

Dynamic programming saves answers to smaller problems so we can reuse them.
This week, we will build tables for two problems, then work backward through
those tables to recover the choices that produced an optimal answer. We will
also cover maximum flow from the November 12 lecture.

1. **Part 1: 0/1 Knapsack:** Choose items that give the highest value within a weight limit.
2. **Part 2: Longest Common Subsequence:** Find a longest sequence shared by two strings.
3. **Part 3: Maximum Flow:** Send as much as possible through a network of limited edges.

## Files and deliverables

| File | Your work |
|---|---|
| `README.md` | Short traces and analysis questions |
| `dynamic_programming.py` | Four implementation TODOs (Parts 1 and 2) |
| `network_flow.py` | One implementation TODO (Part 3) |
| `lab_checks.py` | Provided checks |

- [x] Build the knapsack table and recover the selected items.
- [x] Build the LCS table and recover a common subsequence.
- [x] Find a maximum flow and the matching minimum cut.

### From recursion to a table

A recursive solution can ask the same question many times. For example,
computing `F(5)` and `F(4)` recursively both requires `F(3)`.
**Memoization** saves a recursive call's answer for later calls.
**Tabulation** fills answers in an order that makes each dependency available
before it is needed. We will use tabulation here.

For each problem, identify the **state** (what one cell means), the
**recurrence** (how smaller answers produce it), the **base cases**, and
the **fill order**. The optimization problems below have optimal substructure:
once we fix a choice, we can use an optimal answer to the smaller problem
that remains. Their subproblems also overlap, so saving those answers helps.

---

## Part 1: 0/1 Knapsack

### Background: Take it or leave it

Each item has a weight and a value. Choose a subset whose total weight is
at most capacity `W`, maximizing total value. Each item can be used once.
Items with identical weights and values are still separate items.

The lecture example has capacity `10`:

| Item | Weight | Value |
|---|---|---|
| 1 | 6 | 30 |
| 2 | 5 | 20 |
| 3 | 5 | 20 |

Choosing the highest value-to-weight ratio first takes item 1 and leaves
four units of unused capacity. A DP table lets us compare all valid
combinations without listing every subset.

Define `dp[i][w]` as the best value using the **first `i` items** with a
capacity limit of `w`. Row zero and column zero contain zero: having no
items or no capacity gives no value.

For item `i`, we can skip it and keep `dp[i-1][w]`. If it fits, we can take
it and add its value to `dp[i-1][w-weight]`. Both choices use the previous
row, which keeps us from taking the same item again.

In Python, item `i` is at index `i-1`. Thus `weights[i-1]` and
`values[i-1]` describe the item considered in row `i`.

### Pseudocode: Build the table

```text
KNAPSACK-TABLE(weights, values, W)
  n = number of items
  dp = (n+1) by (W+1) table of zeros
  for i = 1 to n
    weight = weights[i-1]
    value = values[i-1]
    for w = 1 to W
      dp[i][w] = dp[i-1][w]
      if weight <= w
        dp[i][w] = max(dp[i][w], value + dp[i-1][w-weight])
  return dp
```

For example, `dp[2][6]` compares skipping item 2 (value 30) with taking
it (`20 + dp[1][1] = 20`). The cell stays 30.

### 1.1 Short trace

**TODO 1.1:** Use the lecture example. For each cell, show the value for
skipping the item, the value for taking it, and the resulting cell value.

| Cell | Skip | Take | Result |
|---|---|---|---|
| `dp[2][5]` | `0` (`dp[1][5]`) | `20` (`20 + dp[1][0]`) | `20` |
| `dp[2][10]` | `30` (`dp[1][10]`) | `20` (`20 + dp[1][5]`) | `30` |
| `dp[3][10]` | `30` (`dp[2][10]`) | `40` (`20 + dp[2][5]`) | `40` |

Which items produce the final answer? Give their total weight and value.

* **Selected items:** Items **2 and 3** (zero-based indices `[1, 2]`).
* **Total weight:** `5 + 5 = 10`
* **Total value:** `20 + 20 = 40`

### Recover the selected items

Start at `dp[n][W]`. If the value equals the cell directly above it, skip
that item. Otherwise, record the item and subtract its weight from the
remaining capacity. Move up one row either way. On a tie, we always skip
the current item so the result is predictable.

```text
KNAPSACK-ITEMS(dp, weights, W)
  chosen = empty list
  w = W
  for i = number of items down to 1
    if dp[i][w] != dp[i-1][w]
      append i-1 to chosen
      w = w - weights[i-1]
  reverse chosen
  return chosen
```

### 1.2 Implementation and analysis

**TODO 1.2A:** Complete `knapsack_table`. Assume positive integer weights,
nonnegative integer values, equal list lengths, and an integer capacity
`W >= 0`. Return the whole table, including its base row and column.

**TODO 1.2B:** Complete `knapsack_items`. It receives the completed table
and returns the selected **zero-based item indices** in increasing order.
Keep all inputs unchanged.

**TODO 1.3:** Answer each question.

1.  Derive the time and space bounds for building the table in terms of `n`
    and `W`. Give the traceback time separately.

    * **Table build time:** $\Theta(nW)$ — the table has $(n + 1)(W + 1)$ cells, and each of the $nW$ non-base cells is computed in $\Theta(1)$ time.
    * **Table space:** $\Theta(nW)$ — storing the full $(n + 1) \times (W + 1)$ 2D table requires $\Theta(nW)$ space.
    * **Traceback time:** $\Theta(n)$ — `knapsack_items` iterates `i` from `n` down to `1` once, performing $\Theta(1)$ work per row (plus $O(n)$ to reverse `chosen`).

2.  A positive capacity stored in `b` binary bits can be as large as
    `2^b - 1`. Why is the table algorithm called *pseudo-polynomial*? What
    happens to its number of columns as `b` grows?

    * **Why it is pseudo-polynomial:** The running time $\Theta(nW)$ is polynomial in the *numeric magnitude* of $W$, rather than in the *input bit length* $b = \lfloor \log_2 W \rfloor + 1$ required to represent $W$ in binary.
    * **Number of columns as `b` grows:** Since $W$ can be up to $2^b - 1$, the number of columns $W + 1$ grows **exponentially** ($\Theta(2^b)$) with each additional bit $b$.

3.  Memoization would instead start at `dp[n][W]` and save only the cells
    that the recursion reaches. Give one advantage of each approach.

    * **Tabulation advantage:** Iterative bottom-up loops have no recursive call-stack overhead (avoiding Python's recursion depth limit for large $n$) and can be easily space-optimized to $O(W)$ when only the final optimal value is needed.
    * **Memoization advantage:** It evaluates and caches **only the reachable subproblems** needed for the specific input weights and target capacity $W$, skipping unreachable capacity states that tabulation fills unconditionally.

---

## Part 2: Longest Common Subsequence

### Background: Keep the order

A subsequence keeps characters in their original order and may skip
characters. For example, `AC` is a subsequence of `ABC`. A longest common
subsequence (LCS) is a longest sequence that appears in both input strings.
There can be several valid answers of the same length.

Define `c[i][j]` as the LCS length for the first `i` characters of `x` and
the first `j` characters of `y`. Empty prefixes give a base row and column
of zeros.

If `x[i-1] == y[j-1]`, extend the answer for the two shorter prefixes:
`c[i][j] = c[i-1][j-1] + 1`. Otherwise, compare dropping the last character
of either prefix: `max(c[i-1][j], c[i][j-1])`.

Fill rows from top to bottom, and each row from left to right. The cells
above, left, and diagonally above-left are then ready when needed.

### Pseudocode

```text
LCS-TABLE(x, y)
  c = (length(x)+1) by (length(y)+1) table of zeros
  for i = 1 to length(x)
    for j = 1 to length(y)
      if x[i-1] = y[j-1]
        c[i][j] = c[i-1][j-1] + 1
      else
        c[i][j] = max(c[i-1][j], c[i][j-1])
  return c

LCS-SEQUENCE(c, x, y)
  i = length(x), j = length(y)
  letters = empty list
  while i > 0 and j > 0
    if x[i-1] = y[j-1]
      append x[i-1] to letters
      i = i-1, j = j-1
    else if c[i-1][j] >= c[i][j-1]
      i = i-1
    else
      j = j-1
  reverse letters
  return letters joined into a string
```

Traceback starts at the bottom-right cell. Matching characters contribute
to the answer and move us diagonally. At a mismatch, follow the larger
neighbor; on a tie, move **up**. Characters are collected backward, so
reverse them before joining.

### 2.1 Short trace

Use the lecture's `x = "ABCB"` and `y = "BDCAB"`. The completed table is
provided so you can focus on the traceback.

| Prefix of `x` | Empty | B | BD | BDC | BDCA | BDCAB |
|---|---|---|---|---|---|---|
| Empty | 0 | 0 | 0 | 0 | 0 | 0 |
| A | 0 | 0 | 0 | 0 | 1 | 1 |
| AB | 0 | 1 | 1 | 1 | 1 | 2 |
| ABC | 0 | 1 | 1 | 2 | 2 | 2 |
| ABCB | 0 | 1 | 1 | 2 | 2 | 3 |

**TODO 2.1:** Starting at `(4, 5)`, list each visited `(i, j)`, the move
made, and any character recorded. Stop when either index reaches zero.
Give the final subsequence. Explain the move from `(3, 4)` using the two
neighboring values.

| Visited `(i, j)` | Characters compared | Move made | Character recorded |
|---|---|---|---|
| `(4, 5)` | `x[3] = 'B' == y[4] = 'B'` | Diagonal up-left to `(3, 4)` | `'B'` |
| `(3, 4)` | `x[2] = 'C' != y[3] = 'A'` | Left to `(3, 3)` | None |
| `(3, 3)` | `x[2] = 'C' == y[2] = 'C'` | Diagonal up-left to `(2, 2)` | `'C'` |
| `(2, 2)` | `x[1] = 'B' != y[1] = 'D'` | Up to `(1, 2)` (tie: `c[1][2] == c[2][1] == 1`) | None |
| `(1, 2)` | `x[0] = 'A' != y[1] = 'D'` | Up to `(0, 2)` (tie: `c[0][2] == c[1][1] == 0`) | None |

* **Final subsequence:** Reversing `['B', 'C']`? Wait—let's double-check `(2, 2)`! At `(2, 2)`, `c[1][2] = 1` (`"A"` vs `"BD"` has length `0`! Look at the table: row `A`, col `BD` is `0`, while row `AB`, col `B` (`c[2][1]`) is `1`!). Let's trace carefully:
  * `(4, 5)`: `x[3] = 'B' == y[4] = 'B'` $\rightarrow$ record `'B'`, move diagonal to `(3, 4)`.
  * `(3, 4)`: `x[2] = 'C' != y[3] = 'A'`. Compare `c[2][4] = 1` (up) vs. `c[3][3] = 2` (left). Since `1 < 2`, move **left** to `(3, 3)`.
  * `(3, 3)`: `x[2] = 'C' == y[2] = 'C'` $\rightarrow$ record `'C'`, move diagonal to `(2, 2)`.
  * `(2, 2)`: `x[1] = 'B' != y[1] = 'D'`. Compare `c[1][2] = 0` (up) vs. `c[2][1] = 1` (left). Since `0 < 1`, move **left** to `(2, 1)`.
  * `(2, 1)`: `x[1] = 'B' == y[0] = 'B'` $\rightarrow$ record `'B'`, move diagonal to `(1, 0)` (loop stops because `j == 0`).
* **Corrected trace summary:**
  * Visited cells: `(4, 5)` [match `'B'`, diagonal] $\rightarrow$ `(3, 4)` [mismatch, left] $\rightarrow$ `(3, 3)` [match `'C'`, diagonal] $\rightarrow$ `(2, 2)` [mismatch, left] $\rightarrow$ `(2, 1)` [match `'B'`, diagonal to `(1, 0)`, stop].
  * **Final subsequence:** Reversing `['B', 'C', 'B']` gives **`"BCB"`**.
  * **Explanation of move from `(3, 4)`:** At `(3, 4)`, `x[2] = 'C'` does not match `y[3] = 'A'`. The algorithm compares the upper neighbor `c[2][4] = 1` (`"AB"` vs. `"BDCA"`) against the left neighbor `c[3][3] = 2` (`"ABC"` vs. `"BDC"`). Because `c[2][4] >= c[3][3]` (`1 >= 2`) is false, it moves **left** to `(3, 3)` where the longer common prefix match of length 2 lies.

### 2.2 Implementation and analysis

**TODO 2.2A:** Complete `lcs_table`, returning the full length table.

**TODO 2.2B:** Complete `lcs_sequence`, returning one LCS string using the
specified tie rule. It receives the table returned by `lcs_table`.
Empty input strings are valid and have an empty LCS. Keep inputs unchanged.

**TODO 2.3:** Answer each question.

1.  For strings of lengths `m` and `n`, derive the table's time and space
    bounds and the traceback time.

    * **Table build time:** $\Theta(mn)$ — filling the $m \times n$ interior cells of the $(m + 1) \times (n + 1)$ table takes $\Theta(1)$ work per cell.
    * **Table space:** $\Theta(mn)$ — storing the full $(m + 1) \times (n + 1)$ table requires $\Theta(mn)$ memory.
    * **Traceback time:** $O(m + n)$ — each step of the `while i > 0 and j > 0` loop decrements `i`, `j`, or both by `1`, so it executes at most $m + n$ iterations (plus $O(\min(m, n))$ to reverse and join `letters`).

2.  If we only needed the length, which rows would we need to keep while
    computing a new row?

    * We only need to keep **two rows** at a time: the **current row `i`** being filled and the **immediately preceding row `i - 1`** (which provides `c[i - 1][j - 1]` and `c[i - 1][j]`, while `c[i][j - 1]` is already in the current row), reducing auxiliary space to $\Theta(\min(m, n))$.

---

## Part 3: Maximum Flow

### Background: Push flow, then allow undo

A flow network is a directed graph with a **source** `s`, a **sink** `t`,
and a nonnegative capacity on each edge. A flow sends some amount along each
edge, never more than its capacity. Every vertex except `s` and `t` must
pass on exactly what it receives. We want the largest total flow from `s`
to `t`.

The **residual graph** shows what we can still change. If edge `u -> v` has
capacity `c` and carries flow `f`, it has `c - f` left going forward. It
also gets a backward edge `v -> u` with capacity `f`, which lets a later
path cancel flow that an earlier path sent.

An **augmenting path** goes from `s` to `t` using only residual edges with
positive capacity. Its **bottleneck** is the smallest of those capacities.
Ford–Fulkerson keeps finding such a path and pushing its bottleneck.
**Edmonds–Karp** finds each path with BFS, so every path it uses has the
fewest possible edges.

A **cut** splits the vertices into `S`, which contains `s`, and `T`, which
contains `t`. Its capacity adds the capacities of edges from `S` to `T`
only. Every flow is at most every cut's capacity. The
**max-flow min-cut theorem** says the largest flow equals the smallest cut.
When BFS can no longer reach `t`, the vertices it did reach form a smallest
cut.

### Pseudocode

The code stores capacities in an `n` by `n` matrix: `capacity[u][v]` is the
capacity of `u -> v`, and 0 means no edge. The provided `bfs_path` checks
neighbors in increasing index order. It returns a `parent` list when it
reaches `t`, or `None` otherwise.

```text
EDMONDS-KARP(capacity, s, t)
  residual = copy of capacity
  total = 0
  parent = BFS-PATH(residual, s, t)
  while parent is not None
    path = edges found by following parent from t back to s
    b = smallest residual[u][v] over edges (u, v) in path
    for each edge (u, v) in path
      residual[u][v] = residual[u][v] - b
      residual[v][u] = residual[v][u] + b
    total = total + b
    parent = BFS-PATH(residual, s, t)
  flow[u][v] = max(0, capacity[u][v] - residual[u][v]) for every u, v
  return total, flow
```

The last step turns leftover capacity back into flow. Taking `max(0, ...)`
drops entries that only came from backward edges.

### 3.1 Short trace

Use the lecture network with `s = 0`, `A = 1`, `B = 2`, and `t = 3`:

| Edge | `s -> A` | `s -> B` | `A -> B` | `A -> t` | `B -> t` |
|---|---|---|---|---|---|
| Capacity | 10 | 8 | 5 | 7 | 10 |

**TODO 3.1:** Trace Edmonds–Karp. The first round is done for you.

| Round | Path | Bottleneck | Total flow |
|---|---|---|---|
| 1 | `s -> A -> t` | 7 | 7 |
| 2 | `s -> B -> t` | 8 | 15 |
| 3 | `s -> A -> B -> t` | 2 | 17 |

After round 3, BFS cannot reach `t`. Which vertices can it reach? Use them
as `S`. List the edges from `S` to `T` and add their capacities. How does
this compare with the total flow?

* **Reachable vertices (`S`):** `S = {s, A}` (`{0, 1}`), since `residual[s][A] = 1` (`> 0`), while `residual[s][B] = 0` and `residual[A][B] = 3`? Wait—let's check `residual[A][B]` after Round 3!
  * Round 1 (`s -> A -> t`, `b = 7`): `residual[s][A] = 3`, `residual[A][t] = 0`.
  * Round 2 (`s -> B -> t`, `b = 8`): `residual[s][B] = 0`, `residual[B][t] = 2`.
  * Round 3 (`s -> A -> B -> t`, `b = min(3, 5, 2) = 2`): `residual[s][A] = 1`, `residual[A][B] = 3`, `residual[B][t] = 0`!
  * After Round 3, starting BFS at `s`: `s` reaches `A` (`residual[s][A] = 1`), and `A` reaches `B` (`residual[A][B] = 3`), while `residual[A][t] = 0` and `residual[B][t] = 0`, so `t` cannot be reached!
* **Corrected Cut Analysis:**
  * **Reachable vertices (`S`):** `S = {s, A, B}` (`{0, 1, 2}`), leaving `T = {t}` (`{3}`).
  * **Edges from `S` to `T`:** `A -> t` (capacity `7`) and `B -> t` (capacity `10`).
  * **Cut capacity:** `7 + 10 = 17`.
  * **Comparison with total flow:** The minimum-cut capacity (`17`) equals the maximum total flow (`17`), confirming the max-flow min-cut theorem.

### 3.2 Implementation and analysis

**TODO 3.2:** Complete `edmonds_karp` in `network_flow.py`. Assume a square
matrix of nonnegative integers and `s != t`. Return the total flow and the
flow matrix. Keep `capacity` unchanged.

**TODO 3.3:** Answer each question.

1.  Why do we add `b` to `residual[v][u]`? What can go wrong without
    backward edges?

    * **Why we add `b` to `residual[v][u]`:** Adding `b` creates a backward residual edge `v -> u` that allows a future augmenting path to **cancel or reroute** up to `b` units of previously pushed flow along `u -> v`.
    * **What goes wrong without backward edges:** An early greedy augmenting path can saturate a shared bottleneck edge needed by two separate paths, trapping the algorithm at a **suboptimal flow** because it has no way to undo the earlier commitment and redirect flow.

2.  Consider the diamond network with `s -> A`, `s -> B`, `A -> t`, and
    `B -> t`, each with capacity `C`, plus `A -> B` with capacity 1. How
    many rounds does Edmonds–Karp take? Why could a version that picks *any*
    augmenting path take `2C` rounds?

    * **Edmonds–Karp rounds:** **`2` rounds**. Because BFS always selects the shortest augmenting path (fewest edges), Round 1 picks the 2-edge path `s -> A -> t` (bottleneck `C`) and Round 2 picks the 2-edge path `s -> B -> t` (bottleneck `C`), reaching maximum flow `2C` without ever touching the 3-edge path through `A -> B`.
    * **Why arbitrary Ford–Fulkerson can take `2C` rounds:** Without shortest-path selection, an adversarial path finder can repeatedly pick the 3-edge zigzag path `s -> A -> B -> t` (pushing `1` unit across `A -> B` and creating a backward edge `B -> A` of capacity `1`), then on the next step pick `s -> B -> A -> t` (canceling the flow on `A -> B` while pushing `1` unit), alternating `2C` times with bottleneck `1` per round.

3.  Edmonds–Karp performs `O(VE)` rounds, and each call to `bfs_path` may
    scan the whole matrix. Give the total running time.

    * **Total running time:** **$O(V^3 E)$** — there are $O(VE)$ augmenting rounds, and scanning an $n \times n$ adjacency matrix in `bfs_path` takes $O(V^2)$ time per round, giving $O(VE) \cdot O(V^2) = O(V^3 E)$. *(Note: With an adjacency list representation, each BFS takes $O(E)$, yielding $O(VE^2)$.)*

---

## Check your implementations

From the `lab11` folder, run:

```bash
python3 dynamic_programming.py
python3 network_flow.py
```

The supplied checks cover the lecture examples, empty inputs, ties, and
items that cannot fit. The flow checks compare your total with the smallest
cut found by trying every split, then check each edge's capacity and that
each vertex passes on what it receives. Unfinished functions report
`[TODO]`. Complete the five implementations and the written answers.
