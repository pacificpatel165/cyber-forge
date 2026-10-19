# Week 4 · Cryptography that matters — Deep dive

> One sitting, ~40 min. The mechanism below the lab, then the AI/ML angle. Links are **optional** — skim now, follow later.

## The mechanism: what a TLS 1.3 handshake actually does

When your `s_client` connected, this happened in roughly one round trip (TLS 1.3 is faster than 1.2 on purpose):

1. **ClientHello** — the client sends supported versions, cipher suites, a random nonce, and (the key move) an **ephemeral Diffie-Hellman public key** (ECDHE — Elliptic-Curve Diffie-Hellman Ephemeral).
2. **ServerHello** — the server picks the suite, sends its own **ephemeral DH public key** and nonce. Both sides now independently compute the **same shared secret** from their own private half + the other's public half — a secret that **never travelled on the wire**.
3. The server sends its **certificate** and a **signature** over the handshake (proving it owns the cert's private key — this authenticates the server).
4. Both derive symmetric keys from the shared secret; everything after is **AES-GCM** (or ChaCha20-Poly1305) **application data**.

Two things worth seeing clearly:

- **Asymmetric sets up, symmetric runs.** The slow public-key math happens once (key agreement + the server's signature); the fast AEAD cipher carries all the bytes. That's the hybrid model you built by hand in B3.
- **Forward secrecy** falls out of step 2: because the DH keys are **ephemeral** (fresh per session, never stored), stealing the server's long-term private key *later* cannot decrypt *past* recorded sessions. TLS 1.3 **removed** the old RSA key-exchange precisely because it lacked this. In TLS 1.2 you had to choose an `ECDHE` suite to get it; in 1.3 it's mandatory.

**AEAD** (Authenticated Encryption with Associated Data) is the other modern default: AES-GCM and ChaCha20-Poly1305 encrypt and authenticate in one pass, so a tampered record is rejected, not silently decrypted. This is why "encrypt-then-separate-MAC" hand-rolling is obsolete.


## How both sides get the same key without ever sending it (plain words)

A common — but wrong — mental model is: *"the client encrypts the data with the server's public key and the server's private key, and the reverse the other way."* That's not what happens, and getting it right is the whole point. TLS does a **key agreement** (Diffie–Hellman), which is easiest to picture as **mixing paint**:

1. Everyone agrees on a **public base colour** (say **yellow**) — sent in the clear, no secret.
2. The **client** picks a **secret colour** (**red** = its ephemeral private key), mixes it with yellow → **orange**, and sends **orange** (its public key). Red never leaves the client.
3. The **server** picks its own **secret colour** (**blue**), mixes it with yellow → **green**, and sends **green**. Blue never leaves the server.
4. The client takes the server's **green** and mixes in its own **red** → **brown**.
5. The server takes the client's **orange** and mixes in its own **blue** → **brown** — the *same* brown.

Both sides now hold the identical **brown** = the shared secret, yet **brown was never sent** — only yellow, orange and green crossed the wire. An eavesdropper sees all three and still can't make brown, because "un-mixing" paint (recovering a secret colour from a public mix) is the hard maths the security rests on. That shared secret becomes the **AES-GCM key** for the rest of the session.

Two things the analogy makes obvious:

- **It's symmetric in roles.** Each side combines *its own private half* with *the other's public half*. Neither "encrypts to" the other — they independently **derive** the same key. (That's why your mental model of "client-public + server-private" isn't quite it: both halves do the mixing, and nothing gets encrypted during the agreement itself.)
- **The certificate is a separate job.** Paint-mixing gives you a shared key with *somebody*, but not *who*. The server's **certificate + signature** (step 3 of the handshake above) is what proves that somebody is really `lab.local`, not an impostor in the middle. **Key agreement = privacy; certificate = identity.**

![Diffie-Hellman key agreement, shown as mixing paint](img/key-exchange.svg)

## The AI/ML angle — security *on* encrypted traffic

Here's the part that connects to your telemetry/ML background: modern detection increasingly works **without decrypting** TLS, because most traffic (including malware command-and-control) is now encrypted.

- **TLS fingerprinting (JA3 / JA4).** The ClientHello is sent in the clear and its exact field ordering/extensions are characteristic of the *client software*. Hashing those fields gives a **JA3/JA4 fingerprint** — so a particular malware family or a specific library stands out even though the payload is encrypted. This is a feature, not a model by itself.
- **Encrypted-traffic classification.** Packet sizes, timing, and byte-distribution (not content) feed ML models that classify application or flag anomalies on TLS flows — the same shape as the network-telemetry anomaly detection in your NetMind work, pointed at TLS metadata instead of SNMP/gNMI counters.
- **Certificate & handshake anomalies.** Freshly-issued free certs, self-signed certs on a server that should have a CA-issued one, odd JA3 + rare SNI combinations — all are high-signal features for a SIEM. You now know what each of those fields *is*, which is exactly what makes you able to engineer the detection later (Level 3).

**Honest caveat:** fingerprints drift (JA3 changes with library updates) and can be spoofed, so these are *signals* for triage, not verdicts — the same "enumerate then judge" discipline from Week 2's pytm triage.

## Optional links (follow on a revisit)
- [The Illustrated TLS 1.3 Connection](https://tls13.xargs.org) — every handshake byte, annotated (the paint-mixing above, drawn out packet by packet).
- `man 1 openssl`, and the sub-pages `openssl-enc`, `openssl-dgst`, `openssl-pkeyutl`, `openssl-s_client` (read on your WSL Ubuntu; the minimal container has no man pages — `apt-get install -y manpages manpages-dev man-db` adds them).
- Cryptographic Right Answers (Latacora) — a current "use this, not that" cheat-sheet.
- NIST post-quantum project (ML-KEM / ML-DSA) — where transport crypto is heading.
