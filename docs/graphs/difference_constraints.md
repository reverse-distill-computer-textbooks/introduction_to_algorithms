# Difference Constraints

## What it is
A system of **difference constraints** is a set of inequalities `x_j − x_i ≤ b_k`. It is a special case of linear programming (the constraint matrix has one `+1` and one `−1` per row), and Section 24.4 shows it can be solved much faster — as a *shortest-paths* problem.

**Problem.** Input: $n$ real variables $x_1,\dots,x_n$ and $m$ constraints of the form $x_j-x_i\le b_k$. Output: a **feasible solution** (a vector satisfying all constraints) or a report that none exists. In matrix form this is $Ax\le b$ where each row of the $m\times n$ matrix $A$ has one $+1$ (column $j$), one $-1$ (column $i$) and zeros elsewhere.

**Two basic facts.**
* If $x$ is feasible, so is $x+c=(x_1+c,\dots,x_n+c)$ for any constant $c$ (differences are unchanged).
* $x_j-x_i\le b$ is exactly the triangle inequality $\delta(v_0,v_j)\le\delta(v_0,v_i)+w(v_i,v_j)$ with $w(v_i,v_j)=b$. That observation is the whole method.

## How it works
Build the **constraint graph**: one vertex per variable, plus a new source `v₀`; for each constraint `x_j − x_i ≤ b` add edge `v_i → v_j` of weight `b`, and add 0-weight edges from `v₀` to every vertex. Run [Bellman–Ford](#/bellman_ford) from `v₀`:
* if no negative cycle exists, `x_i = δ(v₀, v_i)` is a feasible solution (the triangle inequality `δ(v₀,v_j) ≤ δ(v₀,v_i) + b` is exactly the constraint);
* a negative-weight cycle proves infeasibility: summing the constraints around it yields `0 ≤ negative`.

Adding a constant to every variable keeps a solution feasible.

```mermaid
flowchart LR
  v0((v0)) -.0.-> x1((x1)) & x2((x2)) & x3((x3))
  x2 -- 0 --> x1
  x1 -- 5 --> x3
  x3 -- "-1" --> x4((x4))
```

```text
SOLVE-DIFFERENCE-CONSTRAINTS(n, constraints)
    V = {v0, v1, …, vn};  E = ∅
    for each constraint x_j − x_i ≤ b:  add edge (v_i, v_j) with weight b
    for i = 1 to n:                     add edge (v0, v_i) with weight 0
    if BELLMAN-FORD(V, E, v0) == FALSE:  return "infeasible"
    return (d[v1], …, d[vn])
```
**Direction mnemonic:** the constraint "$x_j\le x_i+b$" bounds $x_j$ from above by $x_i$, just as $d[v_j]\le d[v_i]+w(v_i,v_j)$; so the edge goes *from* the variable on the right *to* the variable on the left.

## Correctness
**Theorem.** The system is feasible iff the constraint graph has no negative-weight cycle; if it has none, $x_i=\delta(v_0,v_i)$ is feasible.

* **No negative cycle ⇒ feasible.** Every vertex is reachable from $v_0$ (0-edges), so all $\delta(v_0,v_i)$ are finite. For each constraint edge $(v_i,v_j)$ of weight $b$, the triangle inequality gives $\delta(v_0,v_j)\le\delta(v_0,v_i)+b$, i.e. $x_j-x_i\le b$.
* **Negative cycle ⇒ infeasible.** A cycle cannot pass through $v_0$ (it has no incoming edges), so it is $v_{i_1}\to v_{i_2}\to\dots\to v_{i_k}\to v_{i_1}$ made of constraint edges. Each edge gives $x_{i_{t+1}}-x_{i_t}\le b_t$. Adding all $k$ inequalities, the left side telescopes to 0 while the right side is the cycle weight: $0\le\sum b_t<0$, impossible for any $x$.

Bellman–Ford finds exactly this dichotomy. Because all $\delta(v_0,v_i)\le 0$ (the 0-edge), the solution returned is never positive; add a constant if positive values are wanted. If every $b$ is an integer the solution is integral, since shortest-path weights are sums of edge weights.

## Worked example
Variables $x_1..x_4$ and constraints

```text
x2 − x1 ≤ 4     edge v1→v2 (4)          x4 − x3 ≤ −2    edge v3→v4 (−2)
x3 − x2 ≤ −1    edge v2→v3 (−1)         x1 − x4 ≤ 3     edge v4→v1 (3)
x3 − x1 ≤ 2     edge v1→v3 (2)          x2 − x4 ≤ 5     edge v4→v2 (5)
```
plus $v_0\to v_i$ with weight 0. Cycles: $v_1v_3v_4v_1$: $2-2+3=3$; $v_2v_3v_4v_2$: $-1-2+5=2$; $v_1v_2v_3v_4v_1$: $4-1-2+3=4$ — none negative, so a solution exists.

Shortest distances from $v_0$ (all start at 0 after the first round): $x_3\le x_2-1$ gives $-1$; $x_4\le x_3-2$ gives $-3$; $x_1\le x_4+3=0$ and $x_2\le x_4+5=2$ do not improve. Solution $x=(0,0,-1,-3)$.
Check: $0-0=0\le4$, $-1-0=-1\le-1$, $-1-0=-1\le2$, $-3+1=-2\le-2$, $0+3=3\le3$, $0+3=3\le5$. ✓

**Infeasible variant.** Replace $x_1-x_4\le3$ by $x_1-x_4\le-1$. The cycle $v_1\to v_3\to v_4\to v_1$ now weighs $2-2-1=-1$, and indeed
$(x_3-x_1)+(x_4-x_3)+(x_1-x_4)\le 2-2-1$ says $0\le-1$. Bellman–Ford returns FALSE.

## Complexity
O(V·E) with `n + 1` vertices and `m + n` edges.

That is $O((n+1)(n+m))=O(n^2+nm)$. Building the graph is $O(n+m)$; space $O(n+m)$. General LP methods are much slower in the worst case; the special $\pm1$ structure is what makes the shortest-path reduction possible.

## When to use it
Scheduling with relative timing constraints, timing analysis in circuit design (setup/hold constraints), difference-bound matrices in program analysis, layout compaction in VLSI.

**Useful encodings.** Equality $x_j-x_i=b$ ⇒ two constraints $x_j-x_i\le b$ and $x_i-x_j\le-b$. Bounds on one variable ($x_i\le c$ or $x_i\ge c$) ⇒ introduce a reference variable $x_0$ (a new vertex, distinct from the virtual source $v_0$) and write $x_i-x_0\le c$ or $x_0-x_i\le-c$; solve, then subtract $x_0$ from every variable. Strict inequalities over the integers: $x_j-x_i<b$ ⇔ $x_j-x_i\le b-1$.

## In this implementation
`solve(n, &constraints)` returns `Some(x)` or `None`; the book's system (Figure 24.8) yields `x = (−5, −3, 0, −1, −4)`. Infeasible random systems are verified by brute force on a bounded box.

## Exam traps
* **Edge direction:** $x_j-x_i\le b$ gives $v_i\to v_j$, not the reverse.
* **Don't forget $v_0$**: without it some variables may be unreachable and get $\infty$, and negative cycles in unreachable parts would be missed.
* **A negative cycle is a certificate of infeasibility**, obtained by summing the constraints on it — be ready to write that sum.
* **Only differences.** A constraint like $x_1+x_2\le 5$ is not a difference constraint and needs general LP.

## Practice problems
1. Job $B$ must start at least 3 hours after $A$; job $C$ at most 5 hours after $A$; and $C$ at least 1 hour after $B$. Find start times with $A$ starting at time 0.
   **Solution.** Constraints: $t_A-t_B\le-3$ (edge $B\to A$, $-3$), $t_C-t_A\le5$ ($A\to C$, 5), $t_B-t_C\le-1$ ($C\to B$, $-1$). The only cycle $A\to C\to B\to A$ weighs $5-1-3=1\ge0$: feasible. Bellman–Ford from $v_0$ gives $t=(A,B,C)=(-4,-1,0)$; adding 4 gives $(0,3,4)$. Check: $3-0\ge3$, $4-0\le5$, $4-3\ge1$.
2. Show that if all $b_k$ are integers and the system is feasible, it has an integer solution.
   **Solution.** The Bellman–Ford solution $x_i=\delta(v_0,v_i)$ is the weight of some path, a sum of integers.
3. Add the constraints $x_1\ge1$ and $x_4\le-2$ to the worked example. Is it still feasible?
   **Solution.** Add a reference variable $z$ (a new vertex, *not* the virtual source) standing for "time 0": $z-x_1\le-1$ (edge $v_1\to z$, $-1$) and $x_4-z\le-2$ (edge $z\to v_4$, $-2$). New cycles must use both new edges: $z\to v_4\leadsto v_1\to z$, and the lightest $v_4\leadsto v_1$ path is the edge of weight 3, so the lightest new cycle weighs $-2+3-1=0$: feasible. Bellman–Ford gives $(x_1,x_2,x_3,x_4,z)=(0,0,-1,-3,-1)$; subtracting $z$ yields $x=(1,1,0,-2)$, which satisfies $x_1\ge1$, $x_4\le-2$ and all six original constraints.
4. A system has $n=1000$ variables and $m=5000$ constraints. Bound the running time of the method.
   **Solution.** The graph has $1001$ vertices and $6000$ edges, so Bellman–Ford makes at most about $1000\times6000=6\times10^6$ relaxations.
