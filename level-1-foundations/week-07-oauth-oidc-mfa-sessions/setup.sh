#!/usr/bin/env bash
# Week 7 one-time setup, run INSIDE the throwaway Ubuntu container.
set -e
apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
  openssl curl ca-certificates oathtool \
  python3 python3-jwt python3-cryptography xxd >/dev/null
id alice >/dev/null 2>&1 || useradd -m -s /bin/bash alice
echo "Identity tools ready:"
echo "  tokens : python3 + pyjwt + cryptography (mock OIDC provider lives in demo/)"
echo "  oauth  : curl (walk the auth-code + PKCE flow), openssl (compute the PKCE challenge)"
echo "  mfa    : oathtool (TOTP / HOTP)"
echo
echo "Copy the demo helpers to a writable dir, then start the mock provider:"
echo "    cp -r /lab/demo ~/demo && cd ~/demo"
echo "    python3 mock_idp.py &        # mock OpenID Connect provider on 127.0.0.1:9000"
