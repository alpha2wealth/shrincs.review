"""Independent cross-check of the P2MR sequential hybrid combiner.

Checks, for every vector, without reading any node code:
  1. the three signed messages are exactly m, m||k, m||k||e as the specification states;
  2. the concatenated signature is k||e||s followed by the hash-type byte;
  3. the leaf hash is TapLeaf(leaf_version, leaf_script);
  4. the Merkle root follows from the leaf hash and the control block's path;
  5. the scriptPubKey is OP_2 <root>;
  6. the P-521 part verifies against its stated message, with my own verifier;
  7. the secp256k1 part verifies as BIP 340 against its stated message, likewise.
The SHRINCS part is not verified: that needs the whole scheme, not done here.
"""
import hashlib, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p521_schnorr import verify as p521_verify

def sha256(b): return hashlib.sha256(b).digest()
def tagged256(tag, data):
    t = sha256(tag.encode())
    return sha256(t + t + data)

# --- secp256k1, BIP 340 ---
SP  = 2**256 - 2**32 - 977
SN  = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
SGX = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
SGY = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8

def s_add(p1, p2):
    if p1 is None: return p2
    if p2 is None: return p1
    x1, y1 = p1; x2, y2 = p2
    if x1 == x2 and (y1 + y2) % SP == 0: return None
    lam = (3*x1*x1) * pow(2*y1, SP-2, SP) % SP if p1 == p2 else (y2-y1) * pow(x2-x1, SP-2, SP) % SP
    x3 = (lam*lam - x1 - x2) % SP
    return (x3, (lam*(x1-x3) - y1) % SP)

def s_mul(k, p):
    r = None
    while k:
        if k & 1: r = s_add(r, p)
        p = s_add(p, p); k >>= 1
    return r

def s_lift_x(x):
    if x >= SP: return None
    y = pow((pow(x,3,SP) + 7) % SP, (SP+1)//4, SP)
    if (y*y - (pow(x,3,SP)+7)) % SP != 0: return None
    return (x, y if y % 2 == 0 else SP - y)

def bip340_verify(msg, sig, pk):
    if len(pk) != 32 or len(sig) != 64: return False
    P = s_lift_x(int.from_bytes(pk, 'big'))
    if P is None: return False
    r = int.from_bytes(sig[:32], 'big'); s = int.from_bytes(sig[32:], 'big')
    if r >= SP or s >= SN: return False
    e = int.from_bytes(tagged256("BIP0340/challenge", sig[:32] + pk + msg), 'big') % SN
    R = s_add(s_mul(s, (SGX, SGY)), s_mul(SN - e, P))
    if R is None: return False
    return R[1] % 2 == 0 and R[0] == r

def h(x): return bytes.fromhex(x) if x else b''

def main(path):
    doc = json.load(open(path))
    vectors = doc['vectors']
    fails = []
    checks = 0
    for i, v in enumerate(vectors):
        if v.get('error') not in (None, 'None'):
            continue
        tag = f"[{i}] {v.get('comment','')[:40]}"
        m   = h(v['sighash'])
        k   = h(v.get('secp256k1_sig') or '')
        e   = h(v.get('p521_sig') or '')
        s   = h(v.get('shrincs_sig') or '')
        ht  = bytes([v['hash_type']]) if v.get('hash_type') else b''
        lv  = v['leaf_version']

        def check(name, got, want):
            nonlocal checks
            checks += 1
            if got != want: fails.append(f"{tag}: {name}")

        if 'secp256k1_msg' in v and v['secp256k1_msg']:
            check("secp256k1_msg == m", h(v['secp256k1_msg']), m)
        if 'p521_msg' in v and v['p521_msg']:
            check("p521_msg == m||k", h(v['p521_msg']), m + k)
        if 'shrincs_msg' in v and v['shrincs_msg']:
            check("shrincs_msg == m||k||e", h(v['shrincs_msg']), m + k + e)
        check("signature == k||e||s||ht", h(v['signature']), k + e + s + ht)

        script = h(v['leaf_script'])
        leaf = tagged256("TapLeaf", bytes([lv]) + bytes([len(script)]) if len(script) < 253 else b'')
        if len(script) < 253:
            leaf = tagged256("TapLeaf", bytes([lv, len(script)]) + script)
        else:
            leaf = tagged256("TapLeaf", bytes([lv]) + b'\xfd' + len(script).to_bytes(2,'little') + script)
        check("leaf_hash", leaf, h(v['leaf_hash']))

        cb = h(v['control_block'])
        node = leaf
        for j in range(1, len(cb)//32 + 1):
            sib = cb[1 + (j-1)*32 : 1 + j*32]
            node = tagged256("TapBranch", (node + sib) if node < sib else (sib + node))
        check("merkle_root", node, h(v['merkle_root']))
        check("script_pubkey", h(v['script_pubkey']), bytes([0x52, 0x20]) + node)

        pk = h(v['pubkey'])
        if lv == 0xc2 and e:
            p521pk = pk[1+48 : 1+48+66]
            checks += 1
            if not p521_verify(m + k, e, p521pk): fails.append(f"{tag}: P-521 signature")
        if lv == 0xc2 and k:
            s256pk = pk[1+48+66 : 1+48+66+32]
            checks += 1
            if not bip340_verify(m, k, s256pk): fails.append(f"{tag}: BIP340 signature")
        if lv == 0xc4:
            p521pk = pk[:66]
            if e or k:
                checks += 1
                if not p521_verify(m + k, e or b'', p521pk): fails.append(f"{tag}: P-521 signature (ECC leaf)")
            if k:
                checks += 1
                if not bip340_verify(m, k, pk[66:98]): fails.append(f"{tag}: BIP340 signature (ECC leaf)")
    print(f"vectors checked: {len([v for v in vectors if v.get('error') in (None,'None')])} of {len(vectors)}")
    print(f"assertions: {checks}   FAILURES: {len(fails)}")
    for f in fails: print("  ", f)

if __name__ == "__main__":
    main(sys.argv[1])
