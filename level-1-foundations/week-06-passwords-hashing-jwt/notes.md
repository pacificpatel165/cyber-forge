# Week 6 · Passwords, hashing and JWTs — my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections are below the line. -->

## My capture

### What I learned (in my own words)


### Why a fast hash is wrong for passwords (one sentence)


### Salt does ___ ; a slow KDF does ___ (and why you need both)


### The four JWT forge-tests (attack -> why it works -> fix)
- alg:none —
- weak HMAC secret —
- RS256/HS256 confusion —
- missing exp/aud —


### What broke / gotchas (mine)


### Follow-ups / questions for next week (OAuth2/OIDC + MFA)


---

# Glossary — abbreviations & keywords

Quick lookup for every term this week throws at you. (PKI/key terms also appear in Week 5; token terms carry into Week 7.)

| Term | Meaning |
|---|---|
| **Hash** | one-way function: same input -> fixed-size output, not reversible |
| **KDF** (Key Derivation Function) | a deliberately slow/costly hash made for passwords (bcrypt, scrypt, argon2) |
| **Salt** | unique per-user random mixed into the hash; kills rainbow tables + identical-password matches. **Not secret** |
| **Pepper** | a single *secret* value kept outside the DB (in an HSM/env var); a DB-only breach can't crack without it |
| **Work factor / cost** | the tunable rounds (bcrypt cost, argon2 time/memory) that make each guess expensive |
| **bcrypt** (`$2b$`) | password KDF with a cost factor (2^cost rounds); cost range 4-31 |
| **scrypt** | memory-hard password KDF |
| **argon2 / argon2id** | current-best password KDF (Password Hashing Competition, 2015); knobs m=memory, t=time, p=parallelism; `id` = hybrid |
| **yescrypt** (`$y$`) | Ubuntu's current default shadow scheme |
| **md5crypt / sha256crypt / sha512crypt** | crypt(3) schemes `$1$` / `$5$` / `$6$` |
| **MD5 / SHA-256** | fast general-purpose hashes - fine for integrity, wrong for passwords |
| **Rainbow table** | a precomputed hash->password lookup; salting defeats it |
| **/etc/shadow** | Linux password file: `user:$id$salt$digest:...` |
| **c/s** | candidates (guesses) per second a cracker achieves |
| **HMAC** (Hash-based Message Authentication Code) | a keyed hash `HMAC(secret, data)` - integrity + authenticity; **HS256 = HMAC-SHA256** |
| **JWT** (JSON Web Token) | `header.payload.signature`, base64url - a signed set of claims |
| **JWS / JWA** | JSON Web Signature / Algorithms - the standards behind JWT signing |
| **Claim** | a JWT payload field: `sub`, `iss`, `aud`, `exp`, `iat`, `nbf`, plus app claims (`role`) |
| **HS256** | symmetric JWT signing (one shared HMAC secret signs + verifies) |
| **RS256 / ES256** | asymmetric JWT signing - RSA / ECDSA; private key signs, public key verifies |
| **`alg:none`** | a JWT header claiming no signature - a bug if the server honours it |
| **RSA / ECDSA** | public-key algorithms (Week 5); RS256 = RSA+SHA256, ES256 = ECDSA P-256+SHA256 |
| **PEM** | the base64 `-----BEGIN...-----` text encoding for keys/certs |
| **base64url** | URL-safe base64 (`-_`, no padding) - an **encoding, not encryption** (anyone can decode it) |
| **CSR** (Certificate Signing Request) | a request to have a public key signed into a certificate (Week 5) |
| **HSM** (Hardware Security Module) | tamper-resistant hardware that stores keys and signs **without exposing them** |
| **TPM** (Trusted Platform Module) | an on-device secure chip; keys generated inside **never leave** |
| **Credential stuffing** | replaying username/password pairs leaked from *other* breaches |

# Reference

## 1. Setup (throwaway container)

```bash
bash start-lab.sh                 # disposable Ubuntu, grouped under 'cyber-forge'
bash /lab/setup.sh                # john, hashcat+pocl, argon2, mkpasswd, python3+pyjwt
cp -r /lab/demo ~/demo            # wordlist.txt + crack.py + forge_jwt.py + vuln_verify.py
```

## 2. Hash a password (same password, different schemes)

```bash
openssl passwd -1 -salt SALT8CHR pw          # $1$ md5crypt (legacy)
openssl passwd -6 -salt SALT8CHR pw          # $6$ sha512crypt
mkpasswd -m bcrypt -R 12 pw                   # $2b$12$ bcrypt
echo -n pw | argon2 saltsalt12 -id -t 3 -m 16 -p 1 -e   # argon2id
echo 'alice:pw' | chpasswd ; getent shadow alice | cut -d: -f2   # the real stored field
```

## 3. Crack hashes

```bash
# fast unsalted hash + JWT secret — portable, no GPU/OpenCL needed
printf '%s' pw | md5sum | awk '{print $1}' > md5.hash
python3 crack.py md5    "$(cat md5.hash)"  wordlist.txt         # raw MD5
python3 crack.py jwt    "$(cat token.jwt)" wordlist.txt        # HS256 JWT secret
python3 crack.py bcrypt "$(cut -d: -f2 bc.hash)" wordlist.txt  # bcrypt $2b$ (needs python3-bcrypt)
# salted sha512crypt with john ($6$ loads fine; this john build does NOT load bcrypt $2b$):
john --wordlist=wordlist.txt shadow6.hashes ; john --show shadow6.hashes
john --test=3 --format=bcrypt | grep c/s                        # benchmark a scheme's c/s
# real crackers at scale (need a working OpenCL/CUDA backend, e.g. a GPU host):
#   hashcat -m 0 md5.hash wordlist --force ; hashcat -m 16500 token.jwt wordlist --force
```

## 4. Build / forge / verify a JWT

```bash
python3 forge_jwt.py mint | tee token.jwt                       # HS256, weak secret "secret"
python3 -c "import jwt;print(jwt.decode(open('token.jwt').read().strip(),options={'verify_signature':False}))"  # read payload (no key)
python3 forge_jwt.py none "$(cat token.jwt)"                     # alg:none forgery
python3 forge_jwt.py keys                                        # rsa_priv.pem + rsa_pub.pem
python3 forge_jwt.py confuse                                     # RS256->HS256 confusion forgery
python3 vuln_verify.py "$TOKEN" [rsa_pub.pem]                    # naive-accepts vs hardened-rejects
```

## 5. Gotchas

| Symptom | Cause | Fix |
|---|---|---|
| `hashcat … error: unknown target CPU 'generic'` | container pocl/LLVM too old for your CPU (common on newer Ryzen) — breaks EVERY hashcat mode | use `crack.py` (pure Python) for raw-md5 + JWT; hashcat needs a working OpenCL backend (GPU host / newer pocl) |
| `john --format=raw-md5` -> "Unknown ciphertext format" | distro `john` is the classic build (crypt formats only) | john cracks `$1$/$6$`; use `crack.py md5` / `crack.py jwt` for raw-md5 and JWT secrets |
| `john` on a `$2b$` file: "No password hashes loaded" | this john build won't load bcrypt from a file | crack bcrypt with `crack.py bcrypt`; `john --test --format=bcrypt` still benchmarks |
| `chpasswd` -> "pam_chauthtok() failed" | minimal container without PAM | `usermod -p "$(openssl passwd -6 pw)" alice` writes the field directly |
| PyJWT refuses to sign HS256 with a PEM key | modern PyJWT blocks algorithm-confusion | that's the point — forge it by hand (`forge_jwt.py confuse`); pin `RS256` to defend |
| argon2 "salt too short" | salt < 8 bytes | use an 8+ char salt |
| `mkpasswd -m bcrypt -R 99` -> `crypt_gensalt: Invalid argument` | bcrypt cost range is **4-31** (very low values clamp up, e.g. `-R 1` -> `$2b$05$`) | pick cost 10-14; the lab uses 6 vs 12 to show the gap |
| `argon2 -salt X ...` -> "unknown argument" | argon2 takes the **salt as a positional arg**, not a flag | `echo -n pw | argon2 <salt,8+ chars> -id -t 3 -m 16 -p 1 -e` |
| no `vi`/`vim`/`nano`, and `/lab` is read-only | the base ubuntu:22.04 image ships no editor; the week folder is mounted read-only | copy files to `~/demo` to edit, or `apt install vim` inside the (disposable) box |

## 6. Tie-in + where this goes

- **NETCONF/NMS:** store device/service secrets slow+salted+peppered (argon2id); RESTCONF/API tokens = JWTs verified with pinned alg + `exp`/`aud`/`iss`; prefer RS256/ES256 so one compromised microservice can't mint admin tokens.
- **Next week (7):** OAuth2/OIDC flows, MFA (TOTP + WebAuthn/passkeys), and session security — the "what you have / delegated login" half of authentication.
- **Detection (Level 3):** failed-login bursts, impossible travel, token reuse from two IPs — Elastic rules on the same login/token telemetry.
