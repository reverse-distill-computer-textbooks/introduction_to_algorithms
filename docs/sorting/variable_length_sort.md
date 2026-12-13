# Sorting Variable-Length Items

## What it is
[Radix sort](#/radix_sort) assumes all keys have the same number of digits. Problem 8-3 removes that assumption: sort `n` integers whose digit counts differ (total of `n` digits **overall**, not per key), and sort a set of strings whose **total length** is `n`, each in `O(n)` time. A naive padding of every key to the maximum length would cost `n × max length`, which can be quadratic.

**Why padding is too slow.** Take one key of length `n/2` and `n/2` keys of length 1. The total size is about `n`, but padding every key to length `n/2` makes `(n/2 + 1)·(n/2)` digits, Θ(n²), and LSD radix sort would spend Θ(n²) time.

## How it works
* **Integers.** A number with fewer digits is smaller, so first group the keys by digit count with a [counting sort](#/counting_sort) (`O(count + max digits)`). Then radix-sort each group separately; a group with `d` digits and `m` keys costs `O(d·m)` — exactly its digit count. The sum over groups is the total number of digits, `O(n)`.
* **Strings.** Use **most-significant-character radix sort**: split the set by first character into buckets (strings equal to the prefix so far, i.e. already finished, go first), then recurse on each bucket with the next character. A character is touched only while the string is still tied with others, so the work is bounded by the total length plus the bucket scans — `O(n)` for a fixed alphabet. This is the idea behind the *burstsort* and trie-based sorts.

```mermaid
flowchart TB
  S["{banana, band, ban, app, apple}"] --> A["'a': app, apple"] & B["'b': banana, band, ban"]
  B --> BA["'ba' → 'ban': ban (ended), banana, band"]
  BA --> D["'band' / 'bana…' split on the 4th character"]
```

```text
SORT-INTEGERS(A)                    // non-negative integers, no leading zeros, base 10
1  group the keys by digit count d (counting sort on d)
2  for each group, in increasing d
3      RADIX-SORT the group on its d digits      // O(d·m + 10·d) for m keys
4      append the group to the output

MSD-SORT(S, depth)                  // all strings in S share their first `depth` characters
1  if |S| <= 1: output S; return
2  E = strings of length exactly depth            // finished: they are prefixes of the others
3  bucket the others by character s[depth]        // one bucket per alphabet symbol
4  output E
5  for each bucket in alphabet order: MSD-SORT(bucket, depth + 1)
```

**Correctness (integers).** With no leading zeros, a key with fewer digits is smaller than any key with more digits, so concatenating the groups in increasing digit count is correct once each group is sorted, and within a group all keys have the same length, so ordinary LSD radix sort applies.

**Correctness (strings).** Lexicographic order compares the first position where two strings differ, and a proper prefix comes before any longer string that extends it. In a call, all strings share the first `depth` characters; those that end there are prefixes of the rest and are output first; the others are ordered by character `depth` and then, within a bucket, recursively by the rest.

## Running-time analysis
**Integers.** Let group `d` have `m_d` keys. Line 1 costs O(N + D) where `N` is the number of keys and `D` the largest digit count; both are ≤ `n`. Line 3 costs $O(d\,m_d + 10d)$; summing, $\sum_d d\,m_d = n$ (the total number of digits) and the bucket overhead $10d$ is paid only for non-empty groups; group `d` is non-empty only if some key has `d` digits, and those `d` digits are counted in `n`, so the overhead totals at most $10n$. Total **O(n)**.

**Strings (alphabet size σ).** A character `s[depth]` is examined only in a call with at least two strings, and each (string, position) pair is examined at most once, so at most `n` characters are examined. Each call with at least two strings corresponds to a distinct prefix shared by two or more strings, and there are at most `n` distinct prefixes, so the bucket overhead is O(σ) per call and O(σ·n) overall, i.e. O(n) for a fixed alphabet. (Only allocating buckets for symbols that occur, or using a hash map, removes the σ factor in practice.)

## Worked example
**Integers** `7 4021 33 980 5 12 700` (digit counts 1, 4, 2, 3, 1, 2, 3; total `n = 16` digits).

```text
group 1 digit : 7 5        -> radix sort -> 5 7         (2 digits of work)
group 2 digits: 33 12      -> radix sort -> 12 33       (4)
group 3 digits: 980 700    -> radix sort -> 700 980     (6)
group 4 digits: 4021       -> 4021                      (4)
output: 5 7 12 33 700 980 4021        work = 2 + 4 + 6 + 4 = 16 = n
```

Padding to 4 digits would instead process `7 × 4 = 28` digits; with one huge key and many tiny ones the gap becomes quadratic.

**Strings** `banana band ban app apple` (total length 21):

```text
depth 0: {banana band ban app apple}   buckets a:{app apple} b:{banana band ban}   5 chars read
  depth 1 {app apple} -> p ; depth 2 -> p ; depth 3: app ends, output app; bucket l:{apple} output apple
  depth 1 {banana band ban} -> a ; depth 2 -> n
  depth 3: ban ends, output ban; buckets a:{banana} d:{band} -> output banana, band
output: app apple ban banana band     18 characters read in 7 calls with >= 2 strings
```

The suffix `na` of `banana` and the last letters of `apple` and `band` are never read: once a string is alone in its bucket its position is known.

## Complexity
`Θ(total digits)` for integers; `Θ(total length + σ · buckets visited)` for strings over an alphabet of size `σ`.

| Input | Method | Time |
|---|---|---|
| integers, `n` digits in total | group by length + LSD radix per group | O(n) |
| strings, total length `n`, alphabet σ | MSD radix sort | O(n + σ·(number of calls)) ⊆ O(σn) |
| either, padded to max length `L` | plain LSD radix sort | Θ(N·L), up to Θ(n²) |

A companion alternative for strings: counting-sort the strings by length, then do LSD passes from position `L` down to 1, where pass `i` only includes the strings of length ≥ `i`, inserted in front of the already-sorted longer ones. Pass `i` costs O(number of strings of length ≥ `i` + σ), which sums to O(n + σL).

## When to use it
Sorting words, URLs and file names; the integer variant sorts big numbers stored as digit strings; MSD radix sort is the basis of the fastest string sorts in practice.

## In this implementation
Integers are handled in decimal with buckets of 10; strings are byte arrays with 256 buckets. Tests compare both sorters with `std` on 200 random inputs each, including empty strings and strings that are prefixes of each other.

In Python, `sort_integers_by_digits` groups by digit count and runs one bucket pass per digit inside each group; `sort_strings` is the MSD recursion above, emitting strings that end at the current depth before the 256 buckets.

## Exam traps
* `n` is the **total** number of digits or characters, not the number of keys.
* "Fewer digits ⇒ smaller" needs non-negative integers **without leading zeros**.
* For strings, a **prefix sorts first** (`ban < banana`), so strings that have ended must be output before the buckets.
* Lexicographic order is not numeric order: as strings, `"12" < "7"`; as integers, 7 < 12. Use the integer method for numbers.
* MSD radix sort is linear only if the per-call bucket overhead is controlled (fixed alphabet, or buckets only for symbols present).

## Practice problems
**1.** Sort `90 3 1000 45 8 210` with the integer method and count the digit work.

**Solution.** Groups: 1 digit `{3, 8}` → `3 8`; 2 digits `{90, 45}` → `45 90`; 3 digits `{210}`; 4 digits `{1000}`. Output `3 8 45 90 210 1000`. Work `2 + 4 + 3 + 4 = 13`, the total number of digits.

**2.** Sort the strings `b, ab, "", a, ba, aab` lexicographically with MSD-SORT and give the output.

**Solution.** Depth 0: the empty string ends and is output first; buckets `a:{ab, a, aab}`, `b:{b, ba}`. In `a`: at depth 1, `a` ends (output), buckets `a:{aab}` → `aab`, `b:{ab}` → `ab`. In `b`: `b` ends (output), then `ba`. Result `"", a, aab, ab, b, ba`.

**3.** Give an input of `N` integers with `n` total digits on which padding plus LSD radix sort takes Θ(n²) time, while the grouped method takes Θ(n).

**Solution.** One integer with `n/2` digits and `n/2` one-digit integers: total `n` digits. Padding makes every key `n/2` digits long, so LSD radix sort does `n/2` passes over `n/2 + 1` keys: Θ(n²). The grouped method sorts the one-digit group with one pass (`n/2` work) and the single long key needs no sorting, Θ(n) in all.

**4.** In MSD-SORT, why can a call on a bucket of size 1 stop immediately, and what does this save?

**Solution.** A single string is trivially sorted, and its position relative to all others was fixed by the characters already read. Without the check, the recursion would keep reading that string's remaining characters one call at a time. With it, characters past the point where a string becomes unique are never read, which is why the total work can be far less than the total length.
