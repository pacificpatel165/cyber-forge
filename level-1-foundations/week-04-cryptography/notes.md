# Week 4 · Cryptography that matters — my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections are below the line. -->

## My capture

### What I learned (in my own words)


### The three jobs of crypto (and the tool for each)
1. Confidentiality —
2. Integrity —
3. Authenticity —

### The hybrid model in one sentence (why TLS uses both)


### What broke / gotchas (mine)


### Follow-ups / questions for next week


---

# Glossary — abbreviations & keywords

Quick lookup for every term this week throws at you. (The trust *around* keys - CA, X.509, chains - is in the Week 5 glossary.)

| Term | Meaning |
|---|---|
| **The 3 jobs** | **Confidentiality** (hide it) · **Integrity** (detect tampering) · **Authenticity** (prove who sent it) |
| **Plaintext / Ciphertext** | the readable message / its encrypted form |
| **Symmetric encryption** | one **shared** key encrypts *and* decrypts - fast, for bulk data |
| **AES** (Advanced Encryption Standard) | the standard symmetric cipher; **AES-256** = 256-bit key |
| **CBC / GCM** | AES modes: CBC (Cipher Block Chaining, integrity added separately) vs **GCM** (authenticated) |
| **AEAD** (Authenticated Encryption with Associated Data) | encryption that *also* guarantees integrity (AES-GCM, ChaCha20-Poly1305) |
| **IV / nonce** (Initialization Vector) | a unique per-message value so identical plaintext encrypts differently |
| **PBKDF2** (Password-Based Key Derivation Function 2) | derives an encryption key from a password + salt |
| **Salt** | random added before hashing/KDF so identical inputs differ |
| **Asymmetric / public-key** | a **keypair**: public key encrypts/verifies, private key decrypts/signs |
| **RSA** | the classic public-key algorithm (encryption + signatures) |
| **ECC / ECDSA / ECDHE** | Elliptic-Curve Crypto; ECDSA = EC signatures, **ECDHE** = EC Diffie-Hellman Ephemeral (key agreement) |
| **Diffie-Hellman (DH)** | two parties derive a **shared secret** over a public channel without ever sending it |
| **Ephemeral / Forward secrecy** | a fresh per-session key (the "E" in ECDHE) so a later key leak can't decrypt past traffic |
| **Hash** | a one-way, fixed-size digest - for integrity |
| **SHA-256 / SHA-2** | the current secure hash family; **MD5 / SHA-1** = broken (collisions) |
| **Collision** | two different inputs with the same hash - breaks a hash function |
| **Digital signature** | sign with the **private** key, verify with the **public** key (authenticity + integrity + non-repudiation) |
| **Hybrid encryption** | asymmetric to agree/exchange a key, then symmetric for the bulk data - **how TLS and PGP work** |
| **Session key** | the symmetric key used for the actual traffic, derived during the handshake |
| **TLS** (Transport Layer Security) | the protocol securing data in transit (HTTPS); TLS 1.3 is current |
| **Handshake** | the TLS negotiation that authenticates and derives the session keys |
| **PGP** (Pretty Good Privacy) | email/file encryption built on the hybrid model |
| **PKI** (Public Key Infrastructure) | the trust *around* public keys - the whole of Week 5 |
| **Key / Keypair** | the secret(s): symmetric = one shared key; asymmetric = public + private |
| **PEM / base64** | text encodings for binary keys/data (`-----BEGIN...-----`) |

# Reference

## 1. Setup (throwaway container)

```bash
bash start-lab.sh            # disposable Ubuntu, grouped under 'cyber-forge'
bash /lab/setup.sh           # openssl, xxd, nmap; user 'alice'
mkdir -p ~/crypto && cd ~/crypto
```

## 2. The three jobs — never blur them

| Goal | Tool | OpenSSL |
|---|---|---|
| Confidentiality (hide) | encryption (AES / RSA) | `openssl enc`, `openssl pkeyutl -encrypt` |
| Integrity (unchanged) | hash / MAC | `sha256sum`, `openssl dgst -sha256` |
| Authenticity (who) | signature / cert | `openssl dgst -sign/-verify`, `openssl x509` |

Encryption ≠ integrity; hashing ≠ encryption. TLS gives all three at once.

## 3. OpenSSL commands that matter

```bash
# hash
sha256sum file ; openssl dgst -sha256 file
# symmetric (AES-256) — -pbkdf2 derives the key; -salt randomises
openssl enc -aes-256-cbc -pbkdf2 -salt -pass pass:PW -in f -out f.enc
openssl enc -d -aes-256-cbc -pbkdf2 -pass pass:PW -in f.enc -out f.dec      # wrong PW -> "bad decrypt"
# keypair
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out priv.pem
openssl pkey -in priv.pem -pubout -out pub.pem
# asymmetric encrypt (small data only!)
openssl pkeyutl -encrypt -pubin -inkey pub.pem -in m -out m.enc
openssl pkeyutl -decrypt        -inkey priv.pem -in m.enc -out m.dec
# sign / verify
openssl dgst -sha256 -sign priv.pem -out f.sig f
openssl dgst -sha256 -verify pub.pem -signature f.sig f                     # tamper f -> "Verification Failure"
# mini CA + server cert
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt -days 3650 -subj "/CN=Root CA"   # req -x509 = self-signed cert (root signs itself); x509 -req below = CA signs a CSR
openssl req -newkey rsa:2048 -nodes -keyout srv.key -out srv.csr -subj "/CN=lab.local"
openssl x509 -req -in srv.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out srv.crt -days 365
openssl verify -CAfile ca.crt srv.crt ; openssl x509 -in srv.crt -text -noout
# TLS handshake + audit
openssl s_server -accept 4443 -cert srv.crt -key srv.key -www &
openssl s_client -connect 127.0.0.1:4443 -CAfile ca.crt -brief </dev/null   # add -msg -state to see messages
nmap --script ssl-enum-ciphers -p 4443 127.0.0.1
# capture the handshake on the wire (tcpdump/tshark are baked into setup.sh)
tcpdump -i lo -w tls.pcap port 4443 & TD=$!; sleep 1
openssl s_client -connect 127.0.0.1:4443 -CAfile ca.crt -brief </dev/null; sleep 1; kill $TD
tshark -r tls.pcap -Y tls          # labelled: Client Hello / Server Hello / Application Data
# Wireshark GUI: copy the pcap OUT before 'exit' (container is --rm), from a 2nd WSL terminal:
#   docker cp cf-week-04-cryptography:/root/crypto/C-tls/tls.pcap /mnt/c/Users/<you>/Desktop/
```

## 4. Hybrid model (= TLS / PGP)

Asymmetric is slow + size-limited → use it ONCE to protect a random symmetric key; AES does the bulk.
`AES(file)` + `RSA_pub(aes_key)` sent together; recipient `RSA_priv` -> aes_key -> `AES-d(file)`.

## 5. Current vs broken (2026)

- Hash: **SHA-256/SHA-3** ✔ · MD5, SHA-1 ✘
- Symmetric: **AES-256-GCM, ChaCha20-Poly1305** ✔ · DES/3DES, RC4, AES-ECB ✘
- Asymmetric: **RSA-3072+, ECC (P-256, Curve25519)** ✔ · RSA-1024 ✘
- Transport: **TLS 1.3** ✔ (1.2 ok) · SSLv3, TLS 1.0/1.1 ✘
- Passwords: **argon2id/bcrypt/scrypt** ✔ · plain/salted SHA ✘
- **Forward secrecy** = ephemeral ECDHE; RSA key exchange has none (removed in TLS 1.3).
- **AEAD** (GCM) = encrypt + authenticate in one step.

## 6. Gotchas

| Symptom | Cause | Fix |
|---|---|---|
| `openssl enc` warns about deprecated key derivation | missing `-pbkdf2` | always add `-pbkdf2` |
| RSA encrypt fails on a big file | asymmetric can only encrypt data smaller than the key | use the hybrid model (AES for the file, RSA for the AES key) |
| `s_client` shows a verify error on your own server | your CA isn't in the system trust store | pass `-CAfile ca.crt` |
| `man` pages missing in the container | minimal image strips them | read on WSL, or `apt-get install -y manpages manpages-dev man-db` |
| `tcpdump: command not found` | not in the minimal image | `apt-get install -y tcpdump tshark` first |
| captured `tls.pcap` gone after `exit` | the lab container is `--rm` and `/lab` is read-only | `docker cp cf-week-04-cryptography:/root/crypto/C-tls/tls.pcap <win-path>` from a 2nd terminal **before** exit |
| TLS 1.3: no "Certificate" packet in the capture | 1.3 encrypts the handshake after ServerHello — the cert shows as "Application Data" | expected; that's a 1.3 privacy improvement over 1.2 |
| `-CAfile ca.crt` → `certificate signature failure` (num=7) | ca.crt doesn't match the key that signed srv.crt — leftover files from an earlier run | `rm -f ca.* srv.*` and rebuild C1 → C2 together |
| `Address already in use` restarting s_server | old server still bound to 4443; `kill %1` hit the wrong job number | `pkill -f s_server` (by name), or `kill "$SRV"` if you saved the PID |
| `docker: command not found` | ran `docker cp`/`docker exec` INSIDE the container | docker runs on the **host** (WSL); open a new WSL window |

## 7. AI/ML + STRIDE tie-in

- Security now works **on encrypted traffic**: JA3/JA4 TLS fingerprints, packet-size/timing ML, cert/handshake anomalies — same shape as NetMind telemetry anomaly detection, pointed at TLS metadata. Signals for triage, not verdicts.
- STRIDE: encryption counters **Information disclosure**; hashing/MAC counters **Tampering**; signatures/certs counter **Spoofing** and give **non-repudiation** (anti-**Repudiation**).
