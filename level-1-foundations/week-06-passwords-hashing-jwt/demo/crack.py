#!/usr/bin/env python3
"""Portable wordlist cracker for the lab — pure Python, no GPU/OpenCL needed.
It hashes each wordlist candidate the same way and compares — the exact loop
a real cracker runs, just slower (thousands/sec here vs billions/sec on a GPU).

Usage:
  python3 crack.py md5    <hexdigest> <wordlist>   # raw unsalted MD5
  python3 crack.py sha256 <hexdigest> <wordlist>   # raw unsalted SHA-256
  python3 crack.py jwt    <token>     <wordlist>   # HS256 JWT secret
"""
import sys, hashlib, hmac, base64, time

def crack_raw(algo, target, words):
    h = {"md5": hashlib.md5, "sha256": hashlib.sha256}[algo]
    for w in words:
        if h(w.encode()).hexdigest() == target.lower():
            return w
    return None

def crack_jwt(token, words):
    hdr, pl, sig = token.strip().split(".")
    signing = (hdr + "." + pl).encode()
    for w in words:
        mac = base64.urlsafe_b64encode(
            hmac.new(w.encode(), signing, hashlib.sha256).digest()).rstrip(b"=").decode()
        if mac == sig:
            return w
    return None

if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(__doc__); sys.exit(1)
    mode, target, wl = sys.argv[1], sys.argv[2], sys.argv[3]
    words = [l.rstrip("\n") for l in open(wl, encoding="utf-8", errors="ignore") if l.strip()]
    t = time.time()
    found = crack_jwt(target, words) if mode == "jwt" else crack_raw(mode, target, words)
    dt = time.time() - t
    rate = int(len(words) / dt) if dt > 0 else len(words)
    print(f"{'CRACKED' if found else 'not found'}: {found!r}   "
          f"({len(words)} candidates in {dt:.3f}s on this CPU)")
