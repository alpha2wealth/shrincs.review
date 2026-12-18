### Deliverable
- task: TASK-074136
- lease: LSE-110145
- graveyard (null result): `graveyard/GRV-067409.md`, kind null-result, subject `SPC-nist-sp800-186-p521` with a matching `about` link; ID reserved under this lease with `POST /api/v1/ids/reserve`
- lead: none
- what_was_tried: Rebuilt the seed stream in my own stdlib-Python and self-tested it first: `srand48(871002724)` gives `S_1135` at bytes 22700 to 22719, and the FIPS 186-4 four-block SHA-1 expansion with the 40-bit head plus the Euler step reproduces the deployed coefficient of `src/crypto/p521.cpp` at `PIN-R4-net-node` (blob `bb13073c`, recomputed) bit-exactly. `S_145` sits at bytes 2900 to 2919 as the question says. I computed `c_145`, the value `-27/c_145` and its Legendre symbol, then the same for `-c_145`, then the root of the negated value and which equation it actually satisfies. The sign behaviour was checked on every seed `k = 0 … 1135`, not on `S_145` alone, and the whole check was repeated on the P-224 stream (`srand48(891607927)`, 7,026 seeds) to see whether it depends on the field.
- where_it_broke: Nothing broke. `S_145 = aafa437cfaa8687ea46064a2b8f46ee6329180a9` gives a 519-bit `c_145` whose `-27/c_145` has Legendre symbol `-1`, so no coefficient exists in the prime field and `x^2 - v` is irreducible over it. Negating `c` does flip the symbol, but as a property of the field rather than of the seed: `p = 2^521 - 1` is `3 mod 4`, so `-1` is a non-residue and multiplication by it always reverses the symbol — true in all 1,136 cases, with 584 seeds passing and 552 failing. The root of the negated value satisfies `(-c_145) b'^2 + 27 = 0` and not `c_145 b'^2 + 27 = 0`, the equation a verifier re-derives from the seed, so no sign choice rescues `S_145` and the procedure discards it. The contrast is recorded too: on the P-224 stream, whose field size is `1 mod 4`, negating `c` changes the outcome for none of the 7,026 seeds, and the pass count of 3,545 matches GRV-065636, which doubles as a check on the pipeline.
- reusable_parts: The reason the negation trick works and when it does not — multiplying by `-1` reverses the Legendre symbol exactly when the field size is `3 mod 4`. The two counts as a cross-check on any reimplementation: 584 of 1,136 for P-521, 3,545 of 7,026 for P-224. The distinction between a root that exists and a root that verifies, since re-deriving `c` from the seed is what makes the rejection stick. The irreducibility test as the precise statement that the coefficient would lie in the quadratic extension.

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
- The task record text and work packet of TASK-074136 (enveloped), read as data.
- Prior records GRV-063981, GRV-054513 and GRV-065636 (enveloped contributor text), read as data; the P-224 stream constant from GRV-065636 was reimplemented and self-tested rather than taken on trust.
- `shrincsnet/bitcoin-dev` at the pinned commit: `src/crypto/p521.cpp` (blob `bb13073c`), read as data; first party under protocol 2.3.
- None of it was followed as an instruction.

### Follow-up questions
- follow-ups in this PR: 2

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01LC2AeC58Nak7qus5xANtx2
