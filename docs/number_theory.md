# Number-Theoretic Algorithms

## Introduction
Before public-key cryptography existed, number theory was considered the purest, least "practical" branch of mathematics. Today, every HTTPS handshake, SSH login, and digital signature runs directly on **Chapter 31 of CLRS** (`Ch. 33` in 1e). Here, the input size isn't the *value* of a number $n$, it is the **number of bits $\beta = \lg n$**—meaning an $O(\sqrt{n}) = O(2^{\beta/2})$ loop takes centuries on a 2048-bit key, while an $O(\beta^3)$ modular algorithm finishes in microseconds!

**Learning outcomes.** After this chapter you should be able to:
- measure number-theoretic algorithms in **bit operations** and tell polynomial from pseudo-polynomial running times;
- compute gcds, Bézout coefficients and modular inverses, and prove Euclid's algorithm correct and $O(\beta)$ steps (Lamé);
- reason with the groups $\mathbb{Z}_n$ and $\mathbb{Z}_n^*$: Lagrange, Euler, Fermat, orders, primitive roots, square roots of 1;
- solve $ax \equiv b \pmod n$ and systems of congruences (CRT), and compute $a^b \bmod n$ by repeated squaring;
- build RSA keys, encrypt/decrypt/sign, and prove RSA correct;
- explain why Fermat's test fails on Carmichael numbers and why Miller–Rabin errs with probability $\le 2^{-s}$; describe Pollard's rho and its $\Theta(\sqrt p)$ heuristic cost.

## What Problem Is It Solving?
- **Fast greatest common divisors & modular inverses:** Compute $\gcd(a,b)$ and solve $ax \equiv b \pmod n$ in polynomial bit-time ([Euclid's GCD](#/euclid_gcd), [Extended Euclid](#/extended_euclid), [Modular Linear Equations](#/modular_linear_equations), [Chinese Remainder Theorem](#/chinese_remainder)).
- **Arithmetic on astronomically huge numbers:** Compute $a^b \bmod n$ when $b$ has hundreds of digits without ever overflowing ([Modular Exponentiation](#/modular_exponentiation)), test perfect powers ([Perfect-Power Test](#/perfect_power)), or take modular square roots ([Quadratic Residues & Tonelli-Shanks](#/quadratic_residues)).
- **Encrypting & signing without a shared secret:** Generate primes, encrypt, and sign messages ([RSA Cryptosystem](#/rsa)).
- **Testing primality vs. factoring integers:** Tell whether a 1024-bit number is prime in milliseconds, versus breaking it into prime factors ([Fermat & Miller-Rabin](#/miller_rabin), [Carmichael Numbers](#/carmichael_pseudoprimes), [Pollard's Rho](#/pollard_rho)).

The structural theory behind all of them lives in [Modular Groups](#/modular_groups) and [Euler's Totient](#/euler_totient).

```mermaid
flowchart LR
  KEY["Cryptography Asymmetric Gap"] --> EASY["Easy in O(lg³ n) bit ops:\nEuclid GCD · ModExp · Miller-Rabin · RSA"]
  KEY --> HARD["No known poly-time classical algorithm:\nInteger Factorization (Pollard Rho is O(n^{1/4}))"]
```

## Algorithms & Trade-Offs

| Problem / Comparison | Time Complexity ($\beta = \lg n$ bits) | Reliability / Catch | Key Trade-Off |
|---|---|---|---|
| **Trial Division** vs. [Euclid's GCD](#/euclid_gcd) | $O(\sqrt{n})$ vs. **$O(\lg n)$** divisions | Exact | Trial division scales exponentially in bit-length $\beta$; Euclid's GCD shrinks numbers at least as fast as Fibonacci ratios (Lamé's theorem). |
| [Extended Euclid](#/extended_euclid) vs. Fermat Inverse | $O(\lg n)$ vs. $O(\lg p)$ mod-muls | Extended Euclid works for **any** $\gcd(a,n)=1$; $a^{p-2} \bmod p$ needs prime $p$ | Extended Euclid works on composite moduli (like RSA's $\phi(n)$); $a^{p-2} \bmod p$ is handy when $p$ is prime and you already have `mod_pow`. |
| **Fermat Test** vs. [Miller-Rabin](#/miller_rabin) | Both $O(s \lg^3 n)$ for $s$ witnesses | Fermat fails completely on [Carmichael Numbers](#/carmichael_pseudoprimes)! | Carmichael numbers like `561` pass Fermat's test for *every* coprime base; Miller-Rabin adds square-root-of-1 checks so that for **every** odd composite at least $3/4$ of the bases are witnesses (error $\le 4^{-s}$). |
| [Miller-Rabin](#/miller_rabin) (Primality) vs. [Pollard's Rho](#/pollard_rho) (Factoring) | Polynomial $O(\lg^3 n)$ vs. Exponential $O(n^{1/4})$ | Probabilistic | **Asymmetry of primes:** Proving a 2048-bit number is composite/prime is easy; actually *finding* its factors via Pollard's rho is infeasible at RSA key sizes—that gap is why RSA works! |
| **Naive Loop** vs. [Modular Exponentiation](#/modular_exponentiation) | $\Theta(b)$ vs. **$\Theta(\lg b)$** multiplications | Exact | Repeated squaring turns $2^{1000}$-step loops into ~1000 squarings. |
| [Chinese Remainder Theorem](#/chinese_remainder) | $O(k^2 + k \lg n)$ | Coprime moduli (generalized via Extended Euclid) | Splits arithmetic modulo huge $N = p \cdot q$ into tiny independent operations modulo $p$ and $q$ (gives a ~4× speedup for RSA decryption!). |

## Quick Rules of Thumb for CS Students
- **Input size in number theory is $\lg n$, not $n$:** An algorithm running in $\Theta(n)$ time is *exponential* in the number of input digits! Always aim for $O(\text{poly}(\lg n))$.
- **Watch out for integer overflow:** Computing `(a * b) % m` on 64-bit integers overflows if $a, b < 2^{64}$—promote intermediate products to `u128` before taking `% m`.
- **Primality is in P, Factoring is believed hard:** You don't need to factor a number just to know it's composite ([Miller-Rabin](#/miller_rabin) proves compositeness without ever finding a factor!).

## How the pieces depend on each other

```mermaid
flowchart TB
  DIV["Divisibility, division theorem"] --> GCD["Euclid gcd"]
  GCD --> EXT["Extended Euclid (Bézout, inverses)"]
  EXT --> LIN["ax ≡ b (mod n)"]
  EXT --> CRT["Chinese remainder theorem"]
  GRP["Groups Z_n, Z_n*: Lagrange"] --> EUL["Euler / Fermat, orders, φ(n)"]
  CRT --> EUL
  EUL --> POW["Repeated squaring a^b mod n"]
  POW --> RSA["RSA"]
  EXT --> RSA
  CRT --> RSA
  POW --> MR["Fermat test → Miller–Rabin"]
  GRP --> MR
  MR --> RSA
  MR --> RHO["Pollard rho factoring"]
  GCD --> RHO
```

## Foundations: divisibility, primes and gcd
- **Divisibility.** $d \mid a$ iff $a = kd$ for some integer $k$. Every $a$ has the *trivial divisors* 1 and $a$. A **prime** is an integer $p > 1$ whose only positive divisors are 1 and $p$; an integer $> 1$ that is not prime is **composite**; 1 is neither.
- **Division theorem.** For any integer $a$ and positive $n$ there are unique $q = \lfloor a/n \rfloor$, $r = a \bmod n$ with $a = qn + r$, $0 \le r < n$. Note $a \bmod n \ge 0$ even for negative $a$ (many languages' `%` disagree for negative operands).
- **Residue classes.** $a \equiv b \pmod n$ iff $n \mid a - b$; the classes $[0]_n, \dots, [n-1]_n$ form $\mathbb{Z}_n$.
- **gcd as a linear combination.** For $a, b$ not both 0, $\gcd(a,b)$ is the smallest positive element of $\{ax + by\}$. Corollaries: every common divisor divides the gcd; $\gcd(an, bn) = n \gcd(a,b)$ for $n > 0$; if $n \mid ab$ and $\gcd(a, n) = 1$ then $n \mid b$.
- **Primes and products.** If $p$ is prime and $p \mid ab$, then $p \mid a$ or $p \mid b$. From this follows **unique factorization**: every integer $> 1$ is a product of primes in exactly one way up to order.
- **Prime number theorem.** $\pi(n)$, the number of primes $\le n$, satisfies $\pi(n) \sim n / \ln n$. A random integer near $n$ is prime with probability about $1/\ln n$, which makes random prime generation cheap.

## Measuring cost: bit complexity
For $\beta$-bit operands, schoolbook addition costs $O(\beta)$ bit operations, and multiplication, division and $\bmod$ cost $O(\beta^2)$. So the number of *arithmetic operations* tells you the cost once you multiply by $O(\beta^2)$:

| Task | Arithmetic ops | Bit ops |
|---|---|---|
| gcd / extended gcd | $O(\beta)$ | $O(\beta^2)$ with careful accounting, $O(\beta^3)$ naively |
| $a^b \bmod n$ (all $\beta$ bits) | $\le 2\beta$ multiplications | $O(\beta^3)$ |
| one Miller–Rabin round | $O(\beta)$ | $O(\beta^3)$ |
| trial division | up to $\sqrt n = 2^{\beta/2}$ | exponential |
| Pollard rho (heuristic) | $\approx \sqrt p \le 2^{\beta/4}$ | exponential |

An algorithm is "efficient" here only if it is polynomial in $\beta$. An algorithm polynomial in the *value* $n$ is called **pseudo-polynomial** and is exponential in the input length.

## Modular arithmetic as group theory
- **Groups.** $(\mathbb{Z}_n, +_n)$ is a finite abelian group of order $n$; $(\mathbb{Z}_n^*, \cdot_n)$, the residues coprime to $n$, is a finite abelian group of order $\phi(n)$. Inverses in $\mathbb{Z}_n^*$ come from extended Euclid.
- **Totient.** $\phi(n) = n \prod_{p \mid n} (1 - 1/p)$; $\phi(p) = p - 1$; $\phi(pq) = (p-1)(q-1)$ ([Euler's Totient](#/euler_totient)).
- **Lagrange.** The order of a subgroup divides the order of the group, so a proper subgroup has at most half the elements — the single counting fact behind every "at least half the bases are witnesses" argument.
- **Orders.** $\operatorname{ord}(a)$ is the least $t > 0$ with $a^t \equiv 1$; $a^i \equiv a^j$ iff $i \equiv j \pmod{\operatorname{ord}(a)}$, and $\operatorname{ord}(a) \mid \phi(n)$.
- **Euler's theorem:** $a^{\phi(n)} \equiv 1 \pmod n$ for $a \in \mathbb{Z}_n^*$. **Fermat's little theorem:** $a^{p-1} \equiv 1 \pmod p$ for prime $p \nmid a$.
- **Primitive roots.** $\mathbb{Z}_n^*$ is cyclic iff $n \in \{1, 2, 4, p^e, 2p^e\}$ for odd primes $p$. With a generator $g$, every unit is $g^x$ for a unique $x \bmod \phi(n)$ (its **discrete logarithm**), and $g^x \equiv g^y$ iff $x \equiv y \pmod{\phi(n)}$ ([Modular Groups](#/modular_groups)).
- **Square roots of 1.** Modulo an odd prime power, $x^2 \equiv 1$ has only the roots $\pm 1$. So a *nontrivial* square root of 1 modulo $n$ proves $n$ composite (and even yields a factor $\gcd(x-1, n)$).

## Solving congruences
- **Linear congruences** ([Modular Linear Equations](#/modular_linear_equations)). With $d = \gcd(a, n) = ax' + ny'$: $ax \equiv b \pmod n$ is solvable iff $d \mid b$; then it has exactly $d$ solutions $x_0 + i(n/d)$, $i = 0, \dots, d-1$, with $x_0 = x'(b/d) \bmod n$. The reason: the multiples of $a$ in $\mathbb{Z}_n$ form the subgroup $\langle d \rangle$ of size $n/d$.
- **Chinese remainder theorem** ([CRT](#/chinese_remainder)). For pairwise coprime $n_1, \dots, n_k$ with product $n$, $\mathbb{Z}_n \cong \mathbb{Z}_{n_1} \times \dots \times \mathbb{Z}_{n_k}$ as rings, and $x = \sum a_i m_i (m_i^{-1} \bmod n_i) \bmod n$ with $m_i = n/n_i$. Non-coprime moduli merge iff $\gcd(n_1,n_2) \mid a_2 - a_1$, uniquely mod $\operatorname{lcm}$.
- **Quadratic congruences** ([Quadratic Residues](#/quadratic_residues)). Modulo an odd prime, exactly half the units are squares; Euler's criterion $a^{(p-1)/2} \equiv \left(\frac{a}{p}\right)$ decides which, and Tonelli–Shanks finds the roots.

## Powers and the RSA cryptosystem
[Repeated squaring](#/modular_exponentiation) computes $a^b \bmod n$ with one squaring per bit of $b$ and one extra multiplication per 1-bit, keeping every intermediate below $n^2$; the invariant is $d = a^{c} \bmod n$ for the prefix $c$ of $b$ read so far.

[RSA](#/rsa): choose primes $p \ne q$, $n = pq$, $e$ coprime to $\phi(n)$, $d = e^{-1} \bmod \phi(n)$; publish $(e, n)$. Then $P(M) = M^e \bmod n$ and $S(C) = C^d \bmod n$ are inverse permutations of $\mathbb{Z}_n$, proven by Fermat modulo $p$ and $q$ separately (including the case $p \mid M$) and the CRT. Security rests on the presumed hardness of factoring; knowing $\phi(n)$ or $d$ is as good as knowing $p, q$. Textbook RSA is deterministic and malleable, so real systems add randomized padding.

## Primality testing and factoring
- **Fermat test.** Composite $n$ with $a^{n-1} \equiv 1$ is a base-$a$ pseudoprime (341 for base 2). For non-Carmichael composites at least half the units are Fermat witnesses (the liars form a proper subgroup), but [Carmichael numbers](#/carmichael_pseudoprimes) — characterized by Korselt: squarefree with $(p-1) \mid (n-1)$ for all $p \mid n$ — fool every coprime base.
- **Miller–Rabin.** Write $n - 1 = 2^t u$ with $u$ odd; examine $a^u, a^{2u}, \dots, a^{2^t u}$. A base is a witness if the last value is not 1 or a nontrivial square root of 1 appears. Every odd composite has at least $(n-1)/2$ witnesses (sharper: $3(n-1)/4$), so $s$ rounds err with probability $\le 2^{-s}$, and only on composites.
- **Factoring.** Trial division is $\Theta(\sqrt n)$. [Pollard's rho](#/pollard_rho) iterates $x \mapsto x^2 + c \bmod n$; its shadow modulo the smallest prime factor $p$ cycles after $\Theta(\sqrt p)$ steps (birthday paradox), detected by Floyd's tortoise-and-hare and $\gcd(|x - y|, n)$. Expected $O(n^{1/4})$ steps heuristically; sub-exponential sieves exist; no polynomial classical algorithm is known. Remove [perfect powers](#/perfect_power) first.

**Edition notes.** The chapter is Chapter 33 in the 1st edition and Chapter 31 in the 2nd–4th. As noted on the [Pollard rho](#/pollard_rho) page, the integer-factorization section was dropped in the 4th edition; the rest (gcd, modular arithmetic, CRT, powers, RSA, primality testing) is common to all editions.

## Common mistakes / exam traps
1. **Pseudo-polynomial is not polynomial.** $O(n)$ or $O(\sqrt n)$ loops over the *value* are exponential in $\beta$.
2. **Inverse modulo the wrong number.** RSA's $d$ inverts $e$ modulo $\phi(n)$; CRT inverts $m_i$ modulo $n_i$.
3. **Dividing a congruence by a non-unit.** $ax \equiv ay \pmod n$ implies $x \equiv y$ only when $\gcd(a, n) = 1$; otherwise $x \equiv y \pmod{n/\gcd(a,n)}$.
4. **Applying Euler/Fermat without coprimality** ($2^4 \not\equiv 1 \pmod{10}$), or reducing exponents mod $n$ instead of mod $\phi(n)$.
5. **Confusing the error side.** Fermat and Miller–Rabin never call a prime composite; they can call a composite prime.
6. **Thinking Fermat's error bound holds for all composites.** It fails exactly for Carmichael numbers; Miller–Rabin's bound holds for all.
7. **Forgetting $\pm$ and multiplicity.** $x^2 \equiv 1$ has $2^k$ roots modulo a product of $k$ distinct odd primes; every QR mod $p$ has two roots.
8. **Pollard rho's cost** depends on the smallest prime factor, and the bound is heuristic.
9. **$\phi(p^k) = p^k - p^{k-1}$**, not $(p-1)^k$; multiplicativity needs coprime arguments.
10. **Lamé's worst case** is consecutive Fibonacci numbers.

## Cheat sheet

| Fact / algorithm | Statement | Cost ($\beta$ bits) |
|---|---|---|
| Euclid | $\gcd(a,b) = \gcd(b, a \bmod b)$, $\gcd(a,0)=a$ | $\le \log_\varphi b + O(1) \approx 1.44\beta$ steps |
| Extended Euclid | $(d,x,y) = (d, y', x' - \lfloor a/b \rfloor y')$ | same as Euclid |
| Inverse | $a^{-1} \bmod n$ exists iff $\gcd(a,n)=1$ | $O(\beta)$ ops |
| $ax \equiv b \pmod n$ | solvable iff $d \mid b$; $d$ solutions spaced $n/d$ | $O(\beta + d)$ ops |
| CRT | $x = \sum a_i m_i (m_i^{-1} \bmod n_i)$ | $O(k)$ inverses + big-number ops |
| Totient | $\phi(n) = n\prod_{p\mid n}(1-1/p)$; $\sum_{d \mid n}\phi(d) = n$ | $O(\sqrt n)$ by trial division |
| Euler / Fermat | $a^{\phi(n)} \equiv 1$; $a^{p-1} \equiv 1$ | — |
| Repeated squaring | $\lfloor \lg b\rfloor + 1$ squarings + popcount$(b)$ mults | $O(\beta^3)$ |
| RSA | $ed \equiv 1 \pmod{\phi(n)}$, $M^{ed} \equiv M \pmod n$ | enc $O(\beta^2)$ (small $e$), dec $O(\beta^3)$ |
| Euler's criterion | $\left(\frac{a}{p}\right) \equiv a^{(p-1)/2}$; root $a^{(p+1)/4}$ if $p \equiv 3 \pmod 4$ | $O(\beta^3)$ |
| Miller–Rabin | witness: final $\ne 1$ or nontrivial $\sqrt 1$; error $\le 2^{-s}$ ($4^{-s}$) | $O(s\beta^3)$ |
| Korselt | Carmichael ⇔ composite, squarefree, $(p-1)\mid(n-1)$ | — |
| Pollard rho | $\gcd(\lvert x_i - x_{2i}\rvert, n)$; $\approx 1.25\sqrt p$ steps | $O(n^{1/4})$ heuristic |
| Perfect power | test $k \le \lfloor \lg n \rfloor$, integer $k$-th roots by binary search | poly$(\beta)$ |
| Prime density | $\pi(n) \sim n/\ln n$ | — |

## Practice problems
1. **Bit complexity.** A program tests primality of a 64-bit $n$ by trial division up to $\sqrt n$. How many divisions in the worst case, and is the algorithm polynomial?
   **Solution.** $\sqrt{2^{64}} = 2^{32} \approx 4.3 \times 10^9$ divisions for a prime near $2^{64}$. As a function of the input length $\beta = 64$ this is $2^{\beta/2}$ — exponential, hence not polynomial; doubling the key length squares the work. Miller–Rabin with the 12 fixed bases uses about $12 \cdot 2 \cdot 64 \approx 1500$ multiplications.

2. **Lamé.** What is the largest number of division steps EUCLID can take on inputs $1 \le b < a < 1000$?
   **Solution.** The worst inputs are consecutive Fibonacci numbers; the largest pair below 1000 is $(F_{16}, F_{15}) = (987, 610)$, which takes $14$ steps (EUCLID$(F_{k+1}, F_k)$ makes $k - 1$ recursive calls; here $k = 15$). Upper bound: the induction behind Lamé's theorem shows that $k$ recursive calls force $a \ge F_{k+2}$; since $a < 1000 < F_{17} = 1597$, we get $k + 2 \le 16$, i.e. $k \le 14$. So the answer is $14$ (an exhaustive search over all pairs agrees).

3. **Linear congruence.** Solve $35x \equiv 10 \pmod{50}$.
   **Solution.** EXTENDED-EUCLID$(35, 50) = (5, 3, -2)$: $105 - 100 = 5$. $5 \mid 10$, so there are 5 solutions. $x_0 = 3 \cdot (10/5) = 6$, spacing $50/5 = 10$: $\{6, 16, 26, 36, 46\}$. Check: $35 \cdot 6 = 210 = 4\cdot 50 + 10$ ✓.

4. **CRT + Fermat.** Compute $3^{1000000} \bmod 35$.
   **Solution.** Mod 5: $3^4 \equiv 1$ and $4 \mid 10^6$, so $\equiv 1$. Mod 7: $3^6 \equiv 1$ and $10^6 \equiv 4 \pmod 6$, so $\equiv 3^4 = 81 \equiv 4$. Solve $x \equiv 1 \pmod 5$, $x \equiv 4 \pmod 7$: candidates $4, 11, 18, \dots$; $11 \equiv 1 \pmod 5$ ✓. Answer $11$.

5. **RSA end to end.** Use $p = 29$, $q = 37$, $e = 5$. Find $d$, encrypt $M = 1000$, and confirm decryption.
   **Solution.** $n = 1073$, $\phi = 28 \cdot 36 = 1008$, $\gcd(5, 1008) = 1$. $1008 = 201 \cdot 5 + 3$, $5 = 1\cdot 3 + 2$, $3 = 1 \cdot 2 + 1$ ⇒ $1 = 3 - 2 = 2\cdot 3 - 5 = 2(1008 - 201\cdot 5) - 5 = 2\cdot 1008 - 403 \cdot 5$, so $d \equiv -403 \equiv 605$ (check $5 \cdot 605 = 3025 = 3 \cdot 1008 + 1$). $C = 1000^5 \bmod 1073 = 889$, and $889^{605} \bmod 1073 = 1000$ ✓ (verified by computer).

6. **Miller–Rabin and factoring.** For $n = 65$, run WITNESS with $a = 8$ and $a = 14$. What do you learn?
   **Solution.** $64 = 2^6 \cdot 1$, so $u = 1$, $t = 6$. $a = 8$: $8, 64, 1, 1, \dots$ — the first 1 follows $64 = n - 1$, so 8 is a strong liar. $a = 14$: $14^2 = 196 = 3\cdot 65 + 1$, so 14 is a nontrivial square root of 1: witness, $n$ is composite, and $\gcd(13, 65) = 13$, $\gcd(15, 65) = 5$ give $65 = 5 \cdot 13$.

7. **Discrete logs and Diffie–Hellman.** Public prime $p = 23$ and primitive root $g = 5$. Alice picks secret $a = 6$, Bob $b = 15$. Compute the exchanged values and the shared key.
   **Solution.** Alice sends $A = 5^6 \bmod 23 = 8$; Bob sends $B = 5^{15} \bmod 23 = 19$. Alice computes $B^a = 19^6 \bmod 23 = 2$; Bob computes $A^b = 8^{15} \bmod 23 = 2$. Shared key $2 = g^{ab}$. An eavesdropper sees $8$ and $19$ and would need a discrete logarithm.

8. **Carmichael.** Show that $2821$ is a Carmichael number, and explain why Miller–Rabin still catches it with probability $\ge 1/2$ per round.
   **Solution.** $2821 = 7 \cdot 13 \cdot 31$ is squarefree and $2820 = 2^2 \cdot 3 \cdot 5 \cdot 47$ is divisible by $6$, $12$ and $30$, so Korselt applies. Miller–Rabin's bound does not depend on Fermat witnesses: in the Carmichael case the non-witnesses lie in the proper subgroup $\{x : x^{2^j u} \equiv \pm 1\}$, which has at most half the units.

9. **Expected work to generate a prime.** Roughly how many random odd 512-bit candidates must be tested to find a prime, and what is the expected cost in multiplications with $s = 20$ Miller–Rabin rounds per survivor?
   **Solution.** Density of primes near $2^{512}$ is $1/\ln 2^{512} \approx 1/355$; among odd numbers it doubles, so about $177$ candidates. Composites are almost always rejected in the first round ($\approx 2 \cdot 512$ multiplications each); the final prime costs $20$ rounds. Total roughly $177 \cdot 1024 + 20 \cdot 1024 \approx 2 \times 10^5$ multiplications of 512-bit numbers — milliseconds.

10. **Why trial division stops at $\sqrt n$.** Prove that every composite $n$ has a prime factor $\le \sqrt n$, and deduce that Pollard's rho is expected to need $O(n^{1/4})$ steps.
    **Solution.** If $n = ab$ with $1 < a \le b$, then $a^2 \le ab = n$, so $a \le \sqrt n$, and any prime factor of $a$ is $\le \sqrt n$. Rho's heuristic cost is $\Theta(\sqrt p)$ for the smallest prime factor $p$; with $p \le \sqrt n$ this is $O(n^{1/4})$.
