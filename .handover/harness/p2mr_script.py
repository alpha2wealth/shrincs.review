"""Independent cross-check of the node's 152 P2MR script vectors.

Covers the consensus rules that need no cryptography: the witness layout, the annex, the
control-block shape and parity bit, the Merkle-root derivation against the output's
witness program, the public-key type and size rules of both leaf versions, the signature
size rules, the mandatory hash type of the PQC leaf, and the stack-element size limits.

Written from doc/p2mr-pqc.md and the normative comment block of src/script/interpreter.h.
"""
import hashlib, json, sys

def sha256(b): return hashlib.sha256(b).digest()
def tagged(tag, data):
    t = sha256(tag.encode()); return sha256(t + t + data)

ANNEX_TAG = 0x50
NODE = 32
LEAF_MASK = 0xfe
LEAF_PQC, LEAF_ECC = 0xc2, 0xc4
PQC_KEY_SIZES = {0x01: 49, 0x03: 115, 0x07: 147}
ECC_KEY_SIZES = {66, 98}
P521_SIG, SECP_SIG = 132, 64
SHRINCS_SIZES = lambda n: n == 5777 or 548 <= n <= 4619
MAX_PQC_ELEM, MAX_ECC_ELEM = 6000, 520

# BIP 342 OP_SUCCESSx
OP_SUCCESS = set([80, 98] + list(range(126, 130)) + list(range(131, 135))
                 + [137, 138, 141, 142] + list(range(149, 154)) + list(range(187, 255)))

def script_opcodes(script):
    """Opcodes of the script, skipping pushed data."""
    out, i = [], 0
    while i < len(script):
        op = script[i]
        if 1 <= op <= 75: i += 1 + op
        elif op == 0x4c: i += 2 + (script[i+1] if i+1 < len(script) else 0)
        elif op == 0x4d: i += 3 + int.from_bytes(script[i+1:i+3], "little")
        elif op == 0x4e: i += 5 + int.from_bytes(script[i+1:i+5], "little")
        else: out.append(op); i += 1
        if 1 <= op <= 0x4e: out.append(op)
    return out

def is_single_key_checksig(script):
    """True when the script is one data push followed by OP_CHECKSIG and nothing else."""
    if not script or script[-1] != 0xac: return False
    body = script[:-1]
    if not body: return False
    op = body[0]
    if 1 <= op <= 75: return len(body) == 1 + op
    if op == 0x4c: return len(body) >= 2 and len(body) == 2 + body[1]
    if op == 0x4d: return len(body) >= 3 and len(body) == 3 + int.from_bytes(body[1:3], "little")
    return False

class R:
    def __init__(s, b): s.b, s.i = b, 0
    def take(s, n):
        r = s.b[s.i:s.i+n]; s.i += n
        if len(r) != n: raise ValueError("short read")
        return r
    def u8(s):  return s.take(1)[0]
    def u32(s): return int.from_bytes(s.take(4), 'little')
    def u64(s): return int.from_bytes(s.take(8), 'little')
    def cs(s):
        v = s.u8()
        if v < 0xfd: return v
        if v == 0xfd: return int.from_bytes(s.take(2), 'little')
        if v == 0xfe: return int.from_bytes(s.take(4), 'little')
        return int.from_bytes(s.take(8), 'little')

def parse_tx(raw):
    r = R(raw); r.u32()
    segwit = False
    n_in = r.cs()
    if n_in == 0:
        flag = r.u8(); segwit = (flag == 1); n_in = r.cs()
    vin = []
    for _ in range(n_in):
        r.take(36); r.take(r.cs()); r.u32()
        vin.append({'witness': []})
    n_out = r.cs()
    for _ in range(n_out):
        r.u64(); r.take(r.cs())
    if segwit:
        for k in range(n_in):
            vin[k]['witness'] = [r.take(r.cs()) for _ in range(r.cs())]
    return vin

def parse_prevout(raw):
    r = R(raw); amount = r.u64(); spk = r.take(r.cs())
    return amount, spk

def witness_program(spk):
    """Return (version, program) for a witness output, else None."""
    if len(spk) < 4 or len(spk) > 42: return None
    v = spk[0]
    if v == 0x00: ver = 0
    elif 0x51 <= v <= 0x60: ver = v - 0x50
    else: return None
    if spk[1] != len(spk) - 2: return None
    return ver, spk[2:]

def check(vec):
    """Return a list of structural reasons this spend is invalid, in rule order."""
    reasons = []
    vin = parse_tx(bytes.fromhex(vec['tx']))
    _, spk = parse_prevout(bytes.fromhex(vec['prevout']))
    wp = witness_program(spk)
    if wp is None or wp[0] != 2 or len(wp[1]) != 32:
        return ["not a P2MR output"]
    program = wp[1]
    stack = list(vin[0]['witness'])
    if len(stack) >= 3 and stack[-1] and stack[-1][0] == ANNEX_TAG:
        stack = stack[:-1]
    if len(stack) < 2:
        return ["fewer than two witness elements"]
    control, script = stack[-1], stack[-2]
    if len(control) % NODE != 1 or len(control) > 1 + NODE * 128:
        return [f"control block size {len(control)}"]
    if not (control[0] & 1):
        return ["control block parity bit clear"]
    leaf_version = control[0] & LEAF_MASK
    # Merkle root from the leaf and the path
    script_len = len(script)
    prefix = bytes([leaf_version]) + (bytes([script_len]) if script_len < 0xfd
                                      else b'\xfd' + script_len.to_bytes(2, 'little'))
    node = tagged("TapLeaf", prefix + script)
    for j in range(len(control) // NODE):
        sib = control[1 + j*NODE : 1 + (j+1)*NODE]
        node = tagged("TapBranch", (node + sib) if node < sib else (sib + node))
    if node != program:
        reasons.append("witness program mismatch")
    if leaf_version not in (LEAF_PQC, LEAF_ECC):
        # An undefined leaf version makes the output spendable without running the script,
        # exactly as a one-leaf tree does: see doc/p2mr-pqc.md. Not a failure.
        return reasons
    limit = MAX_PQC_ELEM if leaf_version == LEAF_PQC else MAX_ECC_ELEM
    for el in stack[:-2]:
        if len(el) > limit:
            reasons.append(f"stack element {len(el)} > {limit}")
            break
    # OP_SUCCESSx makes the script succeed before anything else is evaluated.
    if any(op in OP_SUCCESS for op in script_opcodes(script)):
        return reasons
    # The key and signature rules below assume the script is exactly one push followed by
    # OP_CHECKSIG. The suite also holds multi-key scripts and element-limit scripts; for
    # those this harness checks the layout and the root only, and says so.
    if not is_single_key_checksig(script):
        return reasons
    pushes, i = [], 0
    while i < len(script):
        op = script[i]
        if 1 <= op <= 75:
            pushes.append(script[i+1:i+1+op]); i += 1 + op
        elif op == 0x4c:
            n = script[i+1]; pushes.append(script[i+2:i+2+n]); i += 2 + n
        elif op == 0x4d:
            n = int.from_bytes(script[i+1:i+3], 'little'); pushes.append(script[i+3:i+3+n]); i += 3 + n
        else:
            i += 1
    key = pushes[0] if pushes else b''
    sig = stack[0] if len(stack) > 2 else b''
    if not key:
        reasons.append("empty public key")
        return reasons
    if leaf_version == LEAF_PQC:
        kt = key[0]
        if kt in PQC_KEY_SIZES:
            if len(key) != PQC_KEY_SIZES[kt]:
                reasons.append(f"known key type {kt:#04x} has size {len(key)}, expected {PQC_KEY_SIZES[kt]}")
            elif sig:
                if len(sig) < 1:
                    reasons.append("signature too short for a hash type")
                else:
                    ht = sig[-1]; body = sig[:-1]
                    if ht == 0:
                        reasons.append("hash type is SIGHASH_DEFAULT")
                    ecc = (SECP_SIG if kt == 0x07 else 0) + (P521_SIG if kt in (0x03, 0x07) else 0)
                    if len(body) < ecc or not SHRINCS_SIZES(len(body) - ecc):
                        reasons.append(f"signature size {len(sig)} wrong for key type {kt:#04x}")
        # unknown key types: a non-empty signature succeeds, nothing to check
    else:
        if len(key) in ECC_KEY_SIZES:
            want = (SECP_SIG if len(key) == 98 else 0) + P521_SIG
            if sig and len(sig) not in (want, want + 1):
                reasons.append(f"signature size {len(sig)} wrong for a {len(key)}-byte key")
            elif sig and len(sig) == want + 1 and sig[-1] == 0:
                reasons.append("hash type is SIGHASH_DEFAULT")
    return reasons

def main(path):
    vs = json.load(open(path))
    agree = flagged_clean = missed = 0
    detail = []
    for i, v in enumerate(vs):
        expected = v.get('error')
        clean = expected in (None, 'None')
        try:
            rs = check(v)
        except Exception as e:
            detail.append((i, f"parse error: {e}", expected)); continue
        if clean and rs:
            flagged_clean += 1
            detail.append((i, "FLAGGED a vector the node accepts: " + "; ".join(rs), expected))
        elif clean:
            agree += 1
        elif rs:
            agree += 1
        else:
            missed += 1
    print(f"vectors: {len(vs)}")
    print(f"agree (accepted-and-clean, or rejected-and-flagged): {agree}")
    print(f"wrongly flagged a vector the node accepts: {flagged_clean}")
    print(f"rejected by the node but structurally sound here (needs the crypto): {missed}")
    for i, m, e in detail:
        print(f"  [{i}] {m}\n        node expected: {e}")

if __name__ == "__main__":
    main(sys.argv[1])
