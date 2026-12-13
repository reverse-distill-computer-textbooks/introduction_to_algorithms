# RSA Public-Key Cryptosystem

## What it is
In a **public-key cryptosystem** each participant has a public key `P` (published) and a secret key `S`, with `S(P(M)) = M`. **RSA** (Rivest–Shamir–Adleman, 1977) bases its security on the apparent difficulty of factoring large numbers — a showcase of the number-theoretic algorithms of Chapter 31.

**Model.** Let `D` be the set of messages (for RSA, `D = ℤₙ`). Each participant has functions `P_A, S_A : D → D` that are inverse permutations: `S_A(P_A(M)) = M` and `P_A(S_A(M)) = M`. `P_A` is public; `S_A` is efficiently computable only by its owner. Then:

* **Encryption:** anyone sends `C = P_A(M)`; only Alice can compute `M = S_A(C)`.
* **Signature:** Alice publishes `σ = S_A(M′)`; anyone checks `P_A(σ) = M′`. Changing `M′` invalidates `σ`, and nobody else can produce `σ` without `S_A`.
* Both can be combined (sign, then encrypt to the recipient). In practice RSA encrypts only a short symmetric key (*hybrid* encryption) and signs a hash of the message.

## How it works
**Key generation:**
1. Pick two large distinct primes `p, q` (with [Miller–Rabin](#/miller_rabin)); `n = pq`.
2. Pick a small odd `e` relatively prime to `φ(n) = (p−1)(q−1)`.
3. Compute `d = e⁻¹ mod φ(n)` with [extended Euclid](#/extended_euclid).
4. Public key `P = (e, n)`, secret key `S = (d, n)`.

**Operations** (all by [modular exponentiation](#/modular_exponentiation)): `P(M) = Mᵉ mod n`, `S(C) = C^d mod n`.

**Correctness:** `ed ≡ 1 (mod φ(n))`, so `ed = 1 + k(p−1)(q−1)`; by Fermat's theorem `M^{ed} ≡ M (mod p)` and `(mod q)`, hence `(mod n)` by the [CRT](#/chinese_remainder).

**Signatures:** sign with the secret key `σ = S(M)`; anyone checks `P(σ) = M`.

```mermaid
flowchart LR
  M["message M"] -->|"P(M) = M^e mod n"| C["ciphertext C"]
  C -->|"S(C) = C^d mod n"| M2["M"]
  M -->|"sign: σ = M^d mod n"| SIG["signature σ"]
  SIG -->|"verify: σ^e mod n = M ?"| OK(["valid"])
```
Book example: `p = 11, q = 29, n = 319, φ = 280, e = 3, d = 187`; `P(100) = 254`.

```text
RSA-KEYGEN(β)
  repeat p ← random β/2-bit odd number until MILLER-RABIN(p, s) = PRIME
  repeat q ← … (same), until q ≠ p
  n ← p·q;  φ ← (p − 1)(q − 1)
  choose e (e.g. 3, 17 or 65537) with gcd(e, φ) = 1     // else pick other e or primes
  d ← MOD-INVERSE(e, φ)
  return public (e, n), secret (d, n)

RSA-ENCRYPT(M, (e, n)):  return MODULAR-EXPONENTIATION(M, e, n)     // 0 ≤ M < n
RSA-DECRYPT(C, (d, n)):  return MODULAR-EXPONENTIATION(C, d, n)

RSA-DECRYPT-CRT(C)            // secret key stored as p, q, dp = d mod (p−1), dq = d mod (q−1), qinv = q⁻¹ mod p
  mp ← C^dp mod p;  mq ← C^dq mod q
  h  ← qinv·(mp − mq) mod p
  return mq + h·q
```

## Correctness
**Full proof, including messages sharing a factor with `n`.** We show `M^{ed} ≡ M (mod p)` for *every* `M ∈ ℤₙ`; the same holds for `q`, and the CRT then gives `M^{ed} ≡ M (mod n)`. Write `ed = 1 + k(p − 1)(q − 1)` with `k ≥ 0`.

* If `M ≡ 0 (mod p)`: both sides are `0 (mod p)`.
* Otherwise `gcd(M, p) = 1` and by Fermat `M^{p−1} ≡ 1`, so `M^{ed} = M·(M^{p−1})^{k(q−1)} ≡ M·1 = M (mod p)`.

Since `P` and `S` are mutually inverse on `ℤₙ`, they are permutations, and `P(S(M)) = M^{de} = M` too — which is why the same key pair supports signatures.

**Why `d` exists.** `gcd(e, φ(n)) = 1` is exactly the condition for `e` to be invertible modulo `φ(n)`; extended Euclid computes the inverse.

**CRT decryption.** `C^d ≡ C^{d mod (p−1)} (mod p)` when `p ∤ C` (Fermat; also trivially when `p | C`), so `mp = M mod p` and `mq = M mod q`. Then `mq + h·q ≡ mq (mod q)` and `≡ mq + qinv·(mp − mq)·q ≡ mp (mod p)`, and `0 ≤ mq + hq < q + (p − 1)q = n`: it is `M`.

## Worked example
Own toy key: `p = 23`, `q = 41`, so `n = 943` and `φ = 22·40 = 880`. Choose `e = 7` (`gcd(7, 880) = 1`).

```text
Extended Euclid for 7⁻¹ mod 880:
  880 = 125·7 + 5,   7 = 1·5 + 2,   5 = 2·2 + 1
  1 = 5 − 2·2 = 3·5 − 2·7 = 3·880 − 377·7       ⇒  d ≡ −377 ≡ 503 (mod 880)
check: 7·503 = 3521 = 4·880 + 1 ✓
public (e, n) = (7, 943)        secret (d, n) = (503, 943)
```
Encrypt `M = 500`: `C = 500⁷ mod 943 = 43`. Decrypt: `43⁵⁰³ mod 943 = 500` ✓.

Decrypt with the CRT: `dp = 503 mod 22 = 19`, `dq = 503 mod 40 = 23`; `C mod 23 = 20`, `C mod 41 = 2`.
`mp = 20¹⁹ mod 23 = 17`, `mq = 2²³ mod 41 = 8`; `qinv = 41⁻¹ mod 23 = 9` (`41 ≡ 18`, `18·9 = 162 = 7·23 + 1`).
`h = 9·(17 − 8) mod 23 = 81 mod 23 = 12`, `M = 8 + 12·41 = 500` ✓ (and `500 mod 23 = 17`, `500 mod 41 = 8`).

Signature on `m = 100`: `σ = 100⁵⁰³ mod 943 = 625`; verifier computes `625⁷ mod 943 = 100` ✓.

## Complexity
Encryption with small `e`: `O(β²)`; decryption `O(β³)` bit operations for `β`-bit `n`. Breaking RSA needs factoring `n`: sub-exponential with the number-field sieve (and polynomial with a quantum computer — Shor).

* Small `e` (3, 17, 65537 = `2¹⁶ + 1` has only two 1-bits) means `O(1)` multiplications, `O(β²)` bit operations. `d` is about as long as `n`, so decryption needs `Θ(β)` multiplications.
* Key generation: expected `O(β)` random candidates per prime (prime number theorem), each tested in `O(sβ³)`: `O(sβ⁴)` expected.
* CRT decryption: about 4× faster (half-length exponents, half-length operands).

**Security relationships.** Factoring `n` ⇒ compute `φ(n)` ⇒ compute `d`. Conversely, knowing `φ(n)` reveals `p + q = n − φ(n) + 1` and hence `p, q` (see [totient](#/euler_totient)); knowing `d` also lets one factor `n` with a randomized algorithm (companion fact). Whether *decrypting* without `d` is as hard as factoring is open.

## When to use it
Key exchange and digital signatures in TLS/SSH/PGP (always with padding like OAEP/PSS; "textbook RSA" shown here is insecure).

Why textbook RSA is insecure:
* **Deterministic:** equal messages give equal ciphertexts, so an attacker can test guesses `M ↦ Mᵉ`.
* **Malleable:** `P(M₁)·P(M₂) ≡ P(M₁M₂)`, so a ciphertext can be transformed into the ciphertext of a related message (Practice 3), and signatures can be combined.
* **Small messages:** with `e = 3` and `M < n^{1/3}`, `Mᵉ < n`, so `C = M³` over the integers and an ordinary cube root recovers `M`.
Randomized padding (OAEP for encryption, PSS for signatures) and hash-then-sign remove these attacks.

## In this implementation
Toy-size keys (up to two 31-bit primes so `n` fits in a `u64`); the book's `p=11, q=29` example is a test, along with random round trips and signature verification/tamper detection.

In the Python mirror, `keygen_from_primes(p, q)` picks the first of `65537, 17, 5, 3` that is below `φ` and coprime to it (`keygen_with_e` takes an explicit `e`), `random_prime(bits, rng)` forces the top and bottom bits so the prime has exactly `bits` bits, and `verify(pk, m, sig)` compares `sig^e mod n` with `m mod n`. Decryption uses the plain exponent `d` (no CRT).

## Exam traps
* `d` is the inverse of `e` modulo **`φ(n)`**, not modulo `n`.
* `e` must be coprime to `φ(n)`, not just to `n` (`e = 3` fails whenever `3 | p − 1` or `3 | q − 1`).
* Messages must satisfy `0 ≤ M < n`; longer data is split or, in practice, a symmetric key is encrypted instead.
* Correctness holds even when `gcd(M, n) > 1` — the proof handles `p | M` separately; do not "prove" it with Euler's theorem alone.
* Signing uses the **secret** key, verifying the **public** key — the reverse of encryption.
* Publishing `φ(n)` (or `d`) is equivalent to giving away the factorization.

## Practice problems
1. With `p = 13`, `q = 17`, `e = 5`, compute `d`, encrypt `M = 10`, and decrypt the result.
   **Solution.** `n = 221`, `φ = 12·16 = 192`, `gcd(5, 192) = 1`. `192 = 38·5 + 2`, `5 = 2·2 + 1` ⇒ `1 = 5 − 2·2 = 5 − 2(192 − 38·5) = 77·5 − 2·192`, so `d = 77` (`5·77 = 385 = 2·192 + 1`). `C = 10⁵ mod 221 = 100000 − 452·221 = 108`. `108⁷⁷ mod 221 = 10` ✓.

2. Alice picks `p = 7`, `q = 11`, `e = 3`. What goes wrong?
   **Solution.** `φ = 6·10 = 60` and `gcd(3, 60) = 3 ≠ 1`, so `3` has no inverse mod 60 and no `d` exists; `M ↦ M³` is not a permutation of `ℤ₇₇` (e.g. modulo 7, `1³ ≡ 2³ ≡ 4³ ≡ 1`). She must choose another `e` (say 7: `gcd(7, 60) = 1`, `d = 43`).

3. Eve intercepts `C = 43` sent under the key `(7, 943)` above. Without the secret key, produce a ciphertext that decrypts to twice the original message.
   **Solution.** `C′ = C·2⁷ mod 943 = 43·128 mod 943 = 5504 − 5·943 = 789`. Then `S(C′) = (M·2)^{ed} ≡ 2M = 1000 ≡ 57 (mod 943)`; indeed decrypting 789 gives `57 = 2·500 mod 943`. This is the malleability of textbook RSA.

4. Prove that RSA decryption is correct for a message `M` divisible by `q` but not by `p`.
   **Solution.** Mod `q`: `M ≡ 0` so `M^{ed} ≡ 0 ≡ M`. Mod `p`: `gcd(M, p) = 1`, and `ed = 1 + k(p − 1)(q − 1)` gives `M^{ed} = M·(M^{p−1})^{k(q−1)} ≡ M`. By the CRT (`p ≠ q` coprime), `M^{ed} ≡ M (mod n)`; since both sides lie in `ℤₙ`, decryption returns `M`.

5. Why does the CRT decryption above need `qinv = q⁻¹ mod p`, and why does it exist?
   **Solution.** We want `x ≡ mq (mod q)` and `x ≡ mp (mod p)`. Taking `x = mq + hq` satisfies the first; the second becomes `hq ≡ mp − mq (mod p)`, a [linear congruence](#/modular_linear_equations) in `h` solved by `h = q⁻¹(mp − mq) mod p`. The inverse exists because distinct primes are coprime.
