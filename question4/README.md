# Question 4 - Tree Kawaiiness

## Objective
For each possible root of a tree, count how many nodes can be the LCA of some set of `k` nodes, and sum over all roots.

---

## Key Idea
A node `v` can appear as the LCA of some `k` nodes if and only if its subtree (under a chosen root) contains at least `k` nodes.

This is because we can always include `v` itself and select any other `k-1` nodes from its subtree, ensuring that the LCA is `v`.

---

## Approach
1. Root the tree at node `1`
2. Compute subtree sizes using DFS
3. For each node `v`, consider removing `v`:
   - This splits the tree into several connected components
   - If a root `r` lies in a component of size `c`, then the subtree size of `v` under root `r` is `n - c`
4. Therefore, `v` is valid if:
   - `n - c ≥ k`  →  `c ≤ n - k`
5. Count how many roots satisfy this condition for each node
6. Sum results over all nodes

---

## Complexity
- Time: `O(n)` per test case
- Space: `O(n)`

---

## Example

Input:
1
6 3
1 2
1 3
2 4
2 5
3 6


Output:
17


---

## How to Run

```bash
python question4/solution.py < question4/sample_input.txt