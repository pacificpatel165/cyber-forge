#!/usr/bin/env bash
# Week 6 one-time setup, run INSIDE the throwaway Ubuntu container.
# Installs everything the whole week needs up front (baked, not inline per-step).
set -e
apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
  openssl john hashcat pocl-opencl-icd ocl-icd-libopencl1 \
  argon2 whois xxd python3 python3-jwt python3-cryptography python3-bcrypt ca-certificates >/dev/null
id alice >/dev/null 2>&1 || useradd -m -s /bin/bash alice
echo "Auth tools ready:"
echo "  hashing : openssl passwd, mkpasswd (whois), argon2"
echo "  cracking: john (shadow \$6\$) + crack.py (portable raw-md5 / JWT / bcrypt); hashcat optional"
echo "  tokens  : python3 + pyjwt + cryptography"
echo
echo "Copy the demo helpers to a writable dir:"
echo "    cp -r /lab/demo ~/demo && cd ~/demo"
