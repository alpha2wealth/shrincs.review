"""Structural cross-check of the node's 41 SHRINCS vectors.

No hashing: this checks only the rules a verifier must apply before any cryptography —
the stateless/stateful indicator, the exact length implied by the indicator, the stateful
size bounds, and the leaf index bound. Written from src/crypto/shrincs.h's constants and
doc/p2mr-pqc.md; it reports, for every vector declared invalid, which structural rule
rejects it, and flags any valid vector these rules would wrongly reject.
"""
import json, sys

N = 16
WOTS_C_CHAINS_SIZE = 32 * N
FXMSS_HEIGHT = 255
FXMSS_INDEX_BITS = 64
STATEFUL_MIN, STATEFUL_MAX = 548, 4619
STATELESS = 5777

def first_failing_rule(sig: bytes):
    """The first structural rule that rejects this signature, or None if sound."""
    if not sig:
        return "empty signature"
    indicator = sig[0]
    if indicator == FXMSS_HEIGHT:
        return None if len(sig) == STATELESS else f"stateless size {len(sig)} != {STATELESS}"
    if not (STATEFUL_MIN <= len(sig) <= STATEFUL_MAX):
        return f"stateful size {len(sig)} outside [{STATEFUL_MIN},{STATEFUL_MAX}]"
    depth = FXMSS_HEIGHT - indicator
    idx_size = (min(depth, FXMSS_INDEX_BITS) + 7) // 8
    expected = 1 + N + idx_size + 2 + WOTS_C_CHAINS_SIZE + depth * N
    if len(sig) != expected:
        return f"size {len(sig)} != {expected} implied by indicator {indicator} (depth {depth})"
    leaf_index = int.from_bytes(sig[1 + N:1 + N + idx_size], 'big') if idx_size else 0
    if depth < FXMSS_INDEX_BITS and leaf_index >= (1 << depth):
        return f"leaf index {leaf_index} >= 2^{depth}"
    return None

def main(path):
    vectors = json.load(open(path))
    sound_valid = structural = crypto = 0
    wrongly_rejected = []
    print("INVALID vectors, by the rule that rejects them:")
    for i, v in enumerate(vectors):
        sig = bytes.fromhex(v['sig'])
        valid = str(v['valid']).lower() == 'true'
        rule = first_failing_rule(sig)
        if valid:
            if rule is None:
                sound_valid += 1
            else:
                wrongly_rejected.append((i, rule, v['comment'][:60]))
        elif rule is None:
            crypto += 1
            print(f"  [{i}] structure sound -> must be rejected by the hashing: {v['comment'][:66]}")
        else:
            structural += 1
            print(f"  [{i}] {rule}\n        {v['comment'][:66]}")
    total_valid = sum(1 for v in vectors if str(v['valid']).lower() == 'true')
    print(f"\nvalid vectors passing every structural rule: {sound_valid} of {total_valid}")
    if wrongly_rejected:
        print("DIVERGENCE - valid vectors these rules reject:")
        for i, r, c in wrongly_rejected:
            print(f"  [{i}] {r} :: {c}")
    else:
        print("no valid vector is rejected by any structural rule -> no divergence")
    print(f"invalid vectors caught by structure alone: {structural}; needing the crypto: {crypto}")

if __name__ == "__main__":
    main(sys.argv[1])
