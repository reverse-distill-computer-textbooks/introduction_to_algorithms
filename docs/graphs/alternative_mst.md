# Alternative MST Algorithms (MAYBE-MST-A/B/C)

## What it is
Problem 23-4 presents three plausible-looking algorithms for a connected, weighted undirected graph and asks which of them really compute a minimum spanning tree. It is a good exercise in testing an algorithm against the [cut and cycle properties](#/generic_mst).

**The two tools.** For a connected undirected graph with weights $w$ (assume distinct weights for clean statements; with ties, read "a lightest/heaviest edge" and "some MST"):
* **Cut property.** For any cut $(S,V\setminus S)$, the lightest edge crossing it belongs to every MST.
* **Cycle property.** For any cycle $C$, the heaviest edge on $C$ belongs to no MST.

*Proof of the cycle property.* Let $e=\{u,v\}$ be the heaviest edge of $C$ and suppose $e\in T$ for an MST $T$. Deleting $e$ splits $T$ into two trees, one containing $u$ and one $v$. The path $C-e$ goes from $u$ to $v$, so some edge $f$ of it crosses between the two trees, and $w(f)<w(e)$. Then $T-e+f$ is a spanning tree lighter than $T$ — contradiction. (The cut property has the mirror-image exchange proof.)

## How it works
* **MAYBE-MST-A** *(correct)* — sort the edges by weight in **decreasing** order; go through them, deleting an edge if the graph remains connected without it. (*Reverse-delete*.) Correct by the **cycle property**: the heaviest edge on any cycle belongs to no MST (with distinct weights); the surviving edges contain no cycle, since every cycle's heaviest edge was deletable when it was considered.
* **MAYBE-MST-B** *(wrong)* — keep `T = ∅`; scan the edges in **arbitrary** order, adding each edge that does not create a cycle. This yields *a* spanning tree but not a minimum one: with a triangle of weights 9, 5, 1 presented heaviest-first it picks 9 and 5 instead of 1 and 5. (Only the *sorted* order — Kruskal — makes this greedy correct.)
* **MAYBE-MST-C** *(correct)* — scan the edges in arbitrary order, add each to `T`, and whenever a cycle appears **delete a maximum-weight edge on it**. After each step `T` is a minimum spanning forest of the edges seen so far (induction with the cycle property).

```mermaid
flowchart LR
  A["A: sort ↓, drop if still connected"] --> OK1(["MST"])
  B["B: arbitrary order, add if acyclic"] --> NO(["spanning tree only"])
  C["C: add, remove heaviest cycle edge"] --> OK2(["MST"])
```

```text
REVERSE-DELETE(G, w)                     // MAYBE-MST-A
    T = E sorted by decreasing weight
    for each e in that order:
        if (V, T − {e}) is connected:  T = T − {e}
    return T

ARBITRARY-ADD(G, w)                      // MAYBE-MST-B (wrong)
    T = ∅
    for each e in any order:
        if T ∪ {e} is acyclic:  T = T ∪ {e}
    return T

ADD-AND-CUT(G, w)                        // MAYBE-MST-C
    T = ∅
    for each e in any order:
        T = T ∪ {e}
        if T has a cycle C:  T = T − {a heaviest edge of C}
    return T
```

## Correctness arguments
* **A.** *Only non-MST edges are deleted:* when $e$ is deleted, $(V,T-e)$ is connected, so $e$ lies on a cycle $C$ of the current $T$. Every other edge $f$ of $C$ is lighter: a heavier $f$ was processed earlier, when all of $C$ was already present (edges are only ever removed), so deleting $f$ would have kept the graph connected and $f$ would be gone. Thus $e$ is the heaviest edge of $C$ and in no MST. *The result is a tree:* it stays connected throughout, and a surviving cycle's heaviest edge would have been deleted when processed. A spanning tree containing only MST edges is the MST.
* **B.** Its output is a maximal acyclic subgraph of a connected graph, hence a spanning tree — but nothing compares weights.
* **C.** Invariant: after processing the first $i$ edges $E_i$, $T$ is the minimum spanning forest (MSF) of $(V,E_i)$. Adding $e_{i+1}$ to a forest creates at most one cycle. Every edge ever discarded was the heaviest edge of a cycle inside $E_{i+1}$, so it lies in no MSF of $E_{i+1}$: hence MSF $\subseteq T$. Deleting a cycle edge never disconnects anything, so $T$ is a spanning forest with the same components as $(V,E_{i+1})$ — the same number of edges as the MSF. So $T=$ MSF.

## Worked examples
**Reverse-delete** on A–B 4, A–C 1, B–C 3, B–D 2, C–D 7, C–E 8, D–E 5, D–F 9, E–F 6:

| edge | still connected without it? | action |
|---|---|---|
| D–F 9 | yes (F via E–F) | delete |
| C–E 8 | yes (E via D–E) | delete |
| C–D 7 | yes (D via B–D) | delete |
| E–F 6 | no (F isolated) | keep |
| D–E 5 | no ($\{E,F\}$ cut off) | keep |
| A–B 4 | yes (A via A–C, B via B–C) | delete |
| B–C 3 | no ($\{A,C\}$ cut off) | keep |
| B–D 2, A–C 1 | no | keep |

Result $\{1,2,3,5,6\}$, weight 17 — the same as [Kruskal](#/mst_kruskal) or [Borůvka](#/boruvka).

**MAYBE-MST-C versus MAYBE-MST-B** on vertices 1–4 with edges presented in the order $(1,2,5)$, $(2,3,2)$, $(1,3,4)$, $(3,4,6)$, $(2,4,3)$, $(1,4,1)$:

| step | C: forest after the step | B: forest after the step |
|---|---|---|
| (1,2,5) | {12} | {12} |
| (2,3,2) | {12, 23} | {12, 23} |
| (1,3,4) | cycle 1-2-3: drop 12 (5) → {23, 13} | cycle → skip |
| (3,4,6) | {23, 13, 34} | {12, 23, 34} — already a tree |
| (2,4,3) | cycle 2-3-4: drop 34 (6) → {23, 13, 24} | skip |
| (1,4,1) | cycle 1-4-2-3-1: drop 13 (4) → {23, 24, 14} | skip |

C ends with weight $2+3+1=6$ (the MST: Kruskal takes 1, 2, 3). B ends with $5+2+6=13$.

## Complexity
A: `O(E(V+E))` with naive connectivity tests (`O(E lg V (lg lg V)³)` with dynamic connectivity); B: `O(E α)`; C: `O(E·V)` naive (`O(E lg V)` with link-cut trees).

Derivations: A sorts in $O(E\lg E)$ and runs one $O(V+E)$ BFS per edge. B is one FIND/UNION pair per edge. C keeps a forest of at most $V-1$ edges; after inserting $\{u,v\}$, a DFS in the forest from $u$ finds the tree path to $v$ (the cycle) and its maximum edge in $O(V)$, so $O(EV)$ in total.

## When to use it
Reverse-delete is easy to explain and parallelises; algorithm C is the basis of *incremental MST* maintenance (inserting edges into a dynamic graph) and of the "online" MST update used in network design tools.

## In this implementation
Tests on 150 shuffled random graphs verify that A and C match [Kruskal](#/mst_kruskal) while B is strictly heavier on more than 10 of them.

## Exam traps
* **"Produces a spanning tree" is not "produces a minimum spanning tree"** — B is the classic decoy.
* **Order matters for B but not for A or C:** A fixes its own order (decreasing); C is order-independent.
* **Reverse-delete must test connectivity, not just "is on a cycle" in the original graph** — the graph shrinks as edges are deleted.
* With ties, A and C still return *an* MST; uniqueness claims need distinct weights.

## Practice problems
1. Run MAYBE-MST-B on the triangle with weights 9, 5, 1 presented in the order 1, 5, 9. Is the result minimal, and why?
   **Solution.** It adds 1 and 5 and rejects 9: weight 6, which is minimal. Presented in increasing order, B *is* Kruskal's algorithm.
2. An MST is known. A new edge $\{u,v\}$ of weight $x$ is added to the graph. Update the MST in $O(V)$.
   **Solution.** This is one step of MAYBE-MST-C: find the tree path from $u$ to $v$ by DFS ($O(V)$) and its heaviest edge $h$. If $w(h)>x$, replace $h$ by the new edge; otherwise the tree is unchanged. Correct by the cycle property applied to the unique new cycle.
3. Prove that reverse-delete never disconnects the graph and returns exactly $V-1$ edges.
   **Solution.** It deletes an edge only if connectivity survives, so the graph stays connected. If more than $V-1$ edges remained, there would be a cycle; its heaviest edge $e$ was processed before the lighter ones, at a time when the whole cycle was present, so removing $e$ kept the graph connected and $e$ would have been deleted. Connected and acyclic ⇒ a tree with $V-1$ edges.
4. Give a graph where MAYBE-MST-B returns the MST for *every* edge order.
   **Solution.** Any graph that is itself a tree (only one spanning tree exists). More generally, any graph in which all spanning trees have the same weight, e.g. all weights equal.
