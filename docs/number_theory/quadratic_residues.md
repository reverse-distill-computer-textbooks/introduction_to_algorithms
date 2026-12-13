# Quadratic Residues & Tonelli-Shanks

## What it is
Given an odd prime $p$ and integer $a$, $a$ is a **quadratic residue** modulo $p$ if $x^2 \equiv a \pmod p$ has a solution. Half of $\mathbb{Z}_p^*$ are quadratic residues (each having two square roots $\pm r \bmod p$) and half are non-residues.

**Definitions.** For an odd prime $p$ and $a \in \mathbb{Z}_p^*$: $a$ is a *quadratic residue* (QR) if $x^2 \equiv a$ is solvable, otherwise a *quadratic non-residue* (QNR). The **Legendre symbol** is
$$\left(\frac{a}{p}\right) = \begin{cases} 0 & p \mid a \\ +1 & a \text{ is a QR mod } p \\ -1 & a \text{ is a QNR mod } p. \end{cases}$$
**Problems.** (1) Decide whether $a$ is a QR (compute $\left(\frac{a}{p}\right)$). (2) If it is, find $r$ with $r^2 \equiv a \pmod p$ — a *modular square root*. Both must run in time polynomial in $\lg p$; trying all $x$ is exponential. (Tonelli–Shanks for general $p$ is companion material beyond the textbook.)

## How it works
1. **Euler's Criterion (`legendre_symbol`)**: For $p \nmid a$, Legendre symbol $\left(\frac{a}{p}\right) \equiv a^{(p-1)/2} \pmod p \in \{+1, -1\}$, computed in $O(\lg p)$ multiplications via [modular exponentiation](#/modular_exponentiation).
2. **Tonelli–Shanks (`mod_sqrt`)**:
   * When $p \equiv 3 \pmod 4$, $(p+1)/4$ is an integer and $r = a^{(p+1)/4} \bmod p$ works directly in one exponentiation.
   * For general $p \equiv 1 \pmod 4$, write $p - 1 = Q \cdot 2^S$ with $Q$ odd, pick any non-residue $z$, and set $c = z^Q$, $t = a^Q$, $r = a^{(Q+1)/2}$. Repeatedly find the smallest $i$ with $t^{2^i} \equiv 1$, multiply $r$ by $c^{2^{m-i-1}}$ and $t$ by its square so the 2-adic order of $t$ strictly drops until $t = 1$, leaving $r^2 \equiv a \pmod p$.

```mermaid
flowchart LR
  Input["(a, odd prime p)"] --> Leg["Euler's criterion: a^((p-1)/2) mod p"]
  Leg -->|"-1"| None["No root exists"]
  Leg -->|"+1, p=3 mod 4"| Fast["r = a^((p+1)/4) mod p"]
  Leg -->|"+1, p=1 mod 4"| TS["Tonelli-Shanks halving loop until t = 1"]
```

```text
LEGENDRE(a, p)                        // p an odd prime
  a ← a mod p;  if a = 0 return 0
  e ← MODULAR-EXPONENTIATION(a, (p−1)/2, p)
  return (e = 1) ? +1 : −1            // e is always 1 or p−1

TONELLI-SHANKS(a, p)                  // returns r with r² ≡ a, or NIL
  a ← a mod p;  if a = 0 return 0
  if LEGENDRE(a, p) = −1 return NIL
  if p mod 4 = 3 return a^((p+1)/4) mod p
  write p − 1 = Q·2^S with Q odd
  z ← 2;  while LEGENDRE(z, p) ≠ −1: z ← z + 1      // any non-residue
  m ← S;  c ← z^Q;  t ← a^Q;  r ← a^((Q+1)/2)        (all mod p)
  while t ≠ 1
      i ← least i in 1..m−1 with t^(2^i) = 1          // by repeated squaring of t
      b ← c^(2^(m−i−1))
      m ← i;  c ← b²;  t ← t·b²;  r ← r·b             (all mod p)
  return r                            // the other root is p − r
```

## Correctness
**Exactly half are residues.** On $\mathbb{Z}_p^*$ the map $x \mapsto x^2$ is 2-to-1: $x^2 \equiv y^2$ means $p \mid (x-y)(x+y)$, so $y \equiv \pm x$, and $x \not\equiv -x$ because $p$ is odd. So the image (the QRs) has $(p-1)/2$ elements, each with exactly two roots $\pm r$.

**Euler's criterion.** Let $g$ be a primitive root mod $p$ ([modular groups](#/modular_groups)) and write $a \equiv g^k$. The QRs are exactly the even powers $g^{2j}$ (they are squares, and there are $(p-1)/2$ of them). Since $(g^{(p-1)/2})^2 = 1$ and $g^{(p-1)/2} \ne 1$ (order of $g$ is $p-1$), we have $g^{(p-1)/2} \equiv -1$. Hence $a^{(p-1)/2} \equiv (-1)^k$, which is $+1$ iff $k$ is even iff $a$ is a QR. Consequence: $\left(\frac{ab}{p}\right) = \left(\frac{a}{p}\right)\left(\frac{b}{p}\right)$, and $\left(\frac{-1}{p}\right) = (-1)^{(p-1)/2}$, so $-1$ is a QR iff $p \equiv 1 \pmod 4$.

**The $p \equiv 3 \pmod 4$ formula.** If $a$ is a QR then $a^{(p-1)/2} \equiv 1$, and $r = a^{(p+1)/4}$ satisfies $r^2 = a^{(p+1)/2} = a \cdot a^{(p-1)/2} \equiv a$. The exponent is an integer exactly when $4 \mid p+1$.

**Tonelli–Shanks invariants.** At the top of every iteration:
(I1) $r^2 \equiv a\,t$; (I2) $c$ has order exactly $2^m$, i.e. $c^{2^{m-1}} \equiv -1$; (I3) $t^{2^{m-1}} \equiv 1$.

* *Initialization:* $r^2 = a^{Q+1} = a \cdot a^Q = a t$; $c^{2^{S-1}} = z^{(p-1)/2} \equiv -1$ since $z$ is a QNR; $t^{2^{S-1}} = a^{(p-1)/2} \equiv 1$ since $a$ is a QR.
* *Maintenance:* if $t \ne 1$, let $t$ have order $2^i$ ($1 \le i < m$, by I3). Then $b = c^{2^{m-i-1}}$ has order $2^{i+1}$, so $b^2$ has order $2^i$ and $(b^2)^{2^{i-1}} \equiv -1$. The new values satisfy $(rb)^2 = r^2 b^2 \equiv a\,(t b^2)$ (I1); the new $c = b^2$ has order $2^i$ with $m \leftarrow i$ (I2); and $(t b^2)^{2^{i-1}} = t^{2^{i-1}} (b^2)^{2^{i-1}} \equiv (-1)(-1) = 1$ (I3).
* *Termination:* $m$ strictly decreases, so after at most $S$ iterations $t = 1$, and I1 gives $r^2 \equiv a$.

## Worked example
**Case $p \equiv 3 \pmod 4$:** $p = 23$, $a = 13$. Euler: $13^{11} \equiv 1$, a QR. Root $r = 13^{(23+1)/4} = 13^6 \bmod 23 = 6$; check $6^2 = 36 = 23 + 13$ ✓; the other root is $17$. By contrast $5^{11} \equiv 22 \equiv -1 \pmod{23}$, so 5 is a QNR.

**Tonelli–Shanks:** $p = 41$, $a = 5$. $p - 1 = 40 = 5 \cdot 2^3$, so $Q = 5$, $S = 3$. Euler: $5^{20} \equiv 1$ (QR). Non-residue search: $2^{20} \equiv 1$ (2 is a QR), $3^{20} \equiv 40 \equiv -1$, so $z = 3$.

```text
init:  m = 3,  c = 3^5 mod 41 = 38,  t = 5^5 mod 41 = 9,  r = 5^3 mod 41 = 2     (check r² = 4 ≡ a·t = 45 ✓)
iter 1: t = 9, t² = 81 ≡ 40, t⁴ ≡ 1          → i = 2
        b = c^(2^(3−2−1)) = c = 38;  m = 2,  c = 38² ≡ 9,  t = 9·9 = 81 ≡ 40,  r = 2·38 = 76 ≡ 35
iter 2: t = 40, t² ≡ 1                        → i = 1
        b = c^(2^(2−1−1)) = c = 9;   m = 1,  c = 81 ≡ 40, t = 40·40 = 1600 ≡ 1, r = 35·9 = 315 ≡ 28
t = 1 → return r = 28
```
Check $28^2 = 784 = 19 \cdot 41 + 5$ ✓; the other root is $41 - 28 = 13$ ($169 = 4 \cdot 41 + 5$ ✓). The order of $t$ dropped $4 \to 2 \to 1$ — one halving per iteration.

## Complexity
* **Legendre symbol**: $O(\lg p)$ modular multiplications.
* **Tonelli–Shanks**: $O(\lg^2 p)$ worst-case modular multiplications (finding non-residue $z$ takes $O(1)$ expected trials since half of $\mathbb{Z}_p^*$ are non-residues).

The initial exponentiations cost $O(\lg p)$ multiplications; each of at most $S \le \lg p$ iterations uses up to $2m$ squarings (finding $i$, computing $b$), so the loop is $O(S^2)$ — the worst case is $p - 1$ divisible by a large power of 2. A *random* $z$ is a QNR with probability exactly $1/2$. Faster Legendre symbols use quadratic reciprocity (the Jacobi symbol) in a Euclid-like loop (companion material).

## When to use it
Essential in elliptic curve point decompression, quadratic sieve / number field sieve factorization (beyond [Pollard rho](#/pollard_rho)), and cryptographic zero-knowledge / Rabin cryptosystems.

**Composite moduli.** For $n = pq$, roots mod $p$ and mod $q$ combine by the [CRT](#/chinese_remainder) into four roots mod $n$. Without the factorization this is as hard as factoring: roots $x \not\equiv \pm y$ of the same square give the factor $\gcd(x - y, n)$ (as in [Miller–Rabin](#/miller_rabin)) — the basis of the Rabin cryptosystem.

## In this implementation
`legendre_symbol` and `mod_sqrt` validate every element modulo every prime $p \le 200$ exhaustively and sample residues for all primes up to $1000$, confirming both $\pm r$ roots square back to $a \bmod p$.

The Python `mod_sqrt(a, p)` returns `None` for a non-residue, `0` for $a \equiv 0$, $a$ itself for $p = 2$, uses $a^{(p+1)/4}$ when $p \equiv 3 \pmod 4$, and otherwise runs the loop above with the smallest non-residue $z \ge 2$; it returns one root $r$ (the caller takes $p - r$ for the other).

## Exam traps
* Euler's criterion requires $p$ **prime** (and odd); modulo a composite, $a^{(n-1)/2}$ says nothing reliable about squares.
* $a \equiv 0$ is neither a QR nor a QNR; its Legendre symbol is $0$ and its only root is $0$.
* The shortcut $a^{(p+1)/4}$ works only for $p \equiv 3 \pmod 4$ and only if $a$ is a QR — applied to a QNR it returns a root of $-a$, so always verify $r^2 \equiv a$.
* Every QR has **two** roots $\pm r$; both are valid answers.

## Practice problems
1. List the quadratic residues modulo 13 and verify Euler's criterion for $a = 3$ and $a = 5$.
   **Solution.** Squares of $1..6$: $1, 4, 9, 16 \equiv 3, 25 \equiv 12, 36 \equiv 10$, so QRs $= \{1, 3, 4, 9, 10, 12\}$ — $(13-1)/2 = 6$ of them. $3^6 = 729 = 56 \cdot 13 + 1 \equiv 1$ ✓ (QR). $5^6 = 15625 = 1201 \cdot 13 + 12 \equiv -1$ ✓ (QNR).

2. Find all $x$ with $x^2 \equiv 2 \pmod{23}$.
   **Solution.** $23 \equiv 3 \pmod 4$. Euler: $2^{11} = 2048 = 89 \cdot 23 + 1 \equiv 1$, so 2 is a QR. $r = 2^{6} = 64 \equiv 18$; check $18^2 = 324 = 14 \cdot 23 + 2$ ✓. Roots $\{5, 18\}$ ($5^2 = 25 \equiv 2$ ✓).

3. Prove that $\left(\frac{ab}{p}\right) = \left(\frac{a}{p}\right)\left(\frac{b}{p}\right)$, and deduce that the product of two non-residues is a residue.
   **Solution.** By Euler's criterion, $\left(\frac{ab}{p}\right) \equiv (ab)^{(p-1)/2} = a^{(p-1)/2}\, b^{(p-1)/2} \equiv \left(\frac{a}{p}\right)\left(\frac{b}{p}\right) \pmod p$; both sides are in $\{0, \pm 1\}$ and $p > 2$, so congruence implies equality. For two QNRs, $(-1)(-1) = +1$.

4. Show that $x^2 \equiv -1 \pmod p$ (odd prime $p$) is solvable iff $p \equiv 1 \pmod 4$, and solve it for $p = 13$.
   **Solution.** Euler: $\left(\frac{-1}{p}\right) \equiv (-1)^{(p-1)/2}$, which is $+1$ iff $(p-1)/2$ is even iff $p \equiv 1 \pmod 4$. For $p = 13$: $-1 \equiv 12$, and $5^2 = 25 \equiv 12$, so $x \in \{5, 8\}$.

5. Run Tonelli–Shanks for $a = 3$, $p = 73$.
   **Solution.** $72 = 9 \cdot 2^3$, $Q = 9$, $S = 3$. $3^{36} \equiv 1$ (QR). $z$: $2^{36} \equiv 1$, $3^{36} \equiv 1$, $4$ is a square, $5^{36} \equiv 72 \equiv -1$, so $z = 5$. Init: $m = 3$, $c = 5^9 \equiv 10$, $t = 3^9 \equiv 46$, $r = 3^5 \equiv 24$. $t^2 \equiv 72$, $t^4 \equiv 1$, so $i = 2$; $b = c^{2^0} = 10$; $c = 100 \equiv 27$, $t = 46 \cdot 27 = 1242 \equiv 1$, $r = 240 \equiv 21$. Stop: $21^2 = 441 = 6 \cdot 73 + 3$ ✓; roots $\{21, 52\}$.
