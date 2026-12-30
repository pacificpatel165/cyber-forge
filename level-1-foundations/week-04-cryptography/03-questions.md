# Week 4 · Cryptography that matters — Questions

Answer without looking first, then expand **Show … answers** under each level to check. Write your answer under each question first.

## 🟩 Basic (recall + understanding)
1. Name crypto's three jobs and the tool for each (confidentiality, integrity, authenticity).
2. What is the "avalanche" property of a hash, and why does it make a hash useful for detecting tampering?
3. Why is hashing **not** encryption?
4. In symmetric encryption, what is the one hard operational problem — and which kind of crypto solves it?
5. In an **RSA** keypair, which key encrypts a message *to* you, and which key decrypts it?

<details><summary>🟩 Show Basic answers</summary>

1. **Confidentiality → encryption** (symmetric/asymmetric); **integrity → hashing / MAC**; **authenticity → digital signatures / certificates**.
2. Changing one bit of input flips about half the output bits, so *any* change — however small — produces a completely different digest. That makes the digest a tamper-evident fingerprint: if the data changed, the hash won't match.
3. Hashing is **one-way** and has a **fixed-size** output — you can't recover the input from the digest, so nothing is "hidden for later reading." Encryption is **reversible** with a key. A hash gives integrity, not confidentiality.
4. **Key distribution** — both sides need the same secret key, and getting it to both over an untrusted network is the hard part. **Asymmetric (public-key)** crypto solves it (encrypt a symmetric key with the recipient's public key).
5. Others encrypt to you with your **public** key; only your **private** key decrypts. (Signing is the reverse: sign with private, verify with public.)

</details>

## 🟦 Mid (apply + analyse)
1. `AES-CBC` vs `AES-GCM`: what does GCM give you that CBC alone doesn't, and why does that matter?
2. You must send a 50 MB file secretly to someone you've never shared a password with. Describe the **hybrid** scheme you'd use and why you don't just RSA-encrypt the whole file.
3. A colleague stores passwords as `sha256(password)`. Give two reasons that's weak and what to use instead.
4. A digital signature verifies `Verified OK`. State precisely the two things that proves — and the one thing it does **not** prove.

<details><summary>🟦 Show Mid answers</summary>

1. **GCM is AEAD** (Authenticated Encryption with Associated Data): it encrypts **and** authenticates, so any tampering with the ciphertext is detected on decrypt. Plain **CBC only encrypts** — you'd need a separate MAC for integrity, and CBC-without-a-MAC has real attacks (padding oracles). GCM gives confidentiality + integrity in one step.
2. Generate a random **AES** key, encrypt the 50 MB file with AES (fast), then encrypt just that small AES key with the recipient's **RSA public** key; send both. You don't RSA-encrypt the whole file because asymmetric crypto is **slow** and can only encrypt data smaller than the key size — it's meant for bootstrapping a symmetric key, not bulk data. (This is exactly TLS/PGP.)
3. (a) It's **fast**, so an attacker can brute-force billions of guesses/second; (b) **no salt** means identical passwords share a hash and rainbow tables apply. Use a **slow, salted KDF**: argon2id, bcrypt, or scrypt.
4. It proves **integrity** (the content hasn't changed since signing) **and authenticity** (it was produced by the holder of that private key). It does **not** prove the signer is *trustworthy* or that the public key really belongs to who you think — that's what a **certificate / CA** adds.

</details>

## 🟪 Advanced (design + evaluate — architect level)
1. NetMind pushes config to devices over the management plane. Specify the crypto you'd require end to end — transport, server identity, and config-bundle integrity/authenticity — and name a concrete algorithm for each.
2. "We use TLS, so we're encrypted and safe." Give three ways that statement can still be false in practice.
3. Explain **forward secrecy**: what it protects against, why RSA key exchange lacks it, and what to use instead.
4. A system must protect data that stays secret for 25 years. What additional, forward-looking crypto concern applies, and what's the pragmatic action today?

<details><summary>🟪 Show Advanced answers</summary>

1. **Transport:** TLS 1.3 (AES-256-GCM) or SSH for the session. **Server/device identity:** mutual authentication with X.509 certificates from an internal **CA** (not self-signed, not trust-on-first-use in production), ECDSA/Ed25519 or RSA-3072 keys. **Config-bundle integrity + authenticity:** sign each bundle with the controller's private key (Ed25519 / RSA-PSS, SHA-256) and have the device verify before applying — so even a bundle pulled from storage is trusted only if the signature checks. (Integrity of the *stored* bundle is separate from TLS, which only protects it *in transit*.)
2. (a) **Weak settings** — TLS 1.0/1.1, RC4/3DES, or RSA key exchange (no forward secrecy); (b) **no/so broken authentication** — self-signed or unvalidated certs, hostname not checked, so an adversary-in-the-middle terminates TLS; (c) **endpoints** — data is plaintext before it enters and after it leaves TLS (at rest, in logs, in memory), so "TLS" says nothing about those.
3. **Forward secrecy (FS)** means a compromise of the server's long-term private key **later** can't decrypt **past** recorded sessions. Classic **RSA key exchange** lacks it: the client encrypts the session key to the server's RSA public key, so anyone who records traffic and later steals the private key decrypts everything. Use **ephemeral Diffie-Hellman (ECDHE)** — a fresh per-session key that's never stored — which TLS 1.3 mandates.
4. **"Harvest now, decrypt later":** an adversary can record ciphertext today and decrypt it once large **quantum computers** break RSA/ECC. For 25-year secrets, plan migration to **post-quantum cryptography** (NIST-standardised ML-KEM/ML-DSA), and favour **hybrid** (classical + PQC) key exchange where available. Pragmatic action today: inventory long-lived secrets, prefer AES-256 (symmetric is far more quantum-resistant), and track PQC support in your TLS stack.

</details>
