#!/usr/bin/env python3
"""Week 6 helper: a VULNERABLE verifier vs a HARDENED one.
Usage:  python3 vuln_verify.py <token> [pubkey.pem]
Shows how the naive verifier accepts alg:none and algorithm-confusion forgeries,
and how pinning the algorithm + verifying claims rejects them.
"""
import sys, json, base64, hmac, hashlib

def ub64u(s): return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))
def b64u(b):  return base64.urlsafe_b64encode(b).rstrip(b"=").decode()

def naive_accept(tok, key):
    """Trusts the header's alg and uses whatever key it has. DO NOT DO THIS."""
    h,p,s = tok.split(".")
    alg = json.loads(ub64u(h))["alg"]
    if alg == "none":
        return True                                   # <-- classic bypass
    if alg == "HS256":
        exp = b64u(hmac.new(key, (h+"."+p).encode(), hashlib.sha256).digest())
        return hmac.compare_digest(exp, s)            # <-- confusion if key is an RSA pubkey
    return False

def main():
    tok = sys.argv[1]
    key = open(sys.argv[2],"rb").read() if len(sys.argv)>2 else b"secret"
    claims = json.loads(ub64u(tok.split(".")[1]))
    print("claims in token:", claims)
    print("VULNERABLE verifier accepts:", naive_accept(tok, key))
    # hardened: PyJWT, pin the algorithm, require exp (and you would require aud/iss too)
    import jwt
    try:
        dec = jwt.decode(tok, key, algorithms=["RS256"], options={"require":["exp"]})
        print("HARDENED verifier accepts (role=%s)" % dec.get("role"))
    except Exception as e:
        print("HARDENED verifier rejects:", type(e).__name__)

if __name__ == "__main__":
    main()
