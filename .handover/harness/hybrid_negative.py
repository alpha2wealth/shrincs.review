"""Independent check of the four negative hybrid vectors: the combiner must reject
each downgrade attempt. Written from the specification, no node code read."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p521_schnorr import verify as p521_verify
from hybrid_combiner import bip340_verify, h

def main(path):
    vs = json.load(open(path))['vectors']
    results = []
    for i, v in enumerate(vs):
        err = v.get('error')
        if err in (None, 'None'):
            continue
        m  = h(v['sighash']); k = h(v.get('secp256k1_sig') or ''); e = h(v.get('p521_sig') or '')
        pk = h(v['pubkey']); lv = v['leaf_version']
        p521pk  = pk[1+48:1+48+66] if lv == 0xc2 else pk[:66]
        s256pk  = pk[1+48+66:1+48+66+32] if lv == 0xc2 else pk[66:98]
        note = str(v.get('comment'))[:62]
        if 'P-521' in str(err):
            ok_bare  = p521_verify(m, e, p521pk)        # what the bad signer actually signed
            ok_bound = p521_verify(m + k, e, p521pk)    # what consensus requires
            results.append((i, err, note,
                            f"verifies over the bare message: {ok_bare}; over message||secp256k1_sig: {ok_bound}",
                            (not ok_bound)))
        elif 'secp256k1' in str(err):
            ok = bip340_verify(m, k, s256pk)
            results.append((i, err, note, f"verifies over the stated sighash: {ok}", (not ok)))
        else:
            results.append((i, err, note, "SHRINCS part, not verified here", None))
    print(f"negative vectors: {len(results)}")
    agree = 0
    for i, err, note, detail, verdict in results:
        mark = {True: "REJECTED as required", False: "ACCEPTED - DIVERGENCE", None: "not checkable here"}[verdict]
        if verdict: agree += 1
        print(f"  [{i}] {note}\n        expected error: {err}\n        {detail}\n        -> {mark}")
    print(f"\nindependently confirmed rejections: {agree} of {len([r for r in results if r[4] is not None])}")

if __name__ == "__main__":
    main(sys.argv[1])
