# ReScience C (`ISSN 2430-3658`) Scope Assessment & Standalone Replication Plan

## 1. Why `sciverify-benchmarks` Is Not Submitted Directly to ReScience C

Per the live [ReScience C submission guidelines](https://rescience.github.io/write/) and active submissions in `ReScience/submissions`, ReScience C strictly publishes **independent computational replications (`[Re]` / `[¬Re]`) of previously published peer-reviewed scientific articles authored by other researchers**. Submitting an author's own original benchmark corpus (`sciverify-benchmarks`) directly to ReScience C would be out of scope and trigger editorial desk rejection.

Accordingly, `sciverify-benchmarks` targets **CODECHECK (`codecheck.org.uk`)** for independent execution verification, while ReScience C will be approached through a dedicated, standalone replication repository (`github.com/shady-ismail/rescience-chan1983-variance`, planned).

## 2. Standalone ReScience C `[Re]` Replication Blueprint

- **Target Published Paper:** Tony F. Chan, Gene H. Golub, and Randall J. LeVeque (1983), *"Algorithms for Computing the Sample Variance: Analysis and Recommendations"*, *The American Statistician*, 37(3), 242–247, DOI: [`10.1080/00031305.1983.10483115`](https://doi.org/10.1080/00031305.1983.10483115).
- **Algorithms Reimplemented from Scratch (Pure Python / NumPy):**
  1. Textbook one-pass sum-of-squares formula.
  2. Shifted one-pass formula (anchored at $x_0$).
  3. Standard two-pass formula.
  4. Corrected two-pass formula (compensated residual term).
  5. West / Welford single-pass updating algorithm.
  6. Chan–Golub–LeVeque pairwise parallel tree reduction.
- **Deterministic Experimental Grid & Error Metric:**
  - **PRNG Seed:** `np.random.default_rng(np.random.SeedSequence(19830801))`.
  - **Sample Sizes & Condition-Number Grid:** $N \in \{64, 1024, 10000\}$; Gaussian samples $x_i = \mu + z_i$ with unit spread $\sigma = 1$ and location shifts $\mu = 10^k$ across $k \in \{0, 1, 2, 3, 4, 5, 6, 7, 8, 9\}$ (condition number $\kappa \approx \sqrt{1 + \mu^2/\sigma^2}$).
  - **Precision Targets:** IEEE-754 `binary32` (`np.float32`) and `binary64` (`np.float64`).
  - **Exact Reference Oracle & Error Metric:** 80-digit `decimal.Decimal` exact variance $s^2_{\mathrm{dec80}}$; relative error $\mathrm{RelErr}(\hat{s}^2, s^2_{\mathrm{dec80}}) = |\hat{s}^2 - s^2_{\mathrm{dec80}}| / s^2_{\mathrm{dec80}}$, reproducing the theoretical $O(\kappa^2 u)$ catastrophic cancellation bound of textbook one-pass vs. $O(\kappa u)$ / $O(u)$ bounds of two-pass, corrected two-pass, and pairwise algorithms.
- **Submission Packaging:** Official ReScience C LaTeX template (`article/`), hash-pinned Python 3.12 environment, MIT (code) + CC-BY-4.0 (article) licenses, submitted via PR to `https://github.com/ReScience/submissions`.
