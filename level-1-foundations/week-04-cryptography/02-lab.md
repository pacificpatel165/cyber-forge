# Week 4 · Cryptography that matters — Lab

> Everything runs in a throwaway Ubuntu container you own. Each step is a 5–15 minute block with a clear **"you should see this"** result. Do Part A first for quick wins, then move down the ladder. You'll *use* crypto with **OpenSSL** (the standard command-line toolkit), not implement it.

![Symmetric vs asymmetric vs the hybrid model TLS uses](img/crypto-models.svg)

---

## Contents

- [How to read this lab (so nothing is run blindly)](#how-to-read-this-lab-so-nothing-is-run-blindly)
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
  - [C3. See the actual packets — text first, Wireshark optional (~10 min)](#c3-see-the-actual-packets--text-first-wireshark-optional-10-min)
- [Part D — Detect & fix, like a defender (Fri): audit a TLS configuration (~30 min)](#part-d--detect--fix-like-a-defender-fri-audit-a-tls-configuration-30-min)
- [What "good" looks like this week](#what-good-looks-like-this-week)

---

## How to read this lab (so nothing is run blindly)

Every command block is followed by a small table with three columns:

| Column | Meaning |
|---|---|
| **Command** | the exact command you ran |
| **What it does** | plain-English purpose + the key flags |
| **Reads → Writes** | the input file(s) it consumes → the output file(s) it produces |

Follow the **Reads → Writes** column down a section and you can see the *chain*: the file one command writes is the file the next command reads. That is the whole point — each step hands something to the next, and the diagrams show the same flow as a picture.

**Each Part works in its own folder** (`~/crypto/A-basics`, `B-keys`, `C-tls`) so experiments never collide and you can redo any one Part from scratch without the others' files lying around.

---

## Set up the throwaway box (one time)

> **Fastest path** — from your WSL repo, run:
>
> ```bash
> cd ~/MyWorkSpace/AI_Projects/Cyber-Forge/level-1-foundations/week-04-cryptography
> bash start-lab.sh
> ```
>
> It launches the disposable container — grouped under the **cyber-forge** project in Docker Desktop — with this folder mounted read-only at `/lab`, auto-removed on `exit`. Then inside: `bash /lab/setup.sh` and `cp -r /lab/demo ~/demo 2>/dev/null; mkdir -p ~/crypto`.

Manual equivalent:

```bash
docker run -it --rm ubuntu:22.04 bash
apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq openssl xxd nmap ca-certificates >/dev/null
useradd -m -s /bin/bash alice
mkdir -p ~/crypto                      # parent for the per-part folders below
openssl version                        # VERIFY: OpenSSL 3.x
```

---

## Part A — Basic (Tue): hashing and symmetric encryption (quick wins)

```bash
mkdir -p ~/crypto/A-basics && cd ~/crypto/A-basics   # Part A lives here
```

![Hashing is a one-way fingerprint; symmetric encryption uses one key both ways](img/hashing-symmetric.svg)

### A1. A hash is a tamper-evident fingerprint (~10 min)

```bash
printf 'hello\n' > msg.txt
sha256sum msg.txt                       # a 64-hex-char digest
printf 'Hello\n' > msg2.txt             # ONE byte different (capital H)
sha256sum msg2.txt                      # COMPLETELY different digest — that's "avalanche"
```

| Command | What it does | Reads → Writes |
|---|---|---|
| `printf 'hello\n' > msg.txt` | create a tiny plaintext file | → `msg.txt` |
| `sha256sum msg.txt` | compute the **SHA-256** (Secure Hash Algorithm, 256-bit) fingerprint | `msg.txt` → prints digest |
| `printf 'Hello\n' > msg2.txt` | the same text with one bit flipped | → `msg2.txt` |
| `sha256sum msg2.txt` | fingerprint of the changed file — note it shares *nothing* with the first | `msg2.txt` → prints digest |

> **You should see:** two digests with almost nothing in common, even though the inputs differ by one bit. That's how a digest detects tampering: any change, however tiny, changes the fingerprint.

Same thing with the OpenSSL tool, and see why old hashes are shorter/weaker:

```bash
openssl dgst -sha256 msg.txt            # 256-bit = 64 hex chars
openssl dgst -md5    msg.txt            # 128-bit = 32 hex chars — MD5 is BROKEN, shown only for contrast
```

| Command | What it does | Reads → Writes |
|---|---|---|
| `openssl dgst -sha256 msg.txt` | same digest as `sha256sum`, via OpenSSL | `msg.txt` → prints digest |
| `openssl dgst -md5 msg.txt` | **MD5** (Message-Digest 5), 128-bit — shown only to contrast; collisions are trivial today, never use it | `msg.txt` → prints digest |

> **Takeaway:** hashing gives **integrity** only. It hides nothing (not confidentiality) and anyone can recompute it (not authenticity). Never store passwords as a plain hash — that's a Level-2 lesson.

### A2. Symmetric encryption — one shared key (~10 min)

Encrypt a file with **AES-256** (Advanced Encryption Standard), then decrypt it back:

```bash
echo "the crown jewels: admin/Sup3rSecret" > secret.txt
openssl enc -aes-256-cbc -pbkdf2 -salt -pass pass:hunter2 -in secret.txt -out secret.enc
ls -l secret.txt secret.enc             # BEFORE/AFTER sizes
xxd secret.enc | head -3                # the ciphertext is unreadable bytes (starts with "Salted__")
```

| Command | What it does | Reads → Writes |
|---|---|---|
| `echo … > secret.txt` | a "sensitive" plaintext to protect | → `secret.txt` |
| `openssl enc -aes-256-cbc -pbkdf2 -salt -pass pass:hunter2 …` | encrypt. `-aes-256-cbc` = AES in **CBC** (Cipher Block Chaining) mode; `-pbkdf2` = **Password-Based Key Derivation Function 2** turns your passphrase into a real key; `-salt` = random bytes so the same text encrypts differently each time | `secret.txt` → `secret.enc` |
| `xxd secret.enc \| head -3` | dump the first bytes as hex — proves it's unreadable | `secret.enc` → prints hex |

> **You should see:** `secret.enc` is binary gibberish — the plaintext is gone, and it begins with the marker `Salted__`.

Decrypt with the **right** key, then watch the **wrong** key fail:

```bash
openssl enc -d -aes-256-cbc -pbkdf2 -pass pass:hunter2 -in secret.enc -out secret.dec
diff secret.txt secret.dec && echo "MATCH — decrypted correctly"
openssl enc -d -aes-256-cbc -pbkdf2 -pass pass:wrongpass -in secret.enc -out /dev/null
```

| Command | What it does | Reads → Writes |
|---|---|---|
| `openssl enc -d … -pass pass:hunter2` | `-d` = decrypt with the **same** key used to encrypt | `secret.enc` → `secret.dec` |
| `diff secret.txt secret.dec` | prove the round-trip is byte-for-byte identical | `secret.txt`, `secret.dec` → MATCH |
| `openssl enc -d … -pass pass:wrongpass` | decrypt with a wrong key on purpose | `secret.enc` → **`bad decrypt`** error |

> **You should see:** the right password round-trips exactly (`MATCH`); the wrong password prints **`bad decrypt`**. One shared secret both locks and unlocks — which raises the real question: **how do two machines agree on that secret over an untrusted network?** Part B answers it.

---

## Part B — Intermediate (Wed): asymmetric keys, signatures, and the hybrid trick (~45 min)

```bash
mkdir -p ~/crypto/B-keys && cd ~/crypto/B-keys       # Part B lives here (fresh folder)
```

### B1. A keypair, and encrypting to a public key (~15 min)

```bash
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out priv.pem   # PRIVATE key (keep secret)
openssl pkey -in priv.pem -pubout -out pub.pem                               # PUBLIC key (shareable)
ls -l priv.pem pub.pem
head -1 priv.pem; head -1 pub.pem       # note: "PRIVATE KEY" vs "PUBLIC KEY"
```

| Command | What it does | Reads → Writes |
|---|---|---|
| `openssl genpkey -algorithm RSA …2048 -out priv.pem` | generate a 2048-bit **RSA** (Rivest–Shamir–Adleman) keypair; the file holds the **private** half | → `priv.pem` |
| `openssl pkey -in priv.pem -pubout -out pub.pem` | extract the **public** half from the private key | `priv.pem` → `pub.pem` |
| `head -1 …` | show the PEM banner so you can tell the two files apart | prints header |

> **Dependency:** `pub.pem` is *derived from* `priv.pem` — you can always regenerate the public key from the private one, never the reverse.

Now encrypt a short message with the **public** key — only the **private** key can open it:

```bash
echo "meet me at the key-exchange" > note.txt
openssl pkeyutl -encrypt -pubin -inkey pub.pem -in note.txt -out note.enc   # anyone can do this
openssl pkeyutl -decrypt        -inkey priv.pem -in note.enc -out note.dec  # only the key owner can
diff note.txt note.dec && echo "MATCH — only the private key could decrypt"
```

| Command | What it does | Reads → Writes |
|---|---|---|
| `echo … > note.txt` | a short message (RSA can only encrypt data smaller than the key) | → `note.txt` |
| `openssl pkeyutl -encrypt -pubin -inkey pub.pem …` | encrypt **to** the public key — anyone with `pub.pem` can do this | `pub.pem`, `note.txt` → `note.enc` |
| `openssl pkeyutl -decrypt -inkey priv.pem …` | only the matching private key reverses it | `priv.pem`, `note.enc` → `note.dec` |

> **You should see:** `MATCH`. You encrypted with a key you could publish to the world, yet only the private-key holder can read it — a secret sent **without** pre-sharing a password. (Try `-decrypt` with `pub.pem`: it can't; the public key decrypts nothing.)

### B2. Digital signatures — integrity + authenticity (~15 min)

Signing is the mirror image: sign with the **private** key, verify with the **public** key.

```bash
openssl dgst -sha256 -sign priv.pem -out note.sig note.txt       # sign (only the owner can)
openssl dgst -sha256 -verify pub.pem -signature note.sig note.txt # verify (anyone can)
```

| Command | What it does | Reads → Writes |
|---|---|---|
| `openssl dgst -sha256 -sign priv.pem -out note.sig note.txt` | hash the file, then encrypt the hash with the **private** key = a signature | `priv.pem`, `note.txt` → `note.sig` |
| `openssl dgst -sha256 -verify pub.pem -signature note.sig note.txt` | re-hash the file and check the signature with the **public** key | `pub.pem`, `note.sig`, `note.txt` → `Verified OK` |

> **You should see:** `Verified OK`. Now tamper with the file and re-verify:

```bash
printf 'meet me at the OTHER place\n' > note_tampered.txt
openssl dgst -sha256 -verify pub.pem -signature note.sig note_tampered.txt
```

| Command | What it does | Reads → Writes |
|---|---|---|
| `printf … > note_tampered.txt` | a changed copy of the message | → `note_tampered.txt` |
| `openssl dgst … -verify … note_tampered.txt` | verify the **old** signature against the **changed** file | → `Verification failure` |

> **You should see:** `Verification failure`. A signature proves **both** that the content is unchanged (integrity) **and** that the holder of the private key produced it (authenticity) — exactly what you need before trusting a config push or a software update.

### B3. The hybrid model by hand — this IS how TLS/PGP work (~15 min)

Asymmetric crypto is slow and size-limited, so real systems use it only to protect a fast symmetric key. The diagram shows the file flow; the table underneath is the same flow in commands.

![Hybrid model file flow: AES encrypts the data, RSA wraps the AES key](img/hybrid-flow.svg)

**PGP = Pretty Good Privacy · TLS = Transport Layer Security** — both are exactly this pattern.

```bash
# this Part is self-contained: make its own plaintext
echo "the crown jewels: admin/Sup3rSecret" > secret.txt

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

| Step | Command | What it does | Reads → Writes |
|---|---|---|---|
| 1 | `openssl rand -hex 32 > aes.key` | generate a one-time random symmetric key | → `aes.key` |
| 1 | `openssl enc -aes-256-cbc … -pass file:aes.key …` | AES-encrypt the real data with that key (fast) | `secret.txt`, `aes.key` → `bulk.enc` |
| 2 | `openssl pkeyutl -encrypt -pubin -inkey pub.pem -in aes.key …` | wrap the **key** with the recipient's public key (tiny input, so RSA is fine) | `pub.pem`, `aes.key` → `aes.key.enc` |
| — | *send* | transmit `bulk.enc` + `aes.key.enc` over the wire | — |
| 3 | `openssl pkeyutl -decrypt -inkey priv.pem -in aes.key.enc …` | recipient unwraps the AES key with their private key | `priv.pem`, `aes.key.enc` → `aes.key.out` |
| 3 | `openssl enc -d … -pass file:aes.key.out -in bulk.enc …` | recipient uses the recovered key to decrypt the data | `aes.key.out`, `bulk.enc` → `bulk.dec` |

> **You should see:** `MATCH`. You just reproduced the core of **TLS and PGP**: public-key crypto protects a one-time symmetric key, and the symmetric key does the heavy lifting. Fast *and* no pre-shared secret.

---

## Part C — Advanced (Thu): a tiny CA, and watching a real TLS handshake (~30 min)

```bash
mkdir -p ~/crypto/C-tls && cd ~/crypto/C-tls         # Part C lives here (Part D reuses it)
```

### C1. Build a 2-cert Certificate Authority (CA) (~15 min)

A public key becomes trustworthy when a **CA** (Certificate Authority) signs it into a **certificate**. You'll build the chain in the diagram: a self-signed root, then a server certificate the root signs.

![Chain of trust: root CA signs the server certificate; verify walks the chain](img/cert-chain.svg)

```bash
# Root CA: a self-signed certificate (it vouches for itself — the trust anchor)
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt -days 3650 \
  -subj "/CN=CyberForge Root CA"

# Server: make a key + a CSR (Certificate Signing Request), then the CA signs it into a cert
openssl req -newkey rsa:2048 -nodes -keyout srv.key -out srv.csr -subj "/CN=lab.local"
openssl x509 -req -in srv.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out srv.crt -days 365

# Inspect what you built
openssl x509 -in srv.crt -noout -subject -issuer         # subject=lab.local, issuer=CyberForge Root CA
openssl verify -CAfile ca.crt srv.crt                    # VERIFY: "srv.crt: OK" — the chain checks out
```

| Command | What it does | Reads → Writes |
|---|---|---|
| `openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt …` | create the root CA in one shot: a new key **and** a self-signed cert. `-nodes` = don't password-encrypt the key (lab only) | → `ca.key`, `ca.crt` |
| `openssl req -newkey rsa:2048 -nodes -keyout srv.key -out srv.csr …` | the server's own key **and** a **CSR** — a request saying "please sign my public key for lab.local" | → `srv.key`, `srv.csr` |
| `openssl x509 -req -in srv.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out srv.crt …` | the CA signs the CSR → a real certificate (pubkey + identity + CA signature) | `srv.csr`, `ca.crt`, `ca.key` → `srv.crt` |
| `openssl x509 -in srv.crt -noout -subject -issuer` | read the cert's subject and issuer lines | `srv.crt` → prints |
| `openssl verify -CAfile ca.crt srv.crt` | check the signature chains up to a trusted root | `ca.crt`, `srv.crt` → `OK` |

> **You should see:** `srv.crt: OK`. The server cert's **subject** is `lab.local`, its **issuer** is your CA, and `verify` confirms the signature chain — the exact subject→issuer→root walk your browser does for every HTTPS site. Try `openssl x509 -in srv.crt -text -noout` to read the whole certificate.

### C2. Watch a real TLS handshake (~15 min)

Here's the part that usually feels like a black box. The diagram first, then the commands — match each numbered message to a step.

![TLS 1.3 handshake: client proposes, server chooses, certificate proves identity, both derive a shared key, then AES-GCM carries the data](img/tls-handshake.svg)

In **one** container shell, start the server:

```bash
openssl s_server -accept 4443 -cert srv.crt -key srv.key -www &   # a tiny HTTPS server on :4443
```

Then connect and read the handshake:

```bash
openssl s_client -connect 127.0.0.1:4443 -brief </dev/null
openssl s_client -connect 127.0.0.1:4443 -CAfile ca.crt -brief </dev/null   # now "Verification: OK"
```

| Command | What it does | Maps to the diagram |
|---|---|---|
| `openssl s_server -accept 4443 -cert srv.crt -key srv.key -www &` | run a TLS server on port 4443 presenting your cert; `&` backgrounds it | the **SERVER** side (holds `srv.crt` + `srv.key`) |
| `openssl s_client -connect 127.0.0.1:4443 -brief` | act as the browser; `-brief` prints just the negotiated result | the **CLIENT** side (steps 1–5) |
| add `-CAfile ca.crt` | tell the client to trust **your** CA | step 3 — cert now verifies: `Verification: OK` |

> **You should see:** the negotiated **protocol (TLS 1.3)** and **cipher** (`TLS_AES_256_GCM_SHA384`), the peer certificate, and — on the first connect — a **verification error** (your CA isn't trusted yet). The harmless `Can't use SSL_get_servername` line is just the `-www` test server talking. Add `-CAfile ca.crt` and it becomes `Verification: OK`.

To see every handshake message scroll past (ClientHello, ServerHello, Certificate, then encrypted application data), drop `-brief` and add `-msg -state`. Everything **before** "Handshake done" is the **asymmetric** setup (steps 1–4 in the diagram); everything **after** is **symmetric** AES-GCM data (step 5).

---

### C3. See the actual packets — text first, Wireshark optional (~10 min)

`-msg -state` shows the handshake from OpenSSL's point of view. To watch it **on the wire**, capture the traffic. Two tools are needed that the minimal image doesn't ship, so install them first (this also explains the `tcpdump: command not found` you hit):

```bash
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq tcpdump tshark >/dev/null
```

**Capture one handshake** — the `s_server` from C2 must still be running, and you must be in `~/crypto/C-tls`:

```bash
tcpdump -i lo -w tls.pcap port 4443 &        # record loopback traffic on :4443 to a file
TD=$!; sleep 1
openssl s_client -connect 127.0.0.1:4443 -CAfile ca.crt -brief </dev/null   # make ONE connection
sleep 1; kill $TD                            # stop the capture so the file is flushed
```

| Command | What it does | Reads → Writes |
|---|---|---|
| `tcpdump -i lo -w tls.pcap port 4443 &` | record every packet to/from port 4443 on the loopback interface into a capture file (`&` backgrounds it) | live traffic → `tls.pcap` |
| `openssl s_client … </dev/null` | generate exactly one handshake to capture | server → one TLS session |
| `kill $TD` | stop `tcpdump` so it finishes writing the file | → `tls.pcap` (closed) |

**Read it as text, right here (no GUI):**

```bash
tshark -r tls.pcap -Y tls          # dissect and show only the TLS records
```

> **You should see** the labelled messages, which map straight onto the C2 diagram:
>
> ```
> …  TLSv1    Client Hello                                              <- step 1
> …  TLSv1.3  Server Hello, Change Cipher Spec, Application Data, …     <- step 2
> …  TLSv1.3  Application Data                                          <- step 5 (encrypted)
> ```
>
> **A TLS 1.3 detail worth noticing:** everything after *Server Hello* — including the server's **certificate** — shows up as **"Application Data"**, not as a visible "Certificate" packet. That's because TLS 1.3 **encrypts the rest of the handshake** (TLS 1.2 sent the certificate in the clear). So "I can't find the certificate packet" is the protocol working as designed, not a mistake.
>
> *(No `tshark`? `tcpdump -r tls.pcap -n` reads the same file at the TCP level: you'll see the 3-way handshake, then the ~300-byte ClientHello and the ~1250-byte server response.)*

**Prefer the Wireshark GUI on Windows?** The capture lives **inside the disposable container**, and this week's folder is mounted **read-only**, so you must copy the file out **before you `exit`** (`exit` destroys the container and everything in it). From a **second WSL terminal** — leave the lab shell open:

```bash
# the container name is printed by start-lab.sh: cf-week-04-cryptography
docker cp cf-week-04-cryptography:/root/crypto/C-tls/tls.pcap /mnt/c/Users/<your-windows-user>/Desktop/tls.pcap
```

Then open `tls.pcap` in **Wireshark** on Windows and apply the display filter `tls` (or `tls.handshake`). Click the **Client Hello** and expand it to see the proposed cipher-suite list and the client's ephemeral key share — literally the "what the client proposes" box from the diagram.

---

## Part D — Detect & fix, like a defender (Fri): audit a TLS configuration (~30 min)

> Stay in `~/crypto/C-tls` — Part D audits the server and certificate you built in Part C.

Scan your own server for weak protocols and ciphers — the exact check you'd run on a device's management plane. Leave the `-www` server from C2 running (restart it if you killed it):

```bash
nmap --script ssl-enum-ciphers -p 4443 127.0.0.1    # grades each protocol/cipher the server accepts
```

| Command | What it does | Reads → Writes |
|---|---|---|
| `nmap --script ssl-enum-ciphers -p 4443 127.0.0.1` | connect repeatedly, offering old and new protocols, and grade everything the server accepts | live server → graded list |

> **You should see:** the default `-www` server accepts **TLS 1.2** with a long cipher list graded **A**. The finding you write up flags anything weak: **SSL 3.0 / TLS 1.0 / TLS 1.1**, **RC4 / 3DES / DES**, **MD5 / SHA-1 signatures**, or **`TLS_RSA_WITH_*`** suites — those use RSA key exchange and have **no forward secrecy** (prefer the `ECDHE` suites, which do).

Prove a fix: restart the server forcing TLS 1.3 only, then re-scan:

```bash
kill %1 2>/dev/null                                  # stop the old server
openssl s_server -accept 4443 -cert srv.crt -key srv.key -tls1_3 -www &   # TLS 1.3 only
nmap --script ssl-enum-ciphers -p 4443 127.0.0.1
```

> ⚠️ **Read the re-scan correctly.** The `nmap` in this image is **7.80**, and its `ssl-enum-ciphers` script **cannot enumerate TLS 1.3** ciphers. So against a TLS-1.3-only server you'll see the port **open but no cipher table at all** — that empty result means *"no old downgradable protocols are offered,"* which is the win. Don't read the blank as "scan failed." Confirm the old protocols are truly gone by trying to force one and watching it be refused:

```bash
openssl s_client -connect 127.0.0.1:4443 -tls1_2 </dev/null   # EXPECT failure: no TLS 1.2 on offer now
openssl s_client -connect 127.0.0.1:4443 -tls1_3 -brief </dev/null   # still works: TLS 1.3 only
```

| Command | What it does | Expected result |
|---|---|---|
| `openssl s_client … -tls1_2` | force the client to speak only TLS 1.2 | **fails** — server refuses (`unsupported protocol`) = the weak path is closed |
| `openssl s_client … -tls1_3 -brief` | force TLS 1.3 | **succeeds** — `Verification`/cipher line prints |

> **Takeaway:** that **enumerate → grade → tighten → re-scan (and confirm)** loop is how you harden any TLS endpoint — a web server, a NETCONF-over-TLS port, or a message broker. (For practice against intentionally-broken public endpoints, `badssl.com` is a sanctioned test site: `openssl s_client -connect expired.badssl.com:443 -brief </dev/null` shows a real expiry failure.)

**Clean up:** `kill %1` (or `kill %2`) stops the server; `exit` destroys the whole container and every file in it.

---

## What "good" looks like this week

You can pick the right primitive for a goal without thinking: hash for integrity, AES-GCM for confidentiality, a signature for authenticity, and the hybrid pattern to combine them over a network. You can read a certificate, explain a TLS handshake in terms of "asymmetric to set up, symmetric to run," and audit a TLS endpoint for weak settings. That's the working crypto literacy a security architect uses every day.
