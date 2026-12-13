# Minimum Reachable Label

## What it is
Each vertex of a directed graph has a distinct label. For every vertex `v`, find `min(v)`, the **smallest label among all vertices reachable from `v`** (including `v`). Problem 22-4 asks for an `O(V + E)` algorithm — faster than running a search from every vertex (`Θ(V(V+E))`).

**Precise statement.** Input: digraph $G = (V, E)$ (adjacency lists) and an injective labelling $L: V \to \{1, \dots, |V|\}$ (or any distinct, sortable keys). Output: $\min(u) = \min\{ L(v) : v \text{ reachable from } u \}$ for all $u$, where $u$ reaches itself by the empty path.

## How it works
Reverse the question: instead of asking what each vertex can reach, ask *who can reach the smallest-labelled vertex?*
1. Compute the **transpose** graph `Gᵀ`.
2. Process vertices in **increasing label order**. For vertex `s`, search `Gᵀ` from `s` (a [DFS/BFS](#/depth_first_search)), visiting only vertices not yet assigned; every vertex found can reach `s`, and since all smaller labels were processed earlier without reaching it, `s`'s label is its minimum: assign `min(v) = label(s)`.
3. Each vertex and each transpose edge is examined at most once overall: `Θ(V + E)` (after sorting the labels; for labels `1…V` use counting sort).

```mermaid
flowchart LR
  L["sort vertices by label"] --> S["for s in label order"] --> D["search Gᵀ from s through unassigned vertices"] --> A["assign min = label(s)"] --> S
```

### Pseudocode
```text
MIN-REACHABLE-LABEL(G, L):
  Gᵀ = TRANSPOSE(G)                          // Θ(V + E)
  order = vertices sorted by L                // counting sort when labels are 1..|V|
  best[v] = NIL for all v
  for s in order:
      if best[s] ≠ NIL: continue              // s reaches something smaller: already done
      best[s] = L(s);  stack = [s]
      while stack not empty:
          u = POP(stack)
          for p in Gᵀ.Adj[u]:                 // p → u in G, so p reaches u, hence s
              if best[p] == NIL:
                  best[p] = L(s);  PUSH(stack, p)
  return best
```

## Correctness
**Invariant (closed under predecessors).** At every point between searches, if $p$ is assigned and $(x, p) \in E$, then $x$ is assigned. Each search pushes every newly assigned vertex and later examines all of its predecessors, assigning those still unassigned.

**Claim:** when $s$ is processed, the vertices assigned during its search are exactly the unassigned vertices that can reach $s$, and each gets the correct value $L(s)$.
* *They can reach $s$:* the search follows reverse edges from $s$.
* *Every unassigned $x$ that reaches $s$ is found:* take a path $x \leadsto s$ in $G$. If some vertex on it were assigned, the invariant would make every vertex before it on the path — including $x$ — assigned. So the whole path is unassigned and the search reaches $x$ along it backwards.
* *The value is right:* $x$ reaches $s$, so $\min(x) \le L(s)$. If $x$ reached some $s'$ with $L(s') < L(s)$, then $x$ would have been assigned during the earlier processing of $s'$ (or of a vertex with an even smaller label). It was not, so $\min(x) = L(s)$.

Every vertex is assigned at the latest when it is itself processed, so all outputs are defined.

**Alternative (also linear).** Compute [strongly connected components](#/strongly_connected_components); all vertices of one component have the same answer. In the component DAG, process components in reverse topological order: $\min(C) = \min(\text{smallest label in } C,\ \min(C') \text{ for successors } C')$. This is a DP over the DAG, $\Theta(V+E)$.

## Worked example
Edges `0→1`, `1→2`, `2→0`, `2→3`, `4→3`, `5→4`, `5→1`; labels $L = (6, 4, 5, 2, 1, 3)$ for vertices $0..5$.
Transpose lists: $0: [2]$, $1: [0, 5]$, $2: [1]$, $3: [2, 4]$, $4: [5]$, $5: []$.

```text
label  s   action                                             best after
1      4   assign 4; predecessors of 4: 5 → assign 5           [ -, -, -, -, 1, 1]
2      3   assign 3; preds of 3: 2 → assign, 4 (done)
           preds of 2: 1 → assign; preds of 1: 0 → assign, 5 (done)
           preds of 0: 2 (done)                                [ 2, 2, 2, 2, 1, 1]
3      5   already assigned: skip
4,5,6  1,2,0 already assigned: skip
```
Answer $(2, 2, 2, 2, 1, 1)$. Check: the cycle $0,1,2$ reaches 3 (label 2) but not 4 or 5; vertex 4 reaches only 3 and itself, $\min(1, 2) = 1$; vertex 5 reaches 4. ✓ Each transpose edge was examined once.

## Complexity
`Θ(V + E)` plus label sorting.

Building $G^T$ is $\Theta(V + E)$. Over all searches each vertex is pushed exactly once (when assigned), and its transpose list is scanned once when popped, so the searches cost $\Theta(V + E)$ in total; the outer loop adds $\Theta(V)$. Sorting distinct labels from $\{1..|V|\}$ by counting sort is $\Theta(V)$; arbitrary comparable labels cost $O(V \lg V)$. Space $\Theta(V + E)$.

## When to use it
Computing reachability summaries (e.g. earliest ancestor, minimum timestamp reachable) over large graphs; the trick of processing in label order and sweeping the **reverse** graph also drives [Kosaraju's SCC algorithm](#/strongly_connected_components).

The same sweep works for any key in a totally ordered set (maximum instead of minimum: process in decreasing order). It does **not** directly give sums or counts over reachable sets — those overlap and need different techniques.

## In this implementation
Tests compare against a search from every vertex on 200 random digraphs with shuffled labels.

`min_reachable_label(adj, label)` builds the reverse lists, sorts vertices by label with Python's sort, uses an explicit stack (no recursion), skips already-assigned vertices in the outer loop, and returns the list of minimum labels indexed by vertex.

## Exam traps
* Search the **transpose**: in $G$, a search from $s$ finds what $s$ reaches, not who reaches $s$.
* The search must stop at already assigned vertices, otherwise the total work is not linear (and correct values could be overwritten by larger ones).
* Every vertex reaches itself, so $\min(v) \le L(v)$; a sink's answer is its own label.
* "Linear" requires labels that can be counting-sorted; otherwise add the sorting cost.

## Practice problems
1. A path `0→1→2` has labels $(1,2,3)$. What are the answers, and what if the labels are $(3,2,1)$?
   **Solution.** Labels $(1,2,3)$: vertex 0 reaches all, min 1; vertex 1 reaches 1, 2: min 2; vertex 2: 3. So $(1, 2, 3)$. Labels $(3,2,1)$: vertex 2 (label 1) is reached by everyone, so $(1, 1, 1)$.

2. Edges `0→1`, `1→2`, `2→0`, `3→0` with labels $(2, 3, 4, 1)$. Run the algorithm.
   **Solution.** Label 1 is vertex 3; it has no predecessors, so only 3 gets 1. Label 2 is vertex 0; predecessors of 0 are 2 and 3 (3 done) → assign 2; predecessors of 2: 1 → assign; predecessors of 1: 0 (done). Result $(2, 2, 2, 1)$.

3. Why does the outer loop skip an already assigned $s$ instead of starting a new search from it?
   **Solution.** If $s$ is assigned, it reaches a vertex with a smaller label, which was processed earlier, so its answer is final. Moreover, by the closure invariant, every vertex that reaches $s$ is also assigned, so a search from $s$ would find nothing new.

4. Modify the method to compute, for each vertex, the *largest* label it can reach. Does the running time change?
   **Solution.** Process vertices in decreasing label order and assign $\max(v) = L(s)$; the proof is identical with the inequalities reversed. Time stays $\Theta(V + E)$ plus the sort.
