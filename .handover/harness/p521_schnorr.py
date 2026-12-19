"""Independent P-521 Schnorr verifier, written from the specification text only.

Spec (doc/p2mr-pqc.md, leaf version 0xc4): BIP 340 with 66-byte big-endian scalars and
field elements, even-Y x-only public keys, SHA-512 tagged hashes of the form
SHA512(SHA512(tag) || SHA512(tag) || data), challenge tag "P521Schnorr/challenge", and
no reduction of the challenge because n > 2^512.

No code from the node, from libsecp521r1 or from any reference implementation was read
while writing the arithmetic below.
"""
import hashlib, json, sys

P  = (1 << 521) - 1
A  = P - 3
B  = int("0051953EB9618E1C9A1F929A21A0B68540EEA2DA725B99B315F3B8B489918EF1"
         "09E156193951EC7E937B1652C0BD3BB1BF073573DF883D2C34F1EF451FD46B50"
         "3F00", 16)
GX = int("00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D"
         "3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5"
         "BD66", 16)
GY = int("011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E"
         "662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD1"
         "6650", 16)
N  = int("01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF"
         "FFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E9138"
         "6409", 16)

def tagged(tag: bytes, data: bytes) -> bytes:
    t = hashlib.sha512(tag).digest()
    return hashlib.sha512(t + t + data).digest()

def add(p1, p2):
    if p1 is None: return p2
    if p2 is None: return p1
    x1, y1 = p1; x2, y2 = p2
    if x1 == x2 and (y1 + y2) % P == 0: return None
    if p1 == p2:
        lam = (3 * x1 * x1 + A) * pow(2 * y1, P - 2, P) % P
    else:
        lam = (y2 - y1) * pow(x2 - x1, P - 2, P) % P
    x3 = (lam * lam - x1 - x2) % P
    return (x3, (lam * (x1 - x3) - y1) % P)

def mul(k, p):
    r = None
    while k:
        if k & 1: r = add(r, p)
        p = add(p, p); k >>= 1
    return r

def lift_x(x: int):
    """The point with this x whose y is even, or None."""
    if x >= P: return None
    rhs = (pow(x, 3, P) + A * x + B) % P
    y = pow(rhs, (P + 1) // 4, P)          # P = 3 mod 4
    if (y * y - rhs) % P != 0: return None
    return (x, y if y % 2 == 0 else P - y)

def verify(msg: bytes, sig: bytes, pubkey: bytes) -> bool:
    if len(pubkey) != 66 or len(sig) != 132: return False
    Pt = lift_x(int.from_bytes(pubkey, "big"))
    if Pt is None: return False
    r = int.from_bytes(sig[:66], "big")
    s = int.from_bytes(sig[66:], "big")
    if r >= P or s >= N: return False
    e = int.from_bytes(tagged(b"P521Schnorr/challenge",
                              sig[:66] + pubkey + msg), "big")   # no reduction: N > 2^512
    R = add(mul(s, (GX, GY)), mul(N - (e % N), Pt))
    if R is None: return False
    return R[1] % 2 == 0 and R[0] == r

if __name__ == "__main__":
    vectors = json.load(open(sys.argv[1]))
    agree = disagree = 0
    rows = []
    for i, v in enumerate(vectors):
        expect = str(v["valid"]).lower() == "true"
        got = verify(bytes.fromhex(v["msg"]), bytes.fromhex(v["sig"]), bytes.fromhex(v["pubkey"]))
        if got == expect: agree += 1
        else:
            disagree += 1
            rows.append((i, expect, got, v.get("comment", "")[:70]))
    print(f"vectors: {len(vectors)}   agree: {agree}   DISAGREE: {disagree}")
    for i, e, g, c in rows:
        print(f"  [{i}] expected {e}, independent verifier says {g} :: {c}")
