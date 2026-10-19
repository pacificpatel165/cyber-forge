# Week 4 · Cryptography that matters — Practice

> One sitting, ~45 min. A from-memory drill in your container, plus **one optional** guided room. Do the drill; expand the model answers only after you've tried.

## Core drill — from memory, in the container (~30 min)

Spin up a fresh box (`bash start-lab.sh`, then `bash /lab/setup.sh`, then `mkdir -p ~/crypto && cd ~/crypto`) and do these **without looking at the lab file**:

1. **Fingerprint and tamper.** Hash a file, change one character, hash again, and state in one line what the difference proves. _(hint: `sha256sum`)_
2. **Lock and unlock.** Symmetric-encrypt a secret, decrypt it back, then show a wrong key fails. _(hint: `openssl enc -aes-256-cbc -pbkdf2`)_
3. **Send without a shared secret.** Make an RSA keypair, encrypt a note to the public key, decrypt with the private key. _(hint: `genpkey`, `pkey -pubout`, `pkeyutl`)_
4. **Prove who sent it.** Sign a file, verify it, then tamper it and show verification fails. _(hint: `openssl dgst -sign/-verify`)_
5. **Hybrid.** Encrypt a file with a random AES key, encrypt that AES key with the RSA public key, then reverse it. Say in one line why real systems do it this way.
6. **Write the one-paragraph finding** for a weak TLS endpoint: "Host X at port P accepts weak protocol/cipher Y; impact Z; remediate with W."

> **Done when:** you did all six from memory and step 6 reads like a real audit note.

<details><summary>Show model answers</summary>

**1.**
```bash
printf 'hello\n' > f; A=$(sha256sum f | cut -d' ' -f1)   # original
printf 'hellO\n' > f; B=$(sha256sum f | cut -d' ' -f1)   # ONE character changed (capital O)
echo "$A"; echo "$B"
[ "$A" = "$B" ] && echo "SAME" || echo "DIFFERENT — tamper detected"
```
*Proves:* changing a single character gives a completely different digest (`DIFFERENT`), so a hash detects tampering (integrity). (If you hash the *same* content twice you get `SAME` — that's determinism, not tampering.)

**2.**
```bash
echo secret > s.txt
openssl enc -aes-256-cbc -pbkdf2 -salt -pass pass:k1 -in s.txt -out s.enc
openssl enc -d -aes-256-cbc -pbkdf2 -pass pass:k1 -in s.enc -out s.dec
diff -q s.txt s.dec && echo "MATCH — decrypted correctly" || echo "NO MATCH"
openssl enc -d -aes-256-cbc -pbkdf2 -pass pass:WRONG -in s.enc -out /dev/null                # "bad decrypt"
```

**3.**
```bash
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out priv.pem
openssl pkey -in priv.pem -pubout -out pub.pem
echo hi > n.txt
openssl pkeyutl -encrypt -pubin -inkey pub.pem -in n.txt -out n.enc
openssl pkeyutl -decrypt -inkey priv.pem -in n.enc -out n.dec
diff -q n.txt n.dec && echo "MATCH — only the private key could open it" || echo "NO MATCH"
```
You encrypted with a key you could publish; only the private key opens it — no pre-shared secret needed.

**4.**
```bash
openssl dgst -sha256 -sign priv.pem -out n.sig n.txt
openssl dgst -sha256 -verify pub.pem -signature n.sig n.txt      # Verified OK
echo tampered >> n.txt
openssl dgst -sha256 -verify pub.pem -signature n.sig n.txt      # Verification Failure
```
Proves integrity **and** authenticity (only the private-key holder could sign, and the content is unchanged).

**5.**
```bash
# --- sender: wrap a fast AES key with the slow RSA public key ---
openssl rand -hex 32 > aes.key                                               # random one-time AES key
openssl enc -aes-256-cbc -pbkdf2 -pass file:aes.key -in s.txt -out bulk.enc   # fast, symmetric, bulk data
openssl pkeyutl -encrypt -pubin -inkey pub.pem -in aes.key -out aes.key.enc   # slow, asymmetric, tiny (the key only)
# --- send bulk.enc + aes.key.enc ---

# --- recipient: unwrap the AES key with the private key, then decrypt the bulk ---
openssl pkeyutl -decrypt -inkey priv.pem -in aes.key.enc -out aes.key.out     # recover the AES key
openssl enc -d -aes-256-cbc -pbkdf2 -pass file:aes.key.out -in bulk.enc -out bulk.dec
diff -q s.txt bulk.dec && echo "MATCH — hybrid round-trip works" || echo "NO MATCH"
```
*Why:* asymmetric is slow and size-limited, so you use it once to protect a fast symmetric key — the file itself is done with AES. This is how TLS and PGP work.

**6. Model finding:**

> **Weak TLS configuration (Severity: Medium–High).** Host `lab.local` on port `4443` accepts **TLS 1.0/1.1 and 3DES/RC4 cipher suites** (confirmed with `nmap --script ssl-enum-ciphers`). **Impact:** these protocols/ciphers have practical attacks (BEAST/POODLE, Sweet32) and no forward secrecy, so an adversary on-path could downgrade the connection and recover or tamper with management-plane traffic. **Remediation:** restrict the endpoint to **TLS 1.3 (TLS 1.2 minimum)** with AEAD suites (AES-GCM / ChaCha20-Poly1305) and ECDHE key exchange; disable SSLv3/TLS1.0/1.1, RC4, 3DES, and MD5/SHA-1 signatures. **Verify:** re-run `ssl-enum-ciphers` — only TLS 1.2/1.3 AEAD rows remain, graded A.

*The finding shape (reuse everywhere): **where** (host:port) → **what** (the weak setting, with evidence) → **so what** (impact) → **fix + verify**.*

</details>

## Optional guided room (later, not required)

TryHackMe has free crypto rooms ("Cryptography Basics", "Hashing Basics") that drill these same primitives with guided checks. Natural extra reps; the drill above is enough to lock in the week.

**Rules of engagement:** test TLS only against your own servers (`openssl s_server`), lab targets, or sanctioned test sites (`badssl.com`). Never scan or probe your employer's endpoints, your ISP, or any host you don't own.
