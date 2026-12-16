---
layout: default
title: Lab 10
nav_order: 11
---

# CSCI 3212 Lab 10: Prim's and Dijkstra's Algorithms

Last week, Kruskal's algorithm built a minimum spanning tree by sorting
edges. This week, Prim's algorithm grows a tree from one starting vertex.
We will then use a similar approach to find shortest paths with Dijkstra's
algorithm.

1. **Part 1: Prim's Algorithm:** Connect all vertices with minimum total edge weight.
2. **Part 2: Dijkstra's Algorithm:** Find the shortest distance from a source to each vertex.

## Files and deliverables

| File | Your work |
|---|---|
| `README.md` | Complete the short traces and analysis questions |
| `weighted_graphs.py` | Complete the two implementation TODOs |
| `min_priority_queue.py` | Provided priority queue |
| `lab_checks.py` | Provided automated checks |

- [x] Part 1: Trace and implement Prim's algorithm.
- [x] Part 2: Trace and implement Dijkstra's algorithm, then compare the two.

Vertices are numbered `0` through `n - 1`. Each entry in `graph[u]` is a
pair `(v, weight)`. For an undirected edge, both directions appear in the
adjacency lists. Keep the input graph unchanged. Assume valid endpoints
and finite numeric weights.

### The provided priority queue

Both algorithms repeatedly choose the vertex with the smallest value.
The provided binary min-heap supports these operations:

| Python | Meaning |
|---|---|
| `MinPriorityQueue(values)` | Build a queue with one entry per vertex |
| `queue.pop_min()` | Remove and return the minimum vertex |
| `queue.decrease_key(v, value)` | Lower the priority of vertex `v` |
| `v in queue` | Check whether `v` is still waiting |
| `while queue:` | Continue while vertices remain |

The queue copies the initial values. When a value improves, update your
array **and** call `decrease_key`. Equal priorities are settled by vertex
number, so `A` comes before `B`. Use strict `<` comparisons when updating;
an equal value keeps the existing parent.

---

## Part 1: Prim's Algorithm

### Background: Grow one tree

Start with one vertex. At each step, add the cheapest edge joining the
current tree to a vertex outside it. This edge crosses the cut between
the tree and the remaining vertices, so the cut property from last week
allows us to include it in an MST.

For each waiting vertex `v`, keep:

- `key[v]`: the lightest edge found so far from the tree to `v`.
- `parent[v]`: the tree vertex at the other end of that edge.

Initially, all keys are infinity except the starting vertex's key, which
is zero. Removing `u` from the queue adds it to the tree. Then check its
neighbors: an edge from `u` may give a waiting vertex a cheaper connection.

Use this undirected lecture graph for both parts. The labels
`A, B, C, D, E` correspond to `0, 1, 2, 3, 4`.

```text
A--B: 2    A--C: 3    B--C: 1    B--D: 4
C--D: 5    C--E: 6    D--E: 7
```

Starting at `A`, the first removal sets `key[B] = 2` and `key[C] = 3`,
with both parents set to `A`. The other keys remain infinity.
The next removal is `B`. Its edges may improve the keys again.

### Pseudocode

```text
PRIM(graph, start)
  if graph is empty: return ([], 0)
  key = array filled with infinity
  parent = array filled with NONE
  key[start] = 0
  Q = min-priority queue containing all vertices, using key
  total = 0

  while Q is not empty
    u = EXTRACT-MIN(Q)
    if key[u] = infinity: return NONE
    total = total + key[u]
    for each (v, weight) in graph[u]
      if v is in Q and weight < key[v]
        key[v] = weight
        parent[v] = u
        DECREASE-KEY(Q, v, key[v])

  return (parent, total)
```

An infinite key at removal means that the remaining vertices cannot be
reached from the starting vertex. This implementation returns `None` for
a disconnected graph.

### 1.1 Trace: Which connection improves?

**TODO 1.1:** Continue from the state after removing `A`. Fill each row
**after** checking the removed vertex's neighbors. An edge is written
using its two endpoint labels.

| Vertex removed | Edge added | `key[D]` | `key[E]` |
|---|---|---|---|
| `B` | `A--B` | `4` | `inf` |
| `C` | `B--C` | `4` | `6` |
| `D` | `B--D` | `4` | `6` |

1. Which vertex becomes `C`'s parent, and what causes the change? 

   * **`B`** becomes `C`'s parent (`parent[C] = B`). When `B` is removed from the queue and inspects its neighbor `C`, the edge `B--C` has weight `1`, which is strictly less than `key[C] = 3` (from `A--C`), so `key[C]` is lowered to `1` and `parent[C]` is updated from `A` to `B`.

2. After removing `E`, what are the tree's four edges and total weight? 

   * **Four tree edges:** `A--B` (2), `B--C` (1), `B--D` (4), and `C--E` (6)
   * **Total weight:** `2 + 1 + 4 + 6 = 13`

### 1.2 Implementation

**TODO 1.2:** Complete `prim` in `weighted_graphs.py` using the pseudocode.
Return `(parent, total_weight)`. The starting vertex's parent stays `None`.
For example, `parent[2] = 1` represents the tree edge `B--C`.

The initialization and empty-graph case are provided. Use queue membership
to track which vertices are still outside the tree. Prim's algorithm also
supports zero and negative edge weights.

---

## Part 2: Dijkstra's Algorithm

### Background: Find the shortest route

For a source vertex `s`, `distance[v]` is the shortest distance to `v`
found so far. Start with `distance[s] = 0` and infinity everywhere else.
The parent array records the previous vertex on each path.

When we remove the vertex `u` with the smallest distance, its distance is
final. For each waiting neighbor `v`, check whether going through `u`
would shorten the route:

```text
candidate = distance[u] + weight(u, v)
```

If `candidate < distance[v]`, update the distance and parent. This step is
called **relaxation**. All edge weights must be **nonnegative** for
Dijkstra's algorithm; zero-weight edges are allowed.

In the example, removing source `A` gives distances `B = 2` and `C = 3`.
After removing `B`, the route to `D` through `B` has length `2 + 4 = 6`,
so set `distance[D] = 6` and `parent[D] = B`.

### Pseudocode

```text
DIJKSTRA(graph, source)
  distance = array filled with infinity
  parent = array filled with NONE
  distance[source] = 0
  Q = min-priority queue containing all vertices, using distance

  while Q is not empty
    u = EXTRACT-MIN(Q)
    if distance[u] = infinity: break
    for each (v, weight) in graph[u]
      if v is in Q
        candidate = distance[u] + weight
        if candidate < distance[v]
          distance[v] = candidate
          parent[v] = u
          DECREASE-KEY(Q, v, distance[v])

  return (distance, parent)
```

If the next distance is infinity, the remaining vertices are unreachable.
They keep distance `inf` and parent `None`. To recover a reachable vertex's
path, follow its parents back to the source and reverse that sequence.

### 2.1 Trace: Does the route improve?

**TODO 2.1:** Use source `A` and the same graph. Complete these selected
relaxations in execution order. Record the distance and parent of `v`
after each check, including checks that leave them unchanged.

| Edge checked | Candidate | Distance of `v` | Parent of `v` |
|---|---|---|---|
| `B -> C` | `2 + 1 = 3` | `3` | `A` |
| `C -> D` | `3 + 5 = 8` | `6` | `B` |
| `C -> E` | `3 + 6 = 9` | `9` | `C` |
| `D -> E` | `6 + 7 = 13` | `9` | `C` |

Give the final distance array and the shortest path from `A` to `E`:

* **Final distance array:** `[0, 2, 3, 6, 9]` (for `[A, B, C, D, E]`)
* **Shortest path from `A` to `E`:** `A -> C -> E` (in vertex indices: `[0, 2, 4]`, total distance `9`)

### 2.2 Implementation

**TODO 2.2:** Complete `dijkstra` in `weighted_graphs.py`. Return
`(distance, parent)`. Assume a nonempty graph, a valid source, and
nonnegative weights. The function should work for directed and
undirected graphs, including graphs with unreachable vertices.

### 2.3 Compare and analyze

**TODO 2.3:** Answer briefly.

1. Change only the weight of `A--C` to `2.5`. Starting from `A`, what is
   `C`'s parent under each algorithm? What quantity does each algorithm
   minimize? 

   * **Prim's algorithm:** `C`'s parent is **`B`**, because edge `B--C` (weight `1`) is lighter than `A--C` (weight `2.5`). Prim's minimizes the **total edge weight of the spanning tree** connecting all vertices.
   * **Dijkstra's algorithm:** `C`'s parent is **`A`**, because the direct path `A -> C` has distance `2.5`, which is shorter than going through `B` (`2 + 1 = 3`). Dijkstra's minimizes the **cumulative path distance from the source vertex** to each individual vertex.

2. Consider the directed edges `S -> A: 2`, `S -> B: 5`, and `B -> A: -4`.
   Starting from `S`, which distance does Dijkstra finalize too early?
   Give the actual shortest distance and explain why the negative edge
   causes a problem.

   * **Finalized too early:** Vertex **`A`**, which Dijkstra pops and locks in at `distance[A] = 2`.
   * **Actual shortest distance to `A`:** **`1`** (via `S -> B -> A`, with weight `5 + (-4) = 1`).
   * **Why the negative edge causes a problem:** Dijkstra's greedy invariant assumes that once a vertex `u` is popped with the smallest current distance, any alternate path through an unvisited vertex `v` (`distance[v] >= distance[u]`) can only add nonnegative edge weights and therefore cannot produce a shorter route. A negative edge allows a longer partial path (`S -> B = 5`) to drop below an already-popped vertex's distance (`5 - 4 = 1 < 2`), after `A` has already been removed from the queue and can no longer be relaxed.

3. Let `V` and `E` be the numbers of vertices and edges. For the provided
   heap, building the queue takes `O(V)`, each removal or decrease takes
   `O(log V)`, and membership takes `O(1)`. For **each algorithm**, count
   removals and possible decreases, then derive the worst-case time and
   auxiliary space bounds. Exclude the input graph from space. What is
   the time bound if finding the minimum instead scans an unsorted array
   of vertices?

   * **Prim's Algorithm (Binary Min-Heap):**
     * **Operations:** Up to $V$ `pop_min` removals ($O(V \log V)$) and up to $2E$ edge inspections (since each undirected edge appears twice), triggering at most $O(E)$ `decrease_key` calls ($O(E \log V)$), plus $O(V)$ queue initialization.
     * **Worst-case time:** **$O((V + E) \log V)$** (or **$O(E \log V)$** for a connected graph where $E \ge V - 1$).
     * **Auxiliary space:** **$O(V)$** (for `key`, `parent`, and the priority queue arrays `priorities`, `heap`, and `position`).
   * **Dijkstra's Algorithm (Binary Min-Heap):**
     * **Operations:** Up to $V$ `pop_min` removals ($O(V \log V)$) and up to $E$ outgoing edge relaxations (or $2E$ on an undirected graph), triggering at most $O(E)$ `decrease_key` calls ($O(E \log V)$), plus $O(V)$ queue initialization.
     * **Worst-case time:** **$O((V + E) \log V)$** (or **$O(E \log V)$** when $E = \Omega(V)$).
     * **Auxiliary space:** **$O(V)$** (for `distance`, `parent`, and the priority queue arrays).
   * **Unsorted Array Priority Queue (Both Algorithms):** Finding the minimum vertex takes $O(V)$ across $V$ iterations ($O(V^2)$ total), while each `decrease_key` is a simple $O(1)$ array update across up to $O(E)$ edges, yielding **$O(V^2 + E) = O(V^2)$** worst-case time for both Prim's and Dijkstra's (which is faster than a binary heap on dense graphs where $E = \Theta(V^2)$).

---

## Check your implementations

From the `lab10` folder, run:

```bash
python3 weighted_graphs.py
```

The provided checks cover the lecture graph, ties, changing priorities,
zero-weight edges, and unreachable vertices. Each unfinished function
reports `[TODO]`. Finish the two implementations and the written answers.
