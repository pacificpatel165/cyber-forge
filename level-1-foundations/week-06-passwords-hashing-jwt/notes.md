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

# Reference

## 1. Setup (throwaway container)

```bash
bash start-lab.sh                 # disposable Ubuntu, grouped under 'cyber-forge'
bash /lab/setup.sh                # john, hashcat+pocl, argon2, mkpasswd, python3+pyjwt
cp -r /lab/demo ~/demo            # wordlist.txt + forge_jwt.py + vuln_verify.py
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
# fast unsalted hash (hashcat, CPU via pocl needs --force)
printf '%s' pw | md5sum | awk '{print $1}' > md5.hash
hashcat -m 0     -a 0 md5.hash  wordlist.txt --force [--show]   # -m 0     raw MD5
hashcat -m 16500 -a 0 token.jwt wordlist.txt --force [--show]   # -m 16500 JWT (HS*)
# shadow crypt formats (john auto-detects $1$/$6$/$2b$)
john --wordlist=wordlist.txt shadow.hashes ; john --show shadow.hashes
john --test=3 --format=bcrypt | grep c/s                        # benchmark a scheme's c/s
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
| `hashcat` says "No devices found/left" | no GPU in the container | add `--force` (runs on CPU via pocl) |
| `john --format=raw-md5` -> "Unknown ciphertext format" | distro `john` is the classic build (no raw-md5/jwt) | use **hashcat** for raw-md5 (`-m 0`) and JWT (`-m 16500`); john for `$1$/$6$/$2b$` |
| `hashcat --show` prints nothing | you disabled the potfile on the cracking run | run without `--potfile-disable`, then `--show` reads `~/.hashcat/hashcat.potfile` |
| `chpasswd` -> "pam_chauthtok() failed" | minimal container without PAM | `usermod -p "$(openssl passwd -6 pw)" alice` writes the field directly |
| PyJWT refuses to sign HS256 with a PEM key | modern PyJWT blocks algorithm-confusion | that's the point — forge it by hand (`forge_jwt.py confuse`); pin `RS256` to defend |
| argon2 "salt too short" | salt < 8 bytes | use an 8+ char salt |

## 6. Tie-in + where this goes

- **NETCONF/NMS:** store device/service secrets slow+salted+peppered (argon2id); RESTCONF/API tokens = JWTs verified with pinned alg + `exp`/`aud`/`iss`; prefer RS256/ES256 so one compromised microservice can't mint admin tokens.
- **Next week (7):** OAuth2/OIDC flows, MFA (TOTP + WebAuthn/passkeys), and session security — the "what you have / delegated login" half of authentication.
- **Detection (Level 3):** failed-login bursts, impossible travel, token reuse from two IPs — Elastic rules on the same login/token telemetry.
