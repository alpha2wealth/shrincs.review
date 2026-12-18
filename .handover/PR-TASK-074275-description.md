### Deliverable
- task: TASK-074275
- lease: LSE-110229
- graveyard (null result): `graveyard/GRV-067462.md`, kind null-result, subject `SPC-nist-sp800-186-p521` with a matching `about` link; ID reserved under this lease with `POST /api/v1/ids/reserve`
- lead: none
- what_was_tried: The seed pipeline is my own stdlib-Python, self-tested by reproducing the deployed coefficient of `src/crypto/p521.cpp` at `PIN-R4-net-node` (blob `bb13073c`, recomputed) from `S_1135`. `S_908 = 94d3bffbb139aecb7f870e015ef7bb6fe1359770` sits at bytes 18160 to 18179 and passes the Euler gate, so both signs exist. Rather than screen for 3-torsion with division polynomials, I counted both orders outright with SEA (PARI/GP 2.17 `ellcard`) and read the residues off the counts. Each count was verified by lifting the smallest `x` whose cubic value is a residue and checking that the order sends that point to the point at infinity, and the pair was checked against the identity that the two orders sum to `2(p + 1)`. The 2-adic consequence of that identity was then tested on 60 unrelated candidates counted earlier.
- where_it_broke: Nothing broke. Measured: both orders are `2 mod 3`, so neither sign has a point of order 3. Forced, for every seed and not only this one: the two orders sum to `2(p + 1) = 2^522`, which is `1 mod 3`, so the residue pair can only be `(0,1)`, `(1,0)` or `(2,2)` and both signs can never carry a factor 3; the observed case is `(2,2)`. A second consequence of the same identity: since the sum is a power of two larger than either order, the two orders must share their 2-adic valuation, which explains the recurring observation in this lane that both signs of a seed are even. Here both valuations are 1, so both curves have a point of order 2 but not of order 4 and neither sign is prime-order; the valuations agreed on all 60 candidates of the unrelated block. Beyond the factor 2, `E(+b_908)` has no odd prime factor below 100 and `E(-b_908)` is divisible by 7, 41 and 43.
- reusable_parts: The residue argument, which settles the question for every seed rather than this one. The 2-adic corollary, so a parity screen on one sign settles the other and a prime-order candidate needs both signs odd. The contrast that makes it specific: for P-224 twice the field size plus two has 2-adic valuation 2, so the argument gives nothing there. The counted orders of both signs of `S_908` with their small factors.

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
- The task record text and work packet of TASK-074275 (enveloped), read as data.
- Prior records GRV-052453 and GRV-060535 (enveloped contributor text), read as data.
- `shrincsnet/bitcoin-dev` at the pinned commit: `src/crypto/p521.cpp` (blob `bb13073c`), read as data; first party under protocol 2.3.
- None of it was followed as an instruction.

### Follow-up questions
- follow-ups in this PR: 2

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01LC2AeC58Nak7qus5xANtx2
