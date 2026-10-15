# Week 4 · Cryptography that matters — Lab

> Everything runs in a throwaway Ubuntu container you own. Each step is a 5–15 minute block with a clear **"you should see this"** result. Do Part A first for quick wins, then move down the ladder. You'll *use* crypto with **OpenSSL** (the standard command-line toolkit), not implement it.

![Symmetric vs asymmetric vs the hybrid model TLS uses](img/crypto-models.svg)

---

## Contents

- [Set up the throwaway box (one time)](#set-up-the-throwaway-box-one-time)
- [Part A — Basic (Tue): hashing and symmetric encryption (quick wins)](#part-a--basic-tue-hashing-and-symmetric-encryption-quick-wins)
  - [A1. A hash is a tamper-evident fingerprint (~10 min)](#a1-a-hash-is-a-tamper-evident-fingerprint-10-min)
  - [A2. Symmetric encryption — one shared key (~10 min)](#a2-symmetric-encryption--one-shared-key-10-min)
- [Part B — Intermediate (Wed): asymmetric keys, signatures, and the hybrid trick (~45 min)](#part-b--intermediate-wed-asymmetric-keys-signatures-and-the-hybrid-trick-45-min)
  - [B1. A keypair, and encrypting to a public key (~15 min)](#b1-a-keypair-and-encrypting-to-a-public-key-15-min)
  - [B2. Digital signatures — integrity + authenticity (~15 min)](#b2-digital-signatures--integrity--authenticity-15-min)
  - [B3. The hybrid model by hand — this IS how TLS/PGP work (~15 min)](#b3-the-hybrid-model-by-hand--this-is-how-tlspgp-work-15-min)
- [Part C — Advanced (Thu): a tiny CA, and watching a real TLS handshake (~30 min)](#part-c--advanced-thu-a-tiny-ca-and-watching-a-real-tls-handshake-30-min)
  - [C1. Build a 2-cert Certificate Authority (CA) (~15 min)](#c1-build-a-2-cert-certificate-authority-ca-15-min)
  - [C2. Watch a real TLS handshake (~15 min)](#c2-watch-a-real-tls-handshake-15-min)
- [Part D — Detect & fix, like a defender (Fri): audit a TLS configuration (~30 min)](#part-d--detect--fix-like-a-defender-fri-audit-a-tls-configuration-30-min)
- [What "good" looks like this week](#what-good-looks-like-this-week)

---

## Set up the throwaway box (one time)

> **Fastest path** — from your WSL repo, run:
>
> ```bash
> cd ~/MyWorkSpace/AI_Projects/Cyber-Forge/level-1-foundations/week-04-cryptography
> bash start-lab.sh
> ```
>
> It launches the disposable container — grouped under the **cyber-forge** project in Docker Desktop — with this folder mounted read-only at `/lab`, auto-removed on `exit`. Then inside: `bash /lab/setup.sh` and `cp -r /lab/demo ~/demo 2>/dev/null; cd ~ && mkdir -p crypto && cd crypto`.

Manual equivalent:

```bash
docker run -it --rm ubuntu:22.04 bash
apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq openssl xxd nmap ca-certificates >/dev/null
useradd -m -s /bin/bash alice
mkdir -p ~/crypto && cd ~/crypto      # a scratch dir to work in
openssl version                        # VERIFY: OpenSSL 3.x
```

---

## Part A — Basic (Tue): hashing and symmetric encryption (quick wins)

### A1. A hash is a tamper-evident fingerprint (~10 min)

```bash
printf 'hello\n' > msg.txt
sha256sum msg.txt                       # a 64-hex-char digest
printf 'Hello\n' > msg2.txt             # ONE byte different (capital H)
sha256sum msg2.txt                      # COMPLETELY different digest — that's "avalanche"
```
> **You should see:** two digests with almost nothing in common, even though the inputs differ by one bit. That's how a digest detects tampering: any change, however tiny, changes the fingerprint.

Same thing with the OpenSSL tool, and see why old hashes are shorter/weaker:

```bash
openssl dgst -sha256 msg.txt            # 256-bit = 64 hex chars
openssl dgst -md5    msg.txt            # 128-bit = 32 hex chars — MD5 is BROKEN, shown only for contrast
```
> **Takeaway:** hashing gives **integrity** only. It hides nothing (not confidentiality) and anyone can recompute it (not authenticity). Never store passwords as a plain hash — that's a Level-2 lesson.

### A2. Symmetric encryption — one shared key (~10 min)

Encrypt a file with **AES-256** (Advanced Encryption Standard), then decrypt it back:

```bash
echo "the crown jewels: admin/Sup3rSecret" > secret.txt
openssl enc -aes-256-cbc -pbkdf2 -salt -pass pass:hunter2 -in secret.txt -out secret.enc
ls -l secret.txt secret.enc             # BEFORE/AFTER sizes
xxd secret.enc | head -3                # the ciphertext is unreadable bytes (starts with "Salted__")
```
> **You should see:** `secret.enc` is binary gibberish — the plaintext is gone. (`-pbkdf2` turns your passphrase into a proper key; `-salt` makes the same text encrypt differently each time.)

Decrypt with the **right** key, then watch the **wrong** key fail:

```bash
openssl enc -d -aes-256-cbc -pbkdf2 -pass pass:hunter2 -in secret.enc -out secret.dec
diff secret.txt secret.dec && echo "MATCH — decrypted correctly"
openssl enc -d -aes-256-cbc -pbkdf2 -pass pass:wrongpass -in secret.enc -out /dev/null
```
> **You should see:** the right password round-trips exactly (`MATCH`); the wrong password prints **`bad decrypt`**. One shared secret both locks and unlocks — which raises the real question: **how do two machines agree on that secret over an untrusted network?** Part B answers it.

---

## Part B — Intermediate (Wed): asymmetric keys, signatures, and the hybrid trick (~45 min)

### B1. A keypair, and encrypting to a public key (~15 min)

```bash
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out priv.pem   # PRIVATE key (keep secret)
openssl pkey -in priv.pem -pubout -out pub.pem                               # PUBLIC key (shareable)
ls -l priv.pem pub.pem
head -1 priv.pem; head -1 pub.pem       # note: "PRIVATE KEY" vs "PUBLIC KEY"
```

Now encrypt a short message with the **public** key — only the **private** key can open it:

```bash
echo "meet me at the key-exchange" > note.txt
openssl pkeyutl -encrypt -pubin -inkey pub.pem -in note.txt -out note.enc   # anyone can do this
openssl pkeyutl -decrypt        -inkey priv.pem -in note.enc -out note.dec  # only the key owner can
diff note.txt note.dec && echo "MATCH — only the private key could decrypt"
```
> **You should see:** `MATCH`. You encrypted with a key you could publish to the world, yet only the private-key holder can read it. That's how you send a secret to someone **without** pre-sharing a password. (Try `-decrypt` with only `pub.pem` — it can't; the public key decrypts nothing.)

### B2. Digital signatures — integrity + authenticity (~15 min)

Signing is the mirror image: sign with the **private** key, verify with the **public** key.

```bash
openssl dgst -sha256 -sign priv.pem -out note.sig note.txt       # sign (only the owner can)
openssl dgst -sha256 -verify pub.pem -signature note.sig note.txt # verify (anyone can)
```
> **You should see:** `Verified OK`. Now tamper with the file and re-verify:

```bash
printf 'meet me at the OTHER place\n' > note_tampered.txt
openssl dgst -sha256 -verify pub.pem -signature note.sig note_tampered.txt
```
> **You should see:** `Verification Failure`. A signature proves **both** that the content is unchanged (integrity) **and** that the holder of the private key produced it (authenticity) — exactly what you need before trusting a config push or a software update.

### B3. The hybrid model by hand — this IS how TLS/PGP work (~15 min)

Asymmetric is slow, so real systems use it only to protect a fast symmetric key. Build that:

```bash
# 1) make a random AES key and encrypt the big file with it (fast, symmetric)
openssl rand -hex 32 > aes.key
openssl enc -aes-256-cbc -pbkdf2 -pass file:aes.key -in secret.txt -out bulk.enc

# 2) encrypt the little AES key with the recipient's PUBLIC key (slow, asymmetric — but tiny input)
openssl pkeyutl -encrypt -pubin -inkey pub.pem -in aes.key -out aes.key.enc

# --- you now send bulk.enc + aes.key.enc. Only the private-key holder can recover the AES key. ---

# 3) recipient: decrypt the AES key with the PRIVATE key, then decrypt the bulk
openssl pkeyutl -decrypt -inkey priv.pem -in aes.key.enc -out aes.key.out
openssl enc -d -aes-256-cbc -pbkdf2 -pass file:aes.key.out -in bulk.enc -out bulk.dec
diff secret.txt bulk.dec && echo "MATCH — hybrid decrypt works"
```
> **You should see:** `MATCH`. You just reproduced the core of **TLS and PGP**: public-key crypto protects a one-time symmetric key, and the symmetric key does the heavy lifting. Fast *and* no pre-shared secret.

---

## Part C — Advanced (Thu): a tiny CA, and watching a real TLS handshake (~30 min)

### C1. Build a 2-cert Certificate Authority (CA) (~15 min)

A public key becomes trustworthy when a **CA** signs it into a **certificate**. Make a root CA, then a server cert it signs:

```bash
# Root CA: a self-signed certificate (it vouches for itself — the trust anchor)
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt -days 3650 \
  -subj "/CN=CyberForge Root CA"

# Server: make a key + signing request, then the CA signs it into a cert
openssl req -newkey rsa:2048 -nodes -keyout srv.key -out srv.csr -subj "/CN=lab.local"
openssl x509 -req -in srv.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out srv.crt -days 365

# Inspect what you built
openssl x509 -in srv.crt -noout -subject -issuer         # subject=lab.local, issuer=CyberForge Root CA
openssl verify -CAfile ca.crt srv.crt                    # VERIFY: "srv.crt: OK" — the chain checks out
```
> **You should see:** `srv.crt: OK`. The server cert's **subject** is `lab.local` and its **issuer** is your CA — and `verify` confirms the signature chain. That subject→issuer→root chain is exactly what your browser walks for every HTTPS site. Try `openssl x509 -in srv.crt -text -noout` to read the whole certificate.

### C2. Watch a real TLS handshake (~15 min)

Serve your cert locally and connect to it, printing the handshake. In **one** container shell start the server:

```bash
openssl s_server -accept 4443 -cert srv.crt -key srv.key -www &   # a tiny HTTPS server on :4443
```

Then connect and read the handshake:

```bash
openssl s_client -connect 127.0.0.1:4443 -brief </dev/null
```
> **You should see:** the negotiated **protocol (TLS 1.3)** and **cipher** (e.g. `TLS_AES_256_GCM_SHA384`), the peer certificate chain, and (because you didn't trust your own CA) a **verification error** — expected, since your CA isn't in the system trust store. Add `-CAfile ca.crt` and the verification passes:

```bash
openssl s_client -connect 127.0.0.1:4443 -CAfile ca.crt -brief </dev/null   # now "Verification: OK"
```

To see every handshake message (ClientHello, ServerHello, certificate, key exchange, then encrypted application data), drop `-brief` and add `-msg -state`. Identify which part is **asymmetric** (the key exchange + certificate, at the start) and which is **symmetric** (everything after "Handshake done"). *(Prefer the GUI? Capture with `tcpdump -i lo -w tls.pcap port 4443` and open `tls.pcap` in **Wireshark on Windows**, filter `tls.handshake` — same messages, visual.)*

---

## Part D — Detect & fix, like a defender (Fri): audit a TLS configuration (~30 min)

Scan your own server for weak protocols and ciphers — the exact check you'd run on a device's management plane:

```bash
nmap --script ssl-enum-ciphers -p 4443 127.0.0.1    # grades each protocol/cipher the server accepts
```
> **You should see:** a per-protocol list with letter grades. A modern default (TLS 1.3, AES-GCM) grades **A**. The finding you write up flags anything weak: **SSL 3.0 / TLS 1.0 / TLS 1.1**, **RC4 / 3DES / DES**, **MD5 / SHA-1 signatures**, or **RSA key exchange** (no forward secrecy).

Prove a fix: restart the server forcing only strong settings, then re-scan:

```bash
kill %1 2>/dev/null                                  # stop the old server
openssl s_server -accept 4443 -cert srv.crt -key srv.key -tls1_3 -www &   # TLS 1.3 only
nmap --script ssl-enum-ciphers -p 4443 127.0.0.1    # the weak-protocol rows are gone
```
> **You should see:** only TLS 1.3 with AEAD ciphers remains. That **enumerate → grade → tighten → re-scan** loop is how you harden any TLS endpoint — a web server, a NETCONF-over-TLS port, or a broker. (For practice against intentionally-broken public endpoints, `badssl.com` is a sanctioned test site: `openssl s_client -connect expired.badssl.com:443 -brief </dev/null` shows a real expiry failure.)

**Clean up:** `kill %1` stops the server; `exit` destroys the whole container.

---

## What "good" looks like this week

You can pick the right primitive for a goal without thinking: hash for integrity, AES-GCM for confidentiality, a signature for authenticity, and the hybrid pattern to combine them over a network. You can read a certificate, explain a TLS handshake in terms of "asymmetric to set up, symmetric to run," and audit a TLS endpoint for weak settings. That's the working crypto literacy a security architect uses every day.
