# k-Universal Hashing and Carter–Wegman Authentication

## What it is
A hash family $\mathcal{H} = \{h : U \to \{0,\dots,m-1\}\}$ is **$k$-universal** ($k$-wise independent) if for any $k$ distinct keys $x_1,\dots,x_k$ and any outputs $y_1,\dots,y_k$, a uniformly chosen $h \in \mathcal{H}$ satisfies
$$\Pr_{h}\bigl[h(x_1)=y_1 \wedge \dots \wedge h(x_k)=y_k\bigr] = \frac{1}{m^k}.$$
Extending [universal hashing](#/hash_functions), this construction builds arbitrary $k$-universal families via degree-$(k-1)$ polynomials over $\mathrm{GF}(p)$ and applies 2-universality to **Carter–Wegman one-time message authentication**.

**Related notions.** A family is **universal** if $\Pr[h(x)=h(y)] \le 1/m$ for every pair $x \ne y$; this weaker property is all that [chaining](#/chained_hash_table) and [perfect hashing](#/perfect_hashing) need. A 2-universal (also called *strongly universal* or *pairwise independent*) family is universal, since $\Pr[h(x)=h(y)] = \sum_{v} \Pr[h(x)=v \wedge h(y)=v] = m \cdot \frac1{m^2}$. Equivalently, $k$-universality says the values $h(x_1),\dots,h(x_k)$ are **independent and each uniform**.

**Learning outcomes.**
* Distinguish universal, 2-universal and $k$-universal families.
* Prove that random degree-$(k-1)$ polynomials over $\mathbb Z_p$ form a $k$-universal family.
* Compute and verify Carter–Wegman tags, and bound the probability of a forgery.

## How it works
* **Polynomial evaluation (`PolyHash`)**: Pick prime $p \ge |U|$ and coefficients $a_0,\dots,a_{k-1} \in \mathbb{Z}_p$ uniformly at random. Evaluate $h_a(x) = \bigl(\sum_{j=0}^{k-1} a_j x^j\bigr) \bmod p$ via Horner's rule using `u128` modular arithmetic to eliminate overflow. Because a nonzero polynomial of degree $k-1$ over a field is uniquely determined by $k$ evaluation points (Lagrange interpolation), all $p^k$ tuples $(h_a(x_1),\dots,h_a(x_k))$ occur with identical probability $1/p^k$.
* **Carter–Wegman MAC (`cw_authenticate`, `cw_verify`)**: Given a secret strongly 2-universal key $h_a$ and a per-message secret pad $r \in \mathbb{Z}_p$, emit `(tag = (h_a(m) + r) mod p)`. Even after seeing $(m_1, \text{tag}_1)$, any distinct message $m_2$'s tag remains uniformly distributed over $\mathbb{Z}_p$.

```mermaid
flowchart LR
  Msg["Message x"] --> Horner["Horner eval h_a(x) mod p"]
  Pad["One-time pad r"] --> Add["tag = (h_a(x) + r) mod p"]
  Horner --> Add
```

### Pseudocode

```text
POLY-HASH(a[0..k−1], x, p)          // Horner's rule, O(k)
  acc = 0
  for j = k − 1 downto 0: acc = (acc · x + a[j]) mod p
  return acc

CW-TAG(key a, pad r, message m):     tag = (POLY-HASH(a, m, p) + r) mod p
CW-VERIFY(key a, pad r, m, tag):     return CW-TAG(a, r, m) = tag
```

## Why it works
**Theorem.** For prime $p$ and distinct $x_1,\dots,x_k \in \mathbb Z_p$, the map $a = (a_0,\dots,a_{k-1}) \mapsto (h_a(x_1),\dots,h_a(x_k))$ is a bijection $\mathbb Z_p^k \to \mathbb Z_p^k$. Hence with $a$ uniform the family is $k$-universal with $m = p$.

*Proof.* The map is linear: $y = Va$ with the Vandermonde matrix $V_{ij} = x_i^{\,j}$. Its determinant is $\prod_{i<j}(x_j - x_i)$, a product of nonzero elements of the field $\mathbb Z_p$, hence nonzero, so $V$ is invertible. For each target $y$ there is exactly one $a = V^{-1}y$, i.e. one polynomial of degree $< k$ through the $k$ points (Lagrange interpolation constructs it). Since there are $p^k$ equally likely coefficient vectors, $\Pr[h_a(x_i) = y_i\ \forall i] = 1/p^k$. ∎

The field matters: modulo a composite number, differences $x_j - x_i$ may be non-invertible and uniformity fails. Reducing further to a smaller range, $h(x) \bmod m$ with $m < p$, is only *approximately* uniform (some residues get $\lceil p/m\rceil$ preimages, others $\lfloor p/m\rfloor$).

**Forgery bound for the MAC.** Use $k = 2$: $h(x) = a_0 + a_1 x$ with secret $(a_0, a_1, r)$ uniform. After seeing $(m, t)$ with $t = a_0 + a_1 m + r$, an adversary who outputs $(m', t')$, $m' \ne m$, succeeds iff
$$t' = a_0 + a_1 m' + r = t + a_1 (m' - m).$$
Given $t$, the value $a_1$ is still uniform (the observation fixes only $a_0 + r$ in terms of $a_1$), and $m' - m \ne 0$ is invertible, so $t + a_1(m'-m)$ is uniform over $\mathbb Z_p$: success probability exactly $1/p$, no matter how much computing power the adversary has (*information-theoretic* security). Each pad must be used **once**; the hash key may be reused with fresh pads.

**Cost.** Key: $k$ coefficients ($O(k)$ words); evaluation: $k-1$ multiplications and additions mod $p$.

## Worked example
**2-universality over $\mathbb Z_{11}$.** For keys $x_1 = 2$, $x_2 = 5$ and targets $(3, 6)$, solve $a_0 + 2a_1 \equiv 3$, $a_0 + 5a_1 \equiv 6$: subtracting, $3a_1 \equiv 3$, so $a_1 = 1$ and $a_0 = 1$. Exactly one of the $121$ functions, $h(x) = 1 + x$, hits $(3, 6)$: probability $1/121 = 1/p^2$. (The implementation's tests check every pair over $\mathrm{GF}(11)$ this way.)

**3-universality over $\mathbb Z_5$.** For keys $1, 2, 4$ and targets $(3, 0, 2)$, the unique solution among the $125$ quadratics is $h(x) = 2 + 3x + 3x^2$: $h(1) = 8 \equiv 3$, $h(2) = 20 \equiv 0$, $h(4) = 62 \equiv 2$ ✓.

**A Carter–Wegman tag.** $p = 11$, secret key $h(x) = 4 + 7x$, pad $r = 5$, message $m = 3$: $h(3) = 25 \equiv 3$, tag $= 3 + 5 = 8$. The receiver recomputes 8 and accepts. The correct tag for $m' = 8$ would be $h(8) + 5 = 65 \equiv 10$, but from the adversary's view $t' = 8 + 5a_1$ is uniform over $\mathbb Z_{11}$ because $a_1$ is unknown: any guess is right with probability $1/11$.

## Complexity
* **Key size & evaluation**: $O(k)$ words of storage and $O(k)$ modular multiplications/additions per hash.
* **MAC tag & verification**: $O(1)$ for fixed $k = 2$.

## When to use it
Use degree-$(k-1)$ polynomial hashing whenever randomized data structures require stronger than pairwise independence (e.g. $5$-independent linear probing or count-sketch moments), and Carter–Wegman tags when authenticating messages under shared one-time pads.

Deployed MACs such as Poly1305 and GCM's GHASH follow the same "universal hash + one-time mask" pattern (companion material), but they treat the *message* as the polynomial's coefficients and the key as the evaluation point, which gives an almost-universal family with collision probability about (message length)/$p$.

## In this implementation
`PolyHash`, `strongly_2_universal`, `cw_authenticate`, and `cw_verify` verify exact $1/p^2$ joint uniformity across every pair $(x,y)$ over $\mathrm{GF}(11)$, exact $1/p^3$ 3-wise independence over $\mathrm{GF}(5)$, and information-theoretic tag unpredictability on tampered messages.

`strongly_2_universal` computes $((ax + b) \bmod p) \bmod m$, which is exactly 2-universal only when $m = p$; the demo's MAC uses $p = 2^{31} - 1$ and a degree-2 key.

## Exam traps
* "Universal" ($\Pr[\text{collision}] \le 1/m$) is weaker than "2-universal" (exact joint uniformity); don't swap them.
* $k$-universal needs $k$ random coefficients (degree $k-1$), not degree $k$.
* Work modulo a **prime**; the Vandermonde argument needs every nonzero difference to be invertible.
* Forcing $a_1 \ne 0$ breaks 2-universality: then $h(x) = h(y)$ can never happen for $x \ne y$, so $\Pr[h(x)=v \wedge h(y)=v] = 0 \ne 1/p^2$.
* The MAC's $1/p$ bound holds only if each pad is used for **one** message.

## Practice problems
1. How many functions does the family with $p = 7$, $k = 3$ contain, and what is $\Pr[h(1)=0 \wedge h(2)=0 \wedge h(3)=0]$?
   **Solution.** $7^3 = 343$ coefficient vectors; exactly one (the zero polynomial) vanishes at three distinct points, so the probability is $1/343$.
2. Over $\mathbb Z_{11}$, find the linear $h(x) = a_0 + a_1x$ with $h(4) = 9$ and $h(7) = 1$.
   **Solution.** Subtract: $3a_1 \equiv 1 - 9 = -8 \equiv 3$, so $a_1 = 1$; then $a_0 = 9 - 4 = 5$. Check: $h(7) = 12 \equiv 1$ ✓.
3. Two messages $m_1 = 3$, $m_2 = 8$ are tagged with the key of the worked example but, by mistake, the **same** pad $r$. The adversary sees tags $8$ and $10$. Show how it forges a valid tag for $m = 1$.
   **Solution.** $t_2 - t_1 = a_1(m_2 - m_1)$, so $5a_1 \equiv 2$; $5^{-1} \equiv 9$, so $a_1 \equiv 18 \equiv 7$. Then the tag for $m = 1$ with that pad is $t_1 + a_1(1 - 3) = 8 - 14 \equiv 5$. Check: $h(1) + 5 = 11 + 5 \equiv 5$ ✓. Reusing a pad leaks the key.
4. A table of size $m = 10$ uses $h(x) \bmod 10$ with $h$ from the 2-universal family over $p = 23$. Is the result exactly uniform?
   **Solution.** No: of the 23 values $0,\dots,22$, residues $0, 1, 2$ have 3 preimages each and residues $3,\dots,9$ have 2, so $\Pr[h(x) \bmod 10 = 0] = 3/23 \ne 1/10$. The family is still *nearly* uniform and universal up to a small factor.
5. Why do some analyses (e.g. linear probing) need 5-independence while chaining only needs universality?
   **Solution.** Chaining's expected cost depends only on pairwise collision probabilities (linearity of expectation over pairs). Linear probing's cost depends on how many keys land in whole runs of slots, a higher-moment quantity; bounding it requires controlling the joint behaviour of several keys at once, which $k$-wise independence with $k = 5$ provides.
