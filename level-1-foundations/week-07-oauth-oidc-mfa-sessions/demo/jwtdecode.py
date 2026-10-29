#!/usr/bin/env python3
"""Decode a JWT's header + payload with NO verification (base64url is reversible).
Usage:  python3 jwtdecode.py <token>     |     <cmd that prints a token> | python3 jwtdecode.py
"""
import sys, json, base64
def ub64(s): return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))
tok = (sys.argv[1] if len(sys.argv) > 1 else sys.stdin.read()).strip()
h, p, _ = tok.split(".")
print("header :", json.dumps(json.loads(ub64(h))))
print("payload:", json.dumps(json.loads(ub64(p)), indent=2))
