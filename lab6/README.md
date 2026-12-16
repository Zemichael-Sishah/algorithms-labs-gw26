---
layout: default
title: Lab 6
nav_order: 7
---

# CSCI 3212 Lab 6: Hash Tables, Collision Resolution, and Probing

In this lab, you will build hash tables from scratch without using Python's built-in
`dict` or `set` types. You will examine how hash functions distribute keys across
slots, compare prime vs. power-of-2 table capacities, and implement the two primary
collision resolution architectures: **Separate Chaining** and **Open Addressing with
Linear Probing**.

This lab focuses on integer keys mapped into a fixed-capacity slot array of size $M$:
1. **Hash Functions:** Transforming an integer key $k$ into a bucket index
   $h(k) \in \{0, 1, \dots, M - 1\}$ using the **Division Method** and the
   **Multiplication Method**.
2. **Separate Chaining:** Each slot $0 \dots M - 1$ holds a Python list (chain)
   of `[key, value]` entries that hashed to that index, plus dynamic rehashing when
   the load factor $\alpha = N / M$ exceeds a threshold.
3. **Open Addressing (Linear Probing):** All `[key, value]` entries live directly
   inside the flat slot array. Collisions are resolved by probing consecutive slots
   $((h(k) + i) \bmod M)$ for $i = 0, 1, \dots, M - 1$.

## Files and deliverables

| File | Your work |
|---|---|
| `README.md` | Complete the trace tables and written responses in your lab notes or a copy of this file |
| `hash_functions_practice.py` | Implement `division_hash` and `multiplication_hash` |
| `chaining_practice.py` | Implement `chaining_insert` and `chaining_lookup`; `load_factor`, `chaining_rehash`, and `chaining_delete` are provided |
| `probing_practice.py` | Implement `linear_probe_insert` and `linear_probe_lookup`; `probe_index` is provided |
| `lab_checks.py` | Provided checks and collision/probing profiling demonstration; do not edit |

- [x] Part 1: Hash function trace (power-of-2 vs. prime capacity), implementations, and short answer.
- [x] Part 2: Separate Chaining trace, implementations, and short answer on rehashing.
- [x] Part 3: Open Addressing (Linear Probing) trace, implementations, and short answer on clustering.
- [x] Run all three practice files and resolve all failed checks.

Keep the function names and parameters unchanged. Do not use Python's built-in
`dict` or `set` types, or `hash()`. The provided checks inspect bucket lists,
slot positions, probe counts, load factors, and resize behavior directly.

## Counting and load factor conventions

- Table capacity (number of slots) is denoted $M$.
- Number of stored key-value pairs is denoted $N$.
- Load factor is $\alpha = N / M$.
- A **probe** in Open Addressing counts each inspection of a table slot `table.slots[idx]`, starting at `i = 0` (`probes = 1` if the first slot tried succeeds or is empty).
- In Separate Chaining, `table.buckets` is a list of $M$ lists, where each entry is a two-element list `[key, value]`.

---

## Part 1: Hash Functions and Choosing Table Size $M$

A **hash function** $h(k)$ maps a key $k$ from a large universe of possible keys
into a valid array index in $\{0, 1, \dots, M - 1\}$. Two classic formulations
are:

- **Division Method:**
  $$h(k) = k \bmod M$$
- **Multiplication Method (Knuth):**
  $$h(k) = \lfloor M \cdot ((k \cdot A) \bmod 1) \rfloor$$
  where $0 < A < 1$ is a constant (commonly the Golden Ratio conjugate
  $A = \frac{\sqrt{5} - 1}{2} \approx 0.6180339887$) and $(x \bmod 1) = x - \lfloor x \rfloor$
  extracts the fractional part of $x$.

**Choosing $M = 2^p$ for the Division Method only uses the lowest $p$ binary bits of the key, whereas choosing a prime $M$ (or using the Multiplication Method) incorporates all bits of the key.**

### 1.1 Trace: The Power-of-2 Trap vs. Prime $M$

Consider four keys that share the exact same lowest 3 bits in binary (`011` = 3):
`19`, `51`, `83`, and `115` (each differs by $32 = 2^5$).

**TODO 1.1:** Complete the table below comparing how `division_hash` behaves when
$M = 8$ ($2^3$) versus a prime $M = 7$, alongside `multiplication_hash` with $M = 8$
and $A = 0.6180339887$. The first row is worked.

| Key $k$ | Binary (8-bit) | Last 3 Bits | Division $k \bmod 8$ ($M=8$) | Prime Division $k \bmod 7$ ($M=7$) | Multiplication $\lfloor 8 \cdot ((k \cdot A) \bmod 1) \rfloor$ ($M=8$) |
|---|---|---|---|---|---|
| 19 | `00010 011` | `011` | `19 % 8 = 3` | `19 % 7 = 5` | `floor(8 * 0.7426) = 5` |
| 51 | `00110 011` | `011` | `51 % 8 = 3` | `51 % 7 = 2` | `floor(8 * 0.5197) = 4` |
| 83 | `01010 011` | `011` | `83 % 8 = 3` | `83 % 7 = 6` | `floor(8 * 0.2968) = 2` |
| 115 | `01110 011` | `011` | `115 % 8 = 3` | `115 % 7 = 3` | `floor(8 * 0.0739) = 0` |

### 1.2 Implementation

Open `hash_functions_practice.py` and implement:

- **TODO 1.2A:** `division_hash(key, m)`
- **TODO 1.2B:** `multiplication_hash(key, m, A=GOLDEN_RATIO_A)`

```bash
python3 hash_functions_practice.py
```

### 1.3 Short answer

**TODO 1.3:** Why did all four keys (`19, 51, 83, 115`) collide on the exact same
slot when $M = 8$ under the Division Method, and why did switching to a prime
capacity $M = 7$ resolve the collision?

* Because $8 = 2^3$ is a power of 2, computing $k \bmod 8$ masks out all upper bits and depends strictly on the lowest 3 binary bits (`k & 7`). Since `19`, `51`, `83`, and `115` all end in `011` in binary (`3` in decimal), all four keys map identically to slot `3`. Choosing a prime table size ($M = 7$) has no shared factors with powers of 2, forcing the remainder to incorporate all bits of the key (not just the trailing bits) and spreading the four keys cleanly across slots `5`, `2`, `6`, and `3`.

---

## Part 2: Collision Resolution Strategy 1: Separate Chaining

In **Separate Chaining**, `table.buckets` is an array of $M$ independent lists
(chains). When multiple keys hash to the same index $h(k) = k \bmod M$, they are
stored together in `table.buckets[h(k)]` as `[key, value]` pairs:

- **Insert `(key, value)`:** Compute `idx = key % table.capacity`. Search
  `table.buckets[idx]` for an existing entry with `entry[0] == key`. If found,
  update `entry[1] = value` (do not increment `table.size`). Otherwise, append
  `[key, value]` to `table.buckets[idx]` and increment `table.size`. If
  `load_factor(table) > table.max_load`, call `chaining_rehash(table, 2 * table.capacity)`.
- **Lookup `key`:** Compute `idx = key % table.capacity` and scan `table.buckets[idx]`.
  Return the associated value if found, or `None` if absent.

**In Separate Chaining, the load factor $\alpha = N / M$ equals the average chain length across all $M$ buckets, giving $O(1 + \alpha)$ expected search time.**

### Pseudocode

```text
CHAINING-INSERT(T, key, value)
  idx = key mod T.capacity
  for each entry in T.buckets[idx]
    if entry[0] == key
      entry[1] = value
      return
  append [key, value] to T.buckets[idx]
  T.size = T.size + 1
  if (T.size / T.capacity) > T.max_load
    CHAINING-REHASH(T, 2 * T.capacity)

CHAINING-LOOKUP(T, key)
  idx = key mod T.capacity
  for each entry in T.buckets[idx]
    if entry[0] == key
      return entry[1]
  return None
```

### 2.1 Trace: Separate Chaining Insertions

Start with an empty `ChainingHashTable(capacity=7, max_load=0.75)` using
$h(k) = k \bmod 7$.

**TODO 2.1:** Trace inserting `(12, "A")`, `(19, "B")`, `(24, "C")`, `(26, "D")`,
and `(31, "E")` in order. Record the bucket index, the contents of that bucket
list after the insertion, `table.size`, and the load factor $\alpha = N / 7$.
The first row is worked.

| Step | Insert `(key, val)` | Bucket Index ($k \bmod 7$) | Contents of `table.buckets[index]` after insert | Total items $N$ | Load Factor $\alpha = N / 7$ |
|---|---|---|---|---|---|
| 1 | `(12, "A")` | `12 % 7 = 5` | `[[12, "A"]]` | 1 | `1/7 ≈ 0.14` |
| 2 | `(19, "B")` | `19 % 7 = 5` | `[[12, "A"], [19, "B"]]` | 2 | `2/7 ≈ 0.29` |
| 3 | `(24, "C")` | `24 % 7 = 3` | `[[24, "C"]]` | 3 | `3/7 ≈ 0.43` |
| 4 | `(26, "D")` | `26 % 7 = 5` | `[[12, "A"], [19, "B"], [26, "D"]]` | 4 | `4/7 ≈ 0.57` |
| 5 | `(31, "E")` | `31 % 7 = 3` | `[[24, "C"], [31, "E"]]` | 5 | `5/7 ≈ 0.71` |

Notice that after Step 5, $\alpha = 5 / 7 \approx 0.714 \le 0.75$, so no rehash has
triggered yet. Inserting a 6th distinct key would push $\alpha = 6 / 7 \approx 0.857 > 0.75$,
triggering `chaining_rehash(table, 14)`.

### 2.2 Implementation

Open `chaining_practice.py` and implement:

- **TODO 2.2A:** `chaining_insert(table, key, value)`
- **TODO 2.2B:** `chaining_lookup(table, key)`

```bash
python3 chaining_practice.py
```

### 2.3 Short answer: Why rehash must recompute indices

**TODO 2.3:** When `chaining_rehash` doubles `table.capacity` from $M$ to $2M$, why
can't it simply copy `old_buckets[i]` directly into `new_buckets[i]`? Explain using
an example key (e.g., $k = 14$ when resizing from $M = 4$ to $2M = 8$).

* A key's bucket index is defined by the hash function $h(k) = k \bmod \text{capacity}$, which depends directly on the current table size. When the capacity doubles from $M = 4$ to $2M = 8$, a key's remainder modulo 8 can either stay at its old index $i$ or shift to $i + 4$ (for example, $14 \bmod 4 = 2$, whereas $14 \bmod 8 = 6$). Recomputing `key % new_capacity` ensures every entry is placed in the exact bucket where future `chaining_lookup` calls will search for it, while also splitting overloaded chains across the newly added buckets.

---

## Part 3: Collision Resolution Strategy 2: Open Addressing (Linear Probing)

In **Open Addressing**, there are no bucket lists—every entry `[key, value]` is
stored directly inside the fixed-size array `table.slots` of length $M$. Because
at most one entry fits per slot, the load factor always satisfies $0 \le \alpha \le 1$.

With **Linear Probing**, if slot $h(k) = k \bmod M$ is already occupied by a
different key, we inspect consecutive slots wrapping around modulo $M$:
$$h(k, i) = ((k \bmod M) + i) \bmod M \quad \text{for } i = 0, 1, \dots, M - 1$$

- **Insert `(key, value)`:** Probe $i = 0, 1, \dots, M - 1$. At `slot = probe_index(key, i, M)`:
  - If `table.slots[slot]` is `None`, store `[key, value]` there, increment
    `table.size`, and return `(slot, i + 1)`.
  - If `table.slots[slot][0] == key`, overwrite `table.slots[slot][1] = value`
    (do not increment `table.size`) and return `(slot, i + 1)`.
  - If all $M$ slots are full and `key` is not present, raise `OverflowError`.
- **Lookup `key`:** Probe $i = 0, 1, \dots, M - 1$. At `slot = probe_index(key, i, M)`:
  - If `table.slots[slot]` is `None`, the key cannot be further along the probe
    sequence—stop immediately and return `(None, i + 1)`.
  - If `table.slots[slot][0] == key`, return `(table.slots[slot][1], i + 1)`.

**Linear Probing suffers from primary clustering: consecutive occupied slots merge into long contiguous runs, causing expected probe counts to grow rapidly as $\alpha \to 1$.**

### Pseudocode

```text
LINEAR-PROBE-INSERT(T, key, value)
  for i from 0 to T.capacity - 1
    slot = ((key mod T.capacity) + i) mod T.capacity
    probes = i + 1
    if T.slots[slot] == None
      T.slots[slot] = [key, value]
      T.size = T.size + 1
      return (slot, probes)
    if T.slots[slot][0] == key
      T.slots[slot][1] = value
      return (slot, probes)
  raise OverflowError("Hash table is full")

LINEAR-PROBE-LOOKUP(T, key)
  for i from 0 to T.capacity - 1
    slot = ((key mod T.capacity) + i) mod T.capacity
    probes = i + 1
    if T.slots[slot] == None
      return (None, probes)
    if T.slots[slot][0] == key
      return (T.slots[slot][1], probes)
  return (None, T.capacity)
```

### 3.1 Trace: Linear Probing Insertions and Lookups

Start with an empty `OpenAddressingHashTable(capacity=7)` using $h(k) = k \bmod 7$.

**TODO 3.1:** Trace inserting keys `12`, `19`, `26`, `3`, and `10` (with dummy
values), followed by looking up `26` (present) and `33` (absent). Record the
initial hash, the exact sequence of slots inspected, the number of probes, and
the resulting slot contents. The first two rows are worked.

| Operation | Initial Hash ($k \bmod 7$) | Slots Inspected in Order | Number of Probes | Result / Slot Placed | Table State `[s0, s1, s2, s3, s4, s5, s6]` |
|---|---|---|---|---|---|
| Insert `12` | `12 % 7 = 5` | `5` | 1 | Placed at slot `5` | `[_, _, _, _, _, 12, _]` |
| Insert `19` | `19 % 7 = 5` | `5 -> 6` | 2 | Placed at slot `6` | `[_, _, _, _, _, 12, 19]` |
| Insert `26` | `26 % 7 = 5` | `5 -> 6 -> 0` | 3 | Placed at slot `0` | `[26, _, _, _, _, 12, 19]` |
| Insert `3` | `3 % 7 = 3` | `3` | 1 | Placed at slot `3` | `[26, _, _, 3, _, 12, 19]` |
| Insert `10` | `10 % 7 = 3` | `3 -> 4` | 2 | Placed at slot `4` | `[26, _, _, 3, 10, 12, 19]` |
| Lookup `26` | `26 % 7 = 5` | `5 -> 6 -> 0` | 3 | Found `26` at slot `0` | *(unchanged)* |
| Lookup `33` | `33 % 7 = 5` | `5 -> 6 -> 0 -> 1` | 4 | Not found (hit empty slot `1`) | *(unchanged)* |

### 3.2 Implementation

Open `probing_practice.py` and implement:

- **TODO 3.2A:** `linear_probe_insert(table, key, value)`
- **TODO 3.2B:** `linear_probe_lookup(table, key)`

```bash
python3 probing_practice.py
```

### 3.3 Short answer: Primary clustering and load factor

**TODO 3.3:** Based on your trace in 3.1 and the profiling output from `lab_checks.py`:

1. **Why can `linear_probe_lookup` stop immediately when it encounters an empty slot (`None`), such as slot `1` when searching for `33`?**
   * Linear probing always places a key in the first open slot along its deterministic probe sequence (`5 -> 6 -> 0 -> 1 -> ...`) without skipping over empty slots. Had key `33` ever been inserted (assuming no deletions), it would have landed in slot `1` or earlier; therefore, encountering `None` at slot `1` proves `33` is not in the table.
2. **Why does Open Addressing slow down much more drastically than Separate Chaining as the load factor $\alpha$ approaches `1.0`?**
   * In Separate Chaining, expected probes grow linearly as $O(1 + \alpha)$ (around 2 probes even at $\alpha = 1.0$), because colliding keys stay isolated inside their own bucket lists. In Linear Probing, all keys share a single flat array and form contiguous runs of occupied slots (**primary clustering**). As $\alpha$ nears `1.0`, these clusters grow and merge together, causing expected probes to explode as $\approx \frac{1}{1 - \alpha}$ (and up to $O(N)$ in the worst case).

---

## Final check

Run all three practice files from within the `lab6/` directory:

```bash
python3 hash_functions_practice.py
python3 chaining_practice.py
python3 probing_practice.py
```

- Any unfinished function reports `[TODO]`.
- Any logic error or failed assertion reports `[FAIL]`.
- Any fully working function reports `[PASS]`.

Each practice file exits with a nonzero exit code if any check is unfinished or
failing. When all checks pass, all three commands return exit code `0`.
