# Week 4 · Cryptography that matters — Theory

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> 45 minutes, Monday. Only the crypto you need to reason about real systems — no number theory. Every idea maps to something you already secure on the wire (NETCONF-over-TLS, SSH, SNMPv3, IPsec).

---

## Contents

- [Crypto does three jobs — keep them separate](#crypto-does-three-jobs--keep-them-separate)
- [1. Hashing — a one-way fingerprint](#1-hashing--a-one-way-fingerprint)
- [2. Symmetric encryption — one shared key](#2-symmetric-encryption--one-shared-key)
- [3. Asymmetric (public-key) encryption — a keypair](#3-asymmetric-public-key-encryption--a-keypair)
- [4. The hybrid model — this is what TLS actually does](#4-the-hybrid-model--this-is-what-tls-actually-does)
- [5. Certificates & trust — the authenticity piece](#5-certificates--trust--the-authenticity-piece)
- [6. What's current vs broken (2026)](#6-whats-current-vs-broken-2026)
- [The through-line](#the-through-line)

---

## Crypto does three jobs — keep them separate

Most confusion comes from blurring these. Each uses different tools:

| Goal | Property | Tool | "Without it…" |
|---|---|---|---|
| **Confidentiality** | nobody else can read it | **encryption** (symmetric / asymmetric) | anyone on-path reads your config |
| **Integrity** | nobody changed it | **hashing / MAC** | a tampered firmware looks genuine |
| **Authenticity** | it's really from who it claims | **signatures / certificates** | you trust an impostor's config push |

Encryption is **not** integrity, and hashing is **not** encryption. TLS gives you all three at once, which is why people conflate them — but they're separate mechanisms underneath.

## 1. Hashing — a one-way fingerprint

A **cryptographic hash** (e.g. **SHA-256** = Secure Hash Algorithm, 256-bit) takes any input and returns a fixed-size digest. Properties that matter:

- **One-way:** you can't get the input back from the digest.
- **Deterministic:** same input → same digest, always.
- **Avalanche:** change one bit of input → ~half the output bits flip. So a digest is a tamper-evident fingerprint.
- **Collision-resistant:** you can't find two inputs with the same digest (this is what **MD5** and **SHA-1** lost — they're **broken**, don't use them for security).

Uses: file/firmware integrity, Git commit IDs, and — with a **salt** and a slow **KDF** (Key Derivation Function like bcrypt/argon2/PBKDF2) — password storage. Hashing alone gives integrity, **not** confidentiality (the data isn't hidden) and **not** authenticity (anyone can recompute a hash).

## 2. Symmetric encryption — one shared key

One secret key both encrypts and decrypts. **AES** (Advanced Encryption Standard, 128/256-bit) is the standard; it's fast, hardware-accelerated, good for bulk data.

- **Mode matters.** `AES-CBC` only encrypts (you must add a separate MAC for integrity). `AES-GCM` is **AEAD** (Authenticated Encryption with Associated Data) — it encrypts **and** authenticates in one step, so tampering is detected. Prefer GCM.
- **The hard problem:** both sides need the same key, so **how do you share it** over an untrusted network without someone grabbing it? That's the key-distribution problem — and it's what asymmetric crypto solves.

*Networking analogy:* SNMPv3's "priv" (privacy) uses a symmetric cipher; the shared key is the catch — it has to be provisioned to both ends.

## 3. Asymmetric (public-key) encryption — a keypair

Each party has a **keypair**: a **public key** (shareable) and a **private key** (secret). **RSA** and **elliptic-curve** (ECC: P-256, Curve25519) are the common families. Two independent uses:

- **Encrypt to someone:** anyone encrypts with your **public** key; only your **private** key decrypts. → confidentiality without pre-sharing a secret.
- **Sign something:** you sign with your **private** key; anyone verifies with your **public** key. → integrity **+** authenticity (only you could have signed, and the content is unchanged).

It's slow, so you never bulk-encrypt with it. You use it once to **bootstrap** a symmetric key.

*Networking analogy:* an SSH **host key** is a keypair — the server signs with its private key, your client verifies with the stored public key ("the authenticity of host … can't be established" is this check).

## 4. The hybrid model — this is what TLS actually does

Real protocols combine the two:

1. **Asymmetric** to agree on a fresh **symmetric** key (key exchange) and to **authenticate** the server via its **certificate**.
2. **Symmetric** (AES-GCM) for all the bulk data after that.

So TLS = "use slow public-key crypto briefly to set up fast symmetric crypto." You'll build this exact pattern by hand in the lab (encrypt a file with AES, encrypt the AES key with RSA) — that miniature *is* the shape of TLS and PGP.

## 5. Certificates & trust — the authenticity piece

A public key alone doesn't tell you **whose** it is. A **certificate** is a public key + identity (e.g. `CN=lab.local`) **signed by a Certificate Authority (CA)**. Your system trusts a set of root CAs; it verifies the chain of signatures up to one. That's how your browser knows a server's key really belongs to that domain. (Full PKI — Public Key Infrastructure — is Week 5; this week you build a tiny CA to see the mechanism.)

## 6. What's current vs broken (2026)

| Use | Current | Avoid / broken |
|---|---|---|
| Hash | SHA-256, SHA-3, BLAKE2 | **MD5, SHA-1** |
| Symmetric | AES-256-GCM, ChaCha20-Poly1305 | DES, 3DES, RC4, AES-ECB |
| Asymmetric | RSA-3072+, ECC (P-256, Curve25519) | RSA-1024 |
| Transport | **TLS 1.3** (1.2 ok) | SSL 3.0, TLS 1.0/1.1 |
| Passwords | argon2id, bcrypt, scrypt | plain/salted SHA, MD5 |

On the horizon: **post-quantum cryptography** (PQC) — a large quantum computer would break RSA/ECC, so NIST has standardised PQC algorithms (e.g. ML-KEM). You don't deploy it yet, but "harvest now, decrypt later" is why long-lived secrets are starting to migrate.

## The through-line

Week 3 was "who can run as root." This week is "who can read, change, or impersonate data in motion." In Level 2 you'll attack weak TLS and crack weak hashes; in Level 5 you'll design the crypto for NetMind's management plane. Everything starts from the three jobs in the table at the top — keep them separate and most crypto decisions become obvious.
