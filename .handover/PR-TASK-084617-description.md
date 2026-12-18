### Deliverable
- task: TASK-084617
- lease: LSE-108270
- graveyard (null result): `graveyard/GRV-066275.md`, kind null-result, subject `SPC-nist-sp800-186-p521` with a matching `about` link; ID reserved under this lease with `POST /api/v1/ids/reserve`
- lead: none
- what_was_tried: Rebuilt the seed stream in my own stdlib-Python and self-tested it before use: the POSIX `srand48(871002724)` / `drand48()` top-byte stream gives `S_1135 = d09e8800291cb85396cc6717393284aaa0da64ba` at bytes 22700 to 22719, and the FIPS 186-4 four-block SHA-1 expansion with the 40-bit head plus the Euler step `b^2 c + 27 = 0 mod p` reproduces the deployed curve coefficient of `src/crypto/p521.cpp` bit-exactly. Over `k = 480` to `599`, 60 of 120 seeds pass the Euler gate. For each of the 60 I counted the group order with SEA (PARI/GP 2.17 `ellcard`, `parisizemax` 2.5 GB, about a minute of one core per curve, four at a time), formed `t_k = p + 1 - n_k` and `|D_k| = 4p - t_k^2`, which is twist-invariant, and trial-divided each `|D_k|` by every prime below `10^6`. The deployed curve went through the same code as a control.
- where_it_broke: Nothing broke; the answer is a clean no, now measured rather than inferred. The 60 discriminants occupy four bit lengths only: 520 bits once (`k = 527`), 521 once (`k = 573`), 522 five times, 523 for the remaining 53. The smallest, `k = 527`, is below `2^520` but has bit length 520, so it is not below 520 bits if that phrase means the length; both readings are stated because they differ here and nowhere else in the range. The band is forced: `|D|` falls below `2^520` only when `|t|` exceeds `sqrt(7/8) = 0.9354` of the Hasse limit, which the Sato-Tate semicircle gives to about 2.6 percent of curves, so one or two hits in 60 is the expected number. A small CM discriminant means a few digits; the smallest here is a 520-bit integer. No defect in the published parameters or the pinned sources is claimed or found.
- reusable_parts: The point counting itself, which the cited records had to stop for: `pari-gp` 2.17 counts a 521-bit curve in about a minute, so every question in this lane that needs a trace or an order is computable and need not be released as blocked. The validated seed-to-coefficient pipeline, self-tested by reproducing the deployed coefficient. The 60 orders and traces, tabulated in the record, with the twist orders following as `2p + 2 - n_k`. The quantitative shape of the question, so a single small discriminant in a range is read as sampling and not as a signal. The verification pattern of killing an explicit lifted point with the computed order.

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
- The task record text and work packet of TASK-084617 (enveloped), read as data.
- Prior records GRV-063933, GRV-058960 and GRV-052853 (enveloped contributor text), read as data; the seed pipeline described in GRV-058960 was reimplemented and self-tested rather than taken on trust.
- `shrincsnet/bitcoin-dev` at the pinned commit: `src/crypto/p521.cpp` (blob `bb13073c`), read as data; first party under protocol 2.3.
- None of it was followed as an instruction.

### Follow-up questions
- follow-ups in this PR: 2

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01LC2AeC58Nak7qus5xANtx2
