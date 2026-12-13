# List Ranking (Pointer Jumping)

## What it is
The first edition of CLRS devoted Chapter 30 to **algorithms for parallel computers** in the **PRAM model** — a shared-memory machine whose processors execute in lock-step. (The chapter was cut from the 2nd edition; the 3rd edition introduced the dynamic-multithreading model instead.) *List ranking* asks for each node of a linked list its distance from the end, something that looks inherently sequential.

**Problem.** A singly linked list of $n$ objects is stored in an array: object $i$ has a pointer $next[i]$ (NIL at the tail). The objects are in arbitrary array positions. Compute $d[i]$ = the number of links from $i$ to the tail (the tail has rank 0, its predecessor 1, and so on). One processor is assigned to each object.

## How it works
**Pointer jumping** (a.k.a. recursive doubling): give every node `i` a distance `d[i]` (1 if it has a successor, else 0) and a pointer `next[i]`. In each synchronous step, *every node in parallel* executes

```
d[i]    ← d[i] + d[next[i]]
next[i] ← next[next[i]]
```
so the pointers skip over 1, 2, 4, 8 … nodes. After `⌈lg n⌉` steps every pointer reaches the tail and `d[i]` is the rank.

```mermaid
flowchart LR
  subgraph "round 0"
    a0((a)) --> b0((b)) --> c0((c)) --> d0((d)) --> e0((e))
  end
  subgraph "round 1 (jump 2)"
    a1((a)) --> c1((c)) --> e1((e))
    b1((b)) --> d1((d))
  end
  subgraph "round 2 (jump 4)"
    a2((a)) --> e2((e))
  end
```
Correctness invariant: `d[i]` is the number of links between `i` and `next[i]`.

**Full pseudocode** (own formulation):

```text
LIST-RANK(L)                                   // one processor per object i
  for each object i, in parallel
      if next[i] == NIL: d[i] = 0 else d[i] = 1
  repeat ceil(lg n) times                      // or: while some next[i] != NIL
      for each object i, in parallel
          if next[i] != NIL
              d[i]    = d[i] + d[next[i]]      // all reads happen before all writes
              next[i] = next[next[i]]
```
Two PRAM details matter:
* **Synchronous semantics.** In one step every processor first reads its operands, then all write. Processor $i$ reads $d[next[i]]$ before the owner of $next[i]$ overwrites it. A simulation must copy the old arrays (as this implementation does).
* **Termination test.** "While some pointer is non-NIL" needs a global OR; on an EREW PRAM that costs $\Theta(\lg n)$ per test. Simply running exactly $\lceil \lg n \rceil$ rounds avoids it.

## Correctness
Let $D(i)$ be the true rank. **Invariant**, before and after each round, for every $i$:
* if $next[i] \ne$ NIL, then $d[i]$ is the number of original links from $i$ to $next[i]$;
* if $next[i] = $ NIL, then $d[i] = D(i)$.

*Initialization.* $d[i] = 1$ is the one link to the successor; the tail has $d = 0 = D$.
*Maintenance.* If $j = next[i] \ne$ NIL, the new value $d[i] + d[j]$ counts the links $i \to j$ plus the links $j \to next[j]$, and the new pointer is $next[j]$; if $next[j]$ was NIL, $d[j] = D(j)$, so $d[i] + d[j] = D(i)$ and the new pointer is NIL, as required. Objects whose pointer is already NIL are untouched.
*Progress.* By induction, after $k$ rounds $next[i]$ is the object $2^k$ links ahead of $i$, or NIL if fewer than $2^k$ links remain. After $\lceil \lg n \rceil$ rounds, $2^k \ge n > D(i)$, so every pointer is NIL and $d[i] = D(i)$.

**EREW legality.** At any time the non-NIL pointers form a collection of disjoint lists (round $k$ splits the original list into $2^k$ interleaved lists), so distinct objects have distinct successors: no two processors read the same cell in the same step, and each writes only its own cells. Hence the algorithm runs on an **EREW** PRAM.

## Worked example
List order $3 \to 6 \to 0 \to 4 \to 1 \to 5 \to 2$ ($n = 7$). Values of $d$ shown in list order:

| round | $d$ (list order 3,6,0,4,1,5,2) | $next$ (list order) |
|---|---|---|
| 0 | 1 1 1 1 1 1 0 | 6 0 4 1 5 2 NIL |
| 1 | 2 2 2 2 2 1 0 | 0 4 1 5 2 NIL NIL |
| 2 | 4 4 4 3 2 1 0 | 1 5 2 NIL NIL NIL NIL |
| 3 | 6 5 4 3 2 1 0 | all NIL |

Final ranks by array index: $d = [4, 2, 0, 6, 3, 1, 5]$. Three rounds $= \lceil \lg 7 \rceil$, matching the repository demo.

## Complexity
`O(lg n)` time with `n` processors on an EREW PRAM; total work `Θ(n lg n)` (an optimal `O(n)`-work algorithm exists but is more intricate).

* **Work versus serial cost.** A serial walk ranks the list in $\Theta(n)$ time (find the head, walk, assign $n-1, n-2, \dots$). Pointer jumping performs $\Theta(n\lg n)$ operations, so it is **not work-efficient**: with $p$ processors its time is $\Theta(n\lg n/p)$ even when $p$ is small. The randomized contraction of [symmetry breaking & work-efficient prefix](#/symmetry_breaking) reaches $O(n)$ work in $O(\lg n)$ time.
* **Space:** $\Theta(n)$ (plus the copies needed to simulate lock-step semantics).

## When to use it
It is the building block for many PRAM algorithms: [prefix sums on lists](#/parallel_prefix), the [Euler-tour technique](#/euler_tour_technique) for trees, connected components, and parallel expression evaluation. On GPUs the same doubling idea turns scans into `lg n` kernel launches.

Replacing $+$ by any associative operator gives the *list prefix* computation; ranking is the special case where every value is 1. The same doubling on parent pointers finds roots in forests ([pointer jumping](#/pointer_jumping)). Theory of the model: [PRAM overview](#/topic/pram).

## In this implementation
Each round copies the old arrays first, mimicking the PRAM's read-then-write lock-step semantics; tests compare with a sequential walk and assert `⌈lg n⌉` rounds.

The loop runs while any pointer is non-NIL (the simulation checks this globally for free) and returns the number of rounds; tests use shuffled lists of 1 to 257 objects, and the demo shows exactly $\lg n$ rounds for $n = 16, 1024, 65536$.

## Exam traps
* Rank here is the distance **to the tail**; some texts rank from the head. Converting: head-rank $= n - 1 -$ tail-rank.
* Both updates use **old** values; doing them in place, one processor at a time, changes the result.
* The step count is $\lceil \lg n \rceil$, but the work is $\Theta(n\lg n)$, not $\Theta(n)$.
* Pointer jumping on a list is EREW; on a tree (many children share a parent) the same step needs concurrent reads.

## Practice problems
1. Rank the list $a \to b \to c \to d \to e \to f$ by pointer jumping and show $d$ after each round.
   **Solution.** Round 0: 1 1 1 1 1 0. Round 1: 2 2 2 2 1 0. Round 2: 4 4 3 2 1 0. Round 3: 5 4 3 2 1 0. Three rounds $= \lceil \lg 6 \rceil$.

2. How many rounds are needed for $n = 1000$ and for $n = 1024$? For $n = 1025$?
   **Solution.** $\lceil \lg 1000 \rceil = 10$, $\lceil \lg 1024 \rceil = 10$, $\lceil \lg 1025 \rceil = 11$. The head has rank $n - 1$ and needs $2^k \ge n$, i.e. $2^k > n-1$.

3. Modify LIST-RANK to compute, for each object, the sum of values $x$ from that object to the tail.
   **Solution.** Initialise $d[i] = x[i]$ for every object (including the tail) and run the same rounds. The invariant becomes "$d[i]$ is the sum of $x$ over the objects from $i$ up to but excluding $next[i]$", or up to the tail once $next[i]$ is NIL. This is a suffix sum; reverse the list (or swap pointer directions) for prefix sums.

4. With $p = n/\lg n$ processors, what running time does a straightforward simulation of pointer jumping give, and why is that disappointing?
   **Solution.** Each round has $n$ object updates, so each processor handles $\lg n$ objects per round: $\Theta(\lg n)$ per round, $\Theta(\lg^2 n)$ in total, and work $\Theta(n\lg n)$. A work-efficient algorithm would run in $\Theta(\lg n)$ with these processors.
