---
layout: default
title: Lab 5
nav_order: 6
---

# CSCI 3212 Lab 5: AVL Tree Deletion and Rebalancing

In this lab, you will extend your AVL tree implementation from Lab 4 by implementing
deletion with post-deletion rebalancing. You will trace and implement AVL deletion,
analyze why deletions require more complex rebalancing than insertions, and
empirically compare insertion and deletion cost.

This lab reuses the pointer-based linked AVL trees and rotation infrastructure
from Lab 4. Deletion follows the same three BST deletion cases (0, 1, 2 children),
then rebalances every ancestor of the deleted node on the way up toward the root.
Unlike insertion, a single deletion can trigger **multiple independent rotations**
at different ancestors.

## Files and deliverables

| File | Your work |
|---|---|
| `README.md` | Complete the trace tables and written responses in your lab notes or a copy of this file |
| `avl_practice.py` | Implement `avl_delete` and complete the rebalancing loop; rotation functions from Lab 4 are provided |
| `lab_checks.py` | Provided checks and profiling demonstration; do not edit |

- [x] Part 1: AVL deletion strategy, rebalancing pass conceptual understanding
- [x] Part 2: Deletion traces (single rotation, double rotation, multiple rotations)
- [x] Part 3: Implement `avl_delete` with post-deletion rebalancing
- [x] Part 4: Analyze and compare insertion vs. deletion cost
- [x] Run the practice file and resolve all failed checks.

Keep the function names and parameters unchanged. The provided checks inspect
pointer identities, in-order traversals, parent references, node heights, and
balance factors directly.

---

## Part 1: AVL Deletion Strategy

### Why deletion is harder than insertion

In Lab 4, AVL insertion was structured as: **insert → walk ancestors up → fix at most one violation**.
A single insertion creates a single "problem zone" (the inserted key's ancestors),
and one rotation fixes the entire subtree.

AVL deletion is fundamentally different:

1. **Multiple violation zones:** Deleting a node can cause imbalances at multiple
   ancestors simultaneously.
2. **Cascading rebalancing:** After fixing an imbalance at ancestor $z$ with a rotation,
   the rotated subtree may have a different height than before. This can cause a new
   imbalance higher up.
3. **Propagate further:** Unlike insertion (which stops after one rotation), deletion
   must check every ancestor all the way to the root. After each rotation, the
   rebalancing loop continues.

**Key insight:** An insertion at height $h$ changes the subtree's height by at most 1
locally, stopping rebalancing immediately. A deletion can propagate height changes
all the way to the root.

### Post-deletion rebalancing strategy

```text
AVL-DELETE(T, key)
  z = BST-DELETE(T, key)          // Perform BST deletion; z is the deleted node (or None)
  current = parent_of_deleted     // Start rebalancing from the parent of the deleted node
  while current != None
    UPDATE-HEIGHT(current)        // Recompute height after structural change
    bf = BALANCE-FACTOR(current)
    if |bf| >= 2                  // Imbalance detected
      // Determine which case (LL, RR, LR, RL) and rotate
      // Unlike insertion, the key is NOT available—use bf signs instead
      if bf > 1                   // Left-heavy
        if BALANCE-FACTOR(current.left) >= 0
          ROTATE-RIGHT(T, current)          // LL
          current = current.parent          // Move up after rotation
        else
          ROTATE-LEFT-RIGHT(T, current)     // LR
          current = current.parent          // Move up after rotation
      else if bf < -1             // Right-heavy
        if BALANCE-FACTOR(current.right) <= 0
          ROTATE-LEFT(T, current)           // RR
          current = current.parent          // Move up after rotation
        else
          ROTATE-RIGHT-LEFT(T, current)     // RL
          current = current.parent          // Move up after rotation
    current = current.parent      // Continue to next ancestor
  return z
```

**Critical difference from insertion:** After a rotation in insertion, the rebalancing
stops immediately. In deletion, we must continue up the tree. The rotated subtree may
have a different height, creating imbalances higher up.

### 1.1 Short answer: BST deletion reminder

**TODO 1.1:** Briefly recall the three deletion cases from Lab 3/4:
- **What happens when the target node has 0 children?** The leaf node is detached directly by setting its parent's corresponding child pointer (or `tree.root` if it was the root) to `None`.
- **What happens when the target node has 1 child?** The target node is bypassed by linking its parent directly to its single child and updating that child's `parent` pointer (`transplant(tree, z, z.left)` or `transplant(tree, z, z.right)`).
- **What happens when the target node has 2 children, and why is the in-order successor used?** We locate the target node $z$'s in-order successor $y$ (the minimum node in $z$'s right subtree), splice $y$ out of its original spot (replacing it with $y.	ext{right}$ if $y$ is not $z$'s direct right child), and move $y$ into $z$'s position. The in-order successor is used because it is the smallest key strictly greater than everything in $z$'s left subtree and smaller than all remaining keys in $z$'s right subtree—preserving the BST invariant—and it is guaranteed to have at most one child (no left child).

### 1.2 Short answer: Height change after deletion

**TODO 1.2:** When you delete a leaf node from an AVL tree:
- **Does the leaf's parent's height change? By how much?** If the deleted leaf was its parent's **only** child, the parent's height drops by **1** (from `0` to `-1`). If the parent still has another child (of height `0` or `1`), the parent's height remains unchanged.
- **Can the grandparent's height change?** **Yes.** If the parent's height decreased by 1 *and* the parent was previously the taller subtree of the grandparent (or the two subtrees were equal height and the parent's sibling was shorter), the grandparent's height will also decrease by 1.
- **Can the imbalance propagate to the root?** **Yes.** A height reduction at a lower subtree—even after a rotation shrinks the rotated subtree's overall height by 1—can reduce a higher ancestor's shorter side enough to create a $|\text{BF}| = 2$ violation at each level all the way up to the root.

---

## Part 2: AVL Deletion Traces

### Example: AVL trees for deletion traces

For the traces below, we use AVL trees built carefully so that deletions trigger imbalances.

### 2.1 Trace: Single rotation after deletion

Start with this AVL tree:
```
      30
     /  \
   20    40
   /
  10
```
(All nodes balanced: 30 has BF=1, 20 has BF=1, others BF=0.)

**TODO 2.1:** Delete key `40` from this tree. Trace the rebalancing:

1. **Tree after deletion:** `40` is removed as a leaf; `30` remains the root with left child `20` and right child `None`, and `20` has left child `10`.
2. **Rebalance start:** Start at `30` (parent of deleted `40`).
3. **Balance factor at 30:** `height(20) - height(None) = 1 - (-1) = +2`.
4. **Violation signature and rotation:** Since $\text{BF}(30) = +2$ and $\text{BF}(20) = +1 \ge 0$, this is an **LL** violation repaired by **`rotate_right(tree, 30)`**.
5. **Post-rotation check:** After rotating right around `30`, `20` becomes the new root (`parent = None`), so the walk terminates and the tree is completely balanced (`BF = 0` everywhere).
6. **Final tree and in-order traversal:**
   ```
       20
      /  \
    10    30
   ```
   * **In-order traversal:** `[10, 20, 30]`

| Step | Action | Tree state | Unbalanced node | BF | Signature | Rotation | Notes |
|---|---|---|---|---|---|---|---|
| 1 | Delete 40 | 40 is removed (leaf) | - | - | - | - | Tree now has 30 root, 20 left, nothing right |
| 2 | Rebalance from 30 | `30` (h=2) -> `20` (h=1) -> `10` (h=0) | `30` | `+2` | `LL` (`BF(20) = +1`) | `rotate_right(tree, 30)` | Left-heavy at `30` and left child `20` is left-heavy |
| 3 | After rotation | `20` root (h=1), `10` left (h=0), `30` right (h=0) | None | `0` | - | - | Final state; in-order `[10, 20, 30]` |

### 2.2 Trace: Double rotation after deletion

Start with this AVL tree:
```
      30
     /  \
   10    40
    \
    20
```
(All nodes balanced: 30 has BF=0, 10 has BF=-1, others BF=0.)

**TODO 2.2:** Delete key `40` from this tree. Trace the rebalancing:

1. **BST deletion of 40:** `40` is removed as a leaf; `30` now has left child `10` (`height = 1`) and right child `None` (`height = -1`).
2. **Rebalance from parent (`30`):** Recompute `30.height = 2`.
3. **Balance factor at 30:** `height(10) - height(None) = 1 - (-1) = +2`.
4. **Violation signature & child balance:** Node `10` has `height(None) - height(20) = -1 - 0 = -1` (**right-heavy**). With $\text{BF}(30) = +2$ and $\text{BF}(10) = -1 < 0$, the violation signature is **LR**.
5. **Rotations needed:** A **double rotation** (`rotate_left_right(tree, 30)`): first `rotate_left(tree, 10)` (making `20` the left child of `30` and `10` the left child of `20`), then `rotate_right(tree, 30)` (promoting `20` to the root with children `10` and `30`).
6. **Final tree and in-order traversal:**
   ```
       20
      /  \
    10    30
   ```
   * **In-order traversal:** `[10, 20, 30]`

| Step | Action | Current node | BF before | Signature | Rotation applied | BF after |
|---|---|---|---|---|---|---|
| 1 | Delete 40 & rebalance | 30 | `+2` (`BF(10) = -1`) | `LR` | `rotate_left_right(tree, 30)` (`rotate_left` on `10`, then `rotate_right` on `30`) | `0` (at new subtree root `20`, `10`, and `30`) |
| 2 | Verify final | - | - | - | - | `20` is root (`parent=None`), all BFs `0`, in-order `[10, 20, 30]` |

### 2.3 Trace: Two-child deletion with rebalancing

Start with this AVL tree:
```
        50
       /  \
      30   70
     / \     \
   20  40    80
   /
  10
```
(All balanced initially.)

**TODO 2.3:** Delete key `30`. This is a 2-child deletion (has both 20 and 40 as children).
Trace the rebalancing:

1. **In-order successor of 30:** `tree_minimum(30.right)` returns `40` (which is `30`'s immediate right child).
2. **Transplant:** `40` replaces `30` as the left child of `50`, and `20` becomes the left child of `40` (`40.right` remains `None`).
3. **Rebalance start:** Start at `40` (since `y` was `z`'s immediate right child, `rebalance_from = 40`).
4. **Step 1 (`current = 40`):** `40` has left child `20` (`height = 1`) and right child `None` (`height = -1`), so `40.height = 2` and $\text{BF}(40) = 1 - (-1) = +2$. Its left child `20` has $\text{BF}(20) = 0 - (-1) = +1 \ge 0$ (**LL** violation). Apply **`rotate_right(tree, 40)`**, promoting `20` as `50`'s left child with children `10` (left) and `40` (right). Now `20` has `height = 1` and `BF = 0`.
5. **Step 2 (`current = 50`):** Moving up to `50`, its left child `20` now has `height = 1` and its right child `70` has `height = 1`, so `50.height = 2` and $\text{BF}(50) = 1 - 1 = 0$ (balanced; no further rotations needed).
   * **Final in-order traversal:** `[10, 20, 40, 50, 70, 80]`

| Step | Current node | BF | Imbalanced? | Violation | Rotation applied |
|---|---|---|---|---|---|
| 1 | `40` (after replacing `30` with `40`) | `+2` (`BF(20) = +1`) | Yes | `LL` | `rotate_right(tree, 40)` |
| 2 | `50` (continuing up to root) | `0` (`height(20)=1`, `height(70)=1`) | No | None | None |

---

## Part 3: Implementation

Open `avl_practice.py` and implement the deletion function:

### 3.1 Implement AVL deletion

**TODO 3.1:** Complete `avl_delete(tree, key)` in `avl_practice.py`.

*(Note: Ensure `update_height(y)` is called before walking up from `y` when `y == z.right`, or ensure the loop visits `y` so `y`'s height is updated cleanly.)*

```bash
python3 avl_practice.py
```

---

## Part 4: Insertion vs. Deletion Comparison

Once deletion is working, the test suite runs a profiling experiment:
insert and delete 1000 random keys into an AVL tree,
measuring the number of rotations triggered by each operation.

### 4.1 Short answer: Why is deletion costlier?

**TODO 4.1:** Based on your implementation and understanding of the algorithm:

1. **Why can a single deletion trigger multiple rotations at different ancestors, whereas a single insertion triggers at most one rotation?**
   * Removing a node shrinks a subtree's height by 1, and when a rotation repairs an imbalance at an ancestor, the resulting rotated subtree can also have a height **1 less** than before the deletion. That height reduction propagates upward to higher ancestors, potentially creating new $|\text{BF}| = 2$ imbalances at multiple levels along the path to the root.
2. **What property of rotations ensures that insertion stops after one fix?**
   * Before an insertion, the unbalanced subtree at ancestor $z$ had some height $h$; the new key briefly increases its height to $h + 1$ while causing $|\text{BF}(z)| = 2$. Performing one single or double rotation restores that subtree's height back to its **exact pre-insertion height $h$**, so every ancestor above $z$ sees the same child heights as before and remains balanced.
3. **Does a deletion ever need to rebalance higher than the root? Explain.**
   * **No.** The root (`tree.root`) has no parent (`root.parent is None`) and is not a child of any higher node, so changes to the root's height cannot affect any balance factor above it. Once the root is checked and (if needed) rotated, the entire tree satisfies the AVL invariant.

### 4.2 Short answer: Real-world implications

**TODO 4.2:** Consider a scenario where an application frequently insertions and deletions
in an AVL tree (e.g., a priority queue or cache).

1. **Based on the rotation cost, would you expect insertions or deletions to be slower?**
   * **Deletions** are expected to be slower in practice because an insertion performs at most $O(1)$ rotations (1 single or double rotation) and terminates early, whereas a deletion can trigger up to $O(\log n)$ rotations all the way up to the root and must walk every ancestor to the root.
2. **If deletions become a bottleneck, what alternative data structure (from this course) might handle deletions more efficiently?**
   * For a **priority queue**, a **binary heap** (min-heap or max-heap) handles root deletions (`extract-min` / `extract-max`) in $O(\log n)$ time with simple array swaps and $O(1)$ space, avoiding pointer rewiring and multi-rotation cascades. For a **cache or key-value lookup**, a **Red-Black tree** (which requires at most 3 rotations on deletion) or a **hash table** ($O(1)$ average deletion) avoids AVL's strict height-rebalancing overhead.

---

## Final check

Run the practice file from within the `lab5/` directory:

```bash
python3 avl_practice.py
```

- Any unfinished function reports `[TODO]`.
- Any logic error or failed assertion reports `[FAIL]`.
- Any fully working function reports `[PASS]`.

The practice file exits with a nonzero exit code if any check is unfinished or
failing. When all checks pass, the command returns exit code `0`.

The profiling output compares insertion vs. deletion rotation counts on random keys
and provides empirical evidence of why deletion is costlier.
