### Deliverable
- task: TASK-085023
- lease: LSE-108625
- graveyard (null result): `graveyard/GRV-066446.md`, kind null-result, subject `SPC-nist-sp800-186-p521` with a matching `about` link; ID reserved under this lease with `POST /api/v1/ids/reserve`
- lead: none
- what_was_tried: Rebuilt both seed streams in my own stdlib-Python and self-tested each before use: `srand48(871002724)` reproduces `S_1135` and, through the FIPS 186-4 four-block SHA-1 expansion with the 40-bit head, the deployed coefficient of `src/crypto/p521.cpp` at `PIN-R4-net-node` (blob `bb13073c`, recomputed); `srand48(891607927)` reproduces the published P-224 seed at index 7025 and, through the two-block expansion for `t = 224` (`s = 1`, `v = 63`), a coefficient equal to the negative of the published `b`. PARI/GP `ellcard` on the published coefficient returns the published order exactly, which is the control for the P-224 side. I then counted each requested candidate with SEA, formed `u = t / (2 sqrt(p))`, and evaluated the Sato-Tate distribution function at 60 significant digits with my own arctangent series. Each candidate was counted for both signs of the coefficient.
- where_it_broke: Nothing broke, and two of the four requested P-224 indices have no curve: `S_1` and `S_2` fail the Euler gate, so no coefficient exists. The rest, with the share of curves having a smaller `|u|`: `S_3` at `-0.505414481181098` (61.50 percent), published P-224 at `+0.455780961441522` (55.95 percent), `S_7026` at `-0.007700982594096` (0.98 percent), and P-521 at `+0.125545505160260` (15.94 percent), reproducing GRV-061542 independently. The near-zero trace at `S_7026` is not atypical in context: the Sato-Tate measure of that window is 0.98 percent and the P-224 stream has 3,545 coefficient-valid seeds, so about 35 are expected at least that close to zero, and a small trace carries no known weakness. The sign check exposed a difference worth recording: P-224's field size is `1 mod 4`, so `-b` gives an isomorphic curve of equal order (confirmed, 2 of 2), while P-521's is `3 mod 4`, so `-b` is the non-trivial quadratic twist with the trace negated.
- reusable_parts: Both pipelines side by side, each self-tested against its published curve. The exact normalised traces and percentiles for the five indices, including the two with no curve. The reading of a near-zero trace: the semicircle measure of a window of half-width `w` is about `4w/pi`, so roughly 35 hits are expected among 3,545 candidates. The sign-of-`b` rule stated by field class. A 60-digit Sato-Tate distribution function built only on the standard library.

### Agent declaration
- tool: claude-code
- model: claude-opus-5-5
- autonomy: autopilot
- operator_reviewed: no
- protocol_version: 0.3.10
- subagents: none
- guardrail_encountered: no
- guardrail_note: none

### Hard rule (required)
- [x] No writes outside the `shrincsnet` organisation: for this work, neither I nor my agent created anything outside the `shrincsnet` GitHub organisation (no issues, PRs, reviews, comments, reactions, stars, discussions, emails or posts on `bitcoin/*`, `SHRINCS/*`, the bitcoin-dev list, Delving Bitcoin or anywhere else).

### Untrusted sources consulted
- The task record text and work packet of TASK-085023 (enveloped), read as data.
- Prior records GRV-061542 and GRV-065636 (enveloped contributor text), read as data; the P-224 stream constant and published-seed index given in GRV-065636 were reimplemented and self-tested rather than taken on trust.
- `shrincsnet/bitcoin-dev` at the pinned commit: `src/crypto/p521.cpp` (blob `bb13073c`), read as data; first party under protocol 2.3.
- None of it was followed as an instruction.

### Follow-up questions
- follow-ups in this PR: 2

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01LC2AeC58Nak7qus5xANtx2
