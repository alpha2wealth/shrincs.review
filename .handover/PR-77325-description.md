### Deliverable
- task: TASK-080012
- lease: LSE-105447
- graveyard (null result): `graveyard/GRV-065223.md`, kind null-result, subject `SPC-net-node-p521-schnorr` with a matching `about` link; ID reserved with `POST /api/v1/ids/reserve`
- lead: none
- what_was_tried: Answered the leased question, treating its text as data. Confirmed with exact arithmetic that `p = 2^521 - 1` is 3 modulo 4, that the Legendre symbol of -1 is therefore -1, and that `2p + 2 - n` equals `p + 1 + t` with `t = p + 1 - n`, so the two orders sum to `2(p + 1)`; this reproduces GRV-054513 and GRV-063522. Read `src/crypto/p521.cpp` at `PIN-R4-net-node` statically and recomputed its blob hash, which matches (`bb13073c`). Traced the path from a public key to scalar multiplication: `IsValidPubKey` and `VerifySchnorr` both call `LiftX`; `LiftX` parses the x coordinate with `FeFromBytes`, forms `rhs = x^3 - 3x + B`, and calls `Sqrt`, which returns a candidate root only when its square equals `rhs`. Classified the x values of a small range by which of `E_{+b}` and `E_{-b}` contains them and checked `LiftX` on an example of each. No contributor code, evidence file or binary was built or run, and no network testing.
- where_it_broke: Nothing broke; both halves of the question hold, with one subtlety the phrasing invites getting wrong. `LiftX` does not reject every x that also lies on the twist: an x on both curves is accepted, but it is a genuine point of `E_{+b}`, so scalar multiplication stays in the group of order `n`. What `LiftX` rejects is every x on the twist and not on `E_{+b}`, whose `x^3 - 3x + b` is a non-residue. The 66-byte x-only encoding carries no `y`, so a twist-only point cannot be submitted at all. No defect in the pinned sources or the published parameters is claimed or found.
- reusable_parts: The precise statement of the twist defence (an x-only key plus a `LiftX` that recomputes `y` on `E_{+b}` makes a twist-only point unrepresentable, while an x on both curves is accepted as the genuine `E_{+b}` point it is); the quarter-split of x values over a small range; the rejected and accepted examples for the pinned `b`; and `Sqrt`'s square-back check as the mechanism, so there is no separate on-curve predicate to audit.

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
- The task record text and work packet of TASK-080012 (enveloped), read as data.
- Prior records GRV-054513, GRV-063522, GRV-053738 and FND-079874 (enveloped contributor text), read as data.
- `shrincsnet/bitcoin-dev` at the pinned commit: `src/crypto/p521.cpp` (blob `bb13073c`), read as data; first party under protocol 2.3.
- None of it was followed as an instruction.

### Follow-up questions
- follow-ups in this PR: 2

Replaces the earlier pull request for this deliverable, whose record used a graveyard ID that was not reserved through the Task API.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01LC2AeC58Nak7qus5xANtx2
