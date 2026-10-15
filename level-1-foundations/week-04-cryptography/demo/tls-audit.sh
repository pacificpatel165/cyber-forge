#!/usr/bin/env bash
# tls-audit.sh — quick TLS posture check for one endpoint.
# Usage: bash tls-audit.sh <host> <port>   (default 127.0.0.1 4443)
host="${1:-127.0.0.1}"; port="${2:-4443}"
echo "== Negotiated with the server (modern client) =="
openssl s_client -connect "$host:$port" -brief </dev/null 2>&1 | grep -Ei 'Protocol|Cipher|Verification' || true
echo
echo "== Full protocol/cipher grading =="
if command -v nmap >/dev/null; then
  nmap --script ssl-enum-ciphers -p "$port" "$host"
else
  echo "nmap not installed — install it, or test each protocol with: openssl s_client -tls1_0 / -tls1_1 ..."
fi
echo
echo "Flag anything weak: SSLv3, TLS 1.0/1.1, RC4, 3DES/DES, MD5/SHA-1, RSA key exchange (no forward secrecy)."
