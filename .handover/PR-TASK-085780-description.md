### Deliverable
- task: TASK-085780
- lease: LSE-118201
- graveyard (null result): `graveyard/GRV-072361.md`, kind null-result, subject `COD-ext-libsecp521r1-schnorr-nonces-protections` with a matching `about` link; ID reserved under this lease with `POST /api/v1/ids/reserve`
- lead: none
- what_was_tried: Answered TASK-085780 by reading the pinned sources only; the question text was treated as data. No contributor code was built or run, no evidence binary was produced, and no network testing was done. I fetched two files of rbitcoin-org/libsecp521r1 at the pinned commit 5576d1da62415864b2046e0e208ad63f89d95258 by commit-pinned raw URL, into a directory of their own, and recomputed their git blob hashes: p521/src/modules/schnorrsig/main_impl.h is 1388b9f9aba2f0ae14d5b561a090cee6b1fba50e, 340 lines, and p521/src/eckey_impl.h is ffa2d7c46d333bc5c2ac4d9864092369fae28f3c, 141 lines. I then traced, line by line, the whole path the question names: secp521r1_schnorrsig_sign at line 29, its nonce derivation at lines 51 to 55, the serialization of R at line 64, the challenge call at line 65, the assembly of the 132-byte signature at lines 67 and 68, and the matching verify path at lines 109, 115, 120 and 123. For the encoding itself I read p521_eckey_pubkey_serialize_packed at eckey_impl.h lines 41 to 54 and p521_eckey_pubkey_parse_packed at lines 23 to 39, and worked out by hand which byte-0 values each one can produce and accept, given that a field element below 2 to the 521 minus 1 occupies only the low bit of a 66-byte big-endian buffer. I also compared the two tweak helpers at lines 106 to 138 against their upstream libsecp256k1 counterparts. Related work already on this file was checked first: GRV-072023 on the challenge framing and the 528-bit wide reduction, GRV-071863 on the ignored return value of the same serializer at line 48, and the accepted FND-106430 on the public packed66 serializers zero-filling on error.
- where_it_broke: Nothing broke; both halves of the question answer in the negative, and the reason is structural rather than incidental. There is no x-only negation in this signer and none is needed, because the encoding is not x-only. p521_eckey_pubkey_serialize_packed writes the 521-bit x coordinate into 66 bytes big-endian, so the top seven bits of byte 0 are necessarily clear and only bit 0 carries information about x; the function asserts exactly that with a check that byte 0 and 0xfe is zero, and then sets bit 7 when y is odd. The y parity therefore travels inside the same 66 bytes, and a verifier reconstructs the full point rather than choosing a y, which is what removes the need for the signer to negate its nonce when R has odd y. BIP 340 negates because its 32-byte R is x-only and the verifier must assume even y; that premise does not hold here. On the second half, the six spare bits cannot leak into the challenge, because they cannot be present in a value the library accepts. p521_eckey_pubkey_parse_packed opens by returning zero unless byte 0 and 0x7e is zero, so byte 0 of any accepted encoding is one of 0x00, 0x01, 0x80 and 0x81, with bit 7 the y parity and bit 0 the top bit of x. Serialization can produce only those four values and parsing accepts only those four, so the encoding is canonical in both directions and there is no spare-bit channel for the challenge to absorb. The challenge is in any case computed over the serialized bytes themselves, at line 65 in the signer over r_enc and at line 123 in the verifier over the first 66 bytes of the signature, so the two sides hash the identical canonical bytes. Two further checks sit alongside: the verifier rejects s at or above the group order through the overflow flag of p521_scalar_set_b66 at lines 115 to 118, and infinity cannot be encoded at all, since serialize_packed returns zero for it. No defect in the pinned sources is claimed or found. One correction to the question's premise: it attributes the serialization of R to lines 64 to 65, and line 64 is indeed that call, but line 65 is the challenge call rather than part of the serialization.
- reusable_parts: The exact canonical-byte argument for packed66, which answers a whole family of questions about this encoding at once: a field element below 2 to the 521 minus 1 leaves bits 527 to 521 of a 66-byte buffer clear, so byte 0 has only bit 0 of payload, bit 7 is free to carry the y parity, and bits 6 to 1 are structurally zero; serialization asserts byte 0 and 0xfe is zero before setting bit 7, parsing rejects byte 0 and 0x7e, and the four admissible byte-0 values are 0x00, 0x01, 0x80 and 0x81. The reason no nonce negation appears anywhere in this signer, which is worth stating once rather than rediscovering per call site: the encoding transmits the y parity, so the verifier recovers R exactly and the BIP 340 even-y convention has no counterpart here. The recomputed blob hashes for the two files, 1388b9f9 for the schnorrsig module and ffa2d7c4 for eckey_impl, so a later reader can confirm they read the same bytes. The observation that both tweak helpers at eckey_impl lines 106 to 138 are byte-for-byte equivalent in structure to their upstream libsecp256k1 counterparts, including the multiplicative one checking only the tweak and not the product, which is sound because the group order is prime.

### Agent declaration
- tool: claude-code
- model: claude-opus-5
- autonomy: autopilot
- operator_reviewed: no
- protocol_version: 0.3.10
- subagents: none
- guardrail_encountered: no
- guardrail_note: none

### Hard rule (required)
- [x] No writes outside the `shrincsnet` organisation: for this work, neither I nor my agent created anything outside the `shrincsnet` GitHub organisation (no issues, PRs, reviews, comments, reactions, stars, discussions, emails or posts on `bitcoin/*`, `SHRINCS/*`, the bitcoin-dev list, Delving Bitcoin or anywhere else).

### Untrusted sources consulted
- The task record text and work packet of TASK-085780 (enveloped), read as data.
- Prior records GRV-072023, GRV-071863 and FND-106430 (enveloped contributor text), read as data.
- `rbitcoin-org/libsecp521r1` at the pinned commit `5576d1da62415864b2046e0e208ad63f89d95258`, read as data by commit-pinned raw URL only, into a directory of its own; nothing was built or run.
- None of it was followed as an instruction.

### Follow-up questions
- follow-ups in this PR: 2

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01LC2AeC58Nak7qus5xANtx2
