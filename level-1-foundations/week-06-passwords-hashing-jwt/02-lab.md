# Week 6 · Passwords, hashing and JWTs — Lab

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> [!IMPORTANT]
> **Start clean, even if you jumped straight to this week.**
> **You need:** Docker. A fresh container is created below.
> From the repo folder, list leftovers from any week, then remove them:
> ```bash
> bash tools/lab-reset.sh          # lists only
> bash tools/lab-reset.sh --yes    # removes what was listed
> ```

> Everything runs in a throwaway Ubuntu container you own — no external targets, no real accounts. You'll store a password the way a system does, **crack weak hashes** with `john` and `hashcat`, then **forge JSON Web Tokens four ways** and read exactly what makes each one succeed or get rejected. "Break it, read the result," like Weeks 4–5.

![How a password goes from plaintext to a slow, salted hash — and why each step exists](img/password-storage.svg)

---

## Contents

- [How to read this lab](#how-to-read-this-lab)
- [Set up the throwaway box (one time)](#set-up-the-throwaway-box-one-time)
- [Part A — Basic (Tue): how a password is stored (~15 min)](#part-a--basic-tue-how-a-password-is-stored-15-min)
- [Part B — Intermediate (Wed): crack weak hashes (~35 min)](#part-b--intermediate-wed-crack-weak-hashes-35-min)
  - [B1. A fast unsalted hash falls in seconds (hashcat)](#b1-a-fast-unsalted-hash-falls-in-seconds-hashcat)
  - [B2. Salt forces per-user work (john)](#b2-salt-forces-per-user-work-john)
  - [B3. The work factor is the real defence](#b3-the-work-factor-is-the-real-defence)
- [Part C — Advanced (Thu): forge a JWT four ways (~35 min)](#part-c--advanced-thu-forge-a-jwt-four-ways-35-min)
  - [C0. Build, read, and verify a token](#c0-build-read-and-verify-a-token)
  - [C1. alg:none — strip the signature](#c1-algnone--strip-the-signature)
  - [C2. Weak HMAC secret — crack it, mint anything](#c2-weak-hmac-secret--crack-it-mint-anything)
  - [C3. Algorithm confusion — RS256 verified as HS256](#c3-algorithm-confusion--rs256-verified-as-hs256)
  - [C4. Missing exp / aud — replay and wrong-audience](#c4-missing-exp--aud--replay-and-wrong-audience)
- [Part D — Detect & fix, like a defender (Fri) (~20 min)](#part-d--detect--fix-like-a-defender-fri-20-min)
- [What "good" looks like this week](#what-good-looks-like-this-week)

---

## How to read this lab

Each command block is followed by a **Command · What it does · Reads → Writes** table, and the gnarly tools get a **Flags decoded** table. Follow the *Reads → Writes* column to see how one step feeds the next. Every Part works in its own folder (`~/auth/A`, `~/auth/B`, `~/auth/C`) so nothing collides.

**Legal line:** everything here is your own container and tokens you minted. Never crack hashes or tokens you don't own, and never point these tools at a real login, your employer's systems, or anyone else's accounts.

---

## Set up the throwaway box (one time)

> **Fastest path** — from your WSL repo:
>
> ```bash
> cd ~/MyWorkSpace/AI_Projects/Cyber-Forge/level-1-foundations/week-06-passwords-hashing-jwt
> bash start-lab.sh
> ```
>
> Then inside the container:
>
> ```bash
> bash /lab/setup.sh            # john, hashcat+pocl, argon2, mkpasswd, python3+pyjwt
> cp -r /lab/demo ~/demo        # the wordlist + JWT helper scripts, in a writable dir
> ```

> **Note on hashcat in a container:** with no GPU it runs on the CPU via **pocl**, so every `hashcat` command here uses `--force` (bypasses the "no GPU" warning). On your real machine with a GPU, `--force` is harmless. The wordlist `/lab/demo/wordlist.txt` is tiny on purpose, so every crack finishes in seconds.

---

## Part A — Basic (Tue): how a password is stored (~15 min)

```bash
mkdir -p ~/auth/A && cd ~/auth/A
```

![The fields inside a stored hash — scheme, cost, salt, digest](img/hash-anatomy.svg)

Make the **same password** under several schemes and watch what changes.

```bash
openssl passwd -1 -salt AAAAAAAA hunter2        # $1$  md5crypt  (legacy, fast)
openssl passwd -6 -salt AAAAAAAA hunter2        # $6$  sha512crypt
openssl passwd -6 -salt BBBBBBBB hunter2        # same password, DIFFERENT salt -> different hash
mkpasswd -m bcrypt -R 12 hunter2                # $2b$12$  bcrypt, work factor 12
echo -n hunter2 | argon2 saltsalt12 -id -t 3 -m 16 -p 1 -e   # $argon2id$  (t=3, m=2^16 KiB=64MiB)
```

| Command | What it does | Reads → Writes |
|---|---|---|
| `openssl passwd -6 -salt S pw` | print a `$6$` sha512crypt hash with salt `S` | → prints hash |
| two `-6` with different salts | same password → **two different hashes** (salt in the `$…$` field) | → prints |
| `mkpasswd -m bcrypt -R 12 pw` | bcrypt hash at **cost 12** (the `$2b$12$`) | → prints |
| `argon2 SALT -id -t 3 -m 16 -p 1 -e` | argon2id with time=3, memory=2^16 KiB, parallelism=1 | reads stdin → prints |

Now see the **real** store. Set a password on `alice` and read the shadow field:

```bash
echo 'alice:hunter2' | chpasswd          # set via the OS (Ubuntu default scheme: yescrypt)
# minimal containers without PAM can instead write a hash straight into the field:
#   usermod -p "$(openssl passwd -6 hunter2)" alice
getent shadow alice | cut -d: -f2                    # the stored hash field
getent shadow alice | cut -d: -f2 | cut -d'$' -f2    # the scheme id (y = yescrypt, 6 = sha512crypt)
```

**Flags decoded — the hashing tools:**

| Flag | What it does |
|---|---|
| `openssl passwd -1 / -5 / -6` | md5crypt / sha256crypt / sha512crypt |
| `-salt S` | use salt `S` (omit it and openssl picks a random one — try it) |
| `mkpasswd -m <method>` | pick the scheme (`bcrypt`, `sha512crypt`, `yescrypt`, …); `-R N` sets the rounds/cost |
| `argon2 SALT -id` | argon2id variant; `-t` time, `-m` log2(KiB) memory, `-p` parallelism, `-e` encoded output |

> **You should see:** every scheme prints a self-describing string: `$id$[params]$salt$digest`. The **salt is right there in the open** — it isn't a secret, it just has to be unique per user (that's why the two `$6$` hashes of the same password differ). Ubuntu stores `alice` as **`$y$` (yescrypt)** by default (used the `usermod -p` fallback instead? then you will see `$6$` — the scheme you wrote).

---

## Part B — Intermediate (Wed): crack weak hashes (~35 min)

```bash
mkdir -p ~/auth/B && cd ~/auth/B
```

![Wordlist → hash → compare; how salt and work factor change the attacker's cost](img/cracking-flow.svg)

### B1. A fast unsalted hash falls instantly

A naive app stores a raw, unsalted MD5 of the password — the worst case. The standard cracking tool is **hashcat** (`-m 0` = raw MD5):

```bash
printf '%s' hunter2 | md5sum | awk '{print $1}' > md5.hash
cat md5.hash
hashcat -m 0 -a 0 md5.hash /lab/demo/wordlist.txt --force          # -m 0 = raw MD5
hashcat -m 0 -a 0 md5.hash /lab/demo/wordlist.txt --force --show   # show what cracked
```

> **Heads-up — hashcat may not run in this container.** hashcat needs a working OpenCL backend; with no GPU it falls back to **pocl**, and on newer CPUs the Ubuntu 22.04 pocl/LLVM is too old — the kernel build fails with `error: unknown target CPU 'generic'`, which kills **every** hashcat mode (including the JWT crack in C2). If you hit that, use the portable `crack.py` below — it's the same hash-and-compare loop in Python, so it always runs. (On a GPU host the hashcat commands above work and do billions/sec.)

```bash
python3 /lab/demo/crack.py md5 "$(cat md5.hash)" /lab/demo/wordlist.txt
```

| Command | What it does | Reads → Writes |
|---|---|---|
| `printf … \| md5sum` | make a raw unsalted MD5 (what a bad app stores) | → `md5.hash` |
| `hashcat -m 0 -a 0 HASH WORDLIST --force` | dictionary attack, raw-MD5 mode — the real tool, **if** OpenCL builds | `md5.hash`,`wordlist.txt` → potfile |
| `crack.py md5 HASH WORDLIST` | the same hash-and-compare loop in pure Python — **always works** | `md5.hash`,`wordlist.txt` → prints |

> **You should see:** `CRACKED: 'hunter2'` — found before you can blink. On a real GPU hashcat does **billions/sec**, so any password in a wordlist is gone instantly. This is why **raw MD5/SHA for passwords is indefensible**.

### B2. Salt forces per-user work (john)

Two users pick the **same** password, stored salted (sha512crypt). The salts differ, so the hashes differ — and each must be cracked **separately**:

```bash
{
  echo "amy:$(openssl passwd -6 -salt AMYSALT01 hunter2)"
  echo "ben:$(openssl passwd -6 -salt BENSALT99 hunter2)"
} > shadow.hashes
cat shadow.hashes                      # note: identical password, DIFFERENT hash
john --wordlist=/lab/demo/wordlist.txt shadow.hashes
john --show shadow.hashes
```

| Command | What it does | Reads → Writes |
|---|---|---|
| `openssl passwd -6 -salt …` | two salted sha512crypt hashes of the same password | → `shadow.hashes` |
| `john --wordlist=W FILE` | dictionary attack; john auto-detects the `$6$` format | `shadow.hashes` → `~/.john/john.pot` |
| `john --show FILE` | print cracked users | → prints |

> **You should see:** both `amy` and `ben` crack to `hunter2`, but john had to try the wordlist **against each salt independently** — no shared shortcut. With an *unsalted* hash those two would have been the **same** string and cracked **once**. That is the entire point of salt: it removes the attacker's bulk discount (and kills rainbow tables).

### B3. The work factor is the real defence

Salt stops precomputation; a **slow** hash stops bulk guessing. Compare bcrypt at two costs. First, feel the cost directly — the time to compute **one** hash is the defender's cost per login, and the inverse of the attacker's guess rate:

```bash
echo "weak:$(mkpasswd -m bcrypt -R 6  hunter2)"  > bc6.hash
echo "strong:$(mkpasswd -m bcrypt -R 12 hunter2)" > bc12.hash
cat bc6.hash bc12.hash                             # note $2b$06$ vs $2b$12$
time mkpasswd -m bcrypt -R 6  hunter2 >/dev/null   # ~0.01 s
time mkpasswd -m bcrypt -R 12 hunter2 >/dev/null   # ~0.25 s  (each +1 to the cost DOUBLES it)
```

Now crack both and watch the **crack time** climb with the cost:

```bash
python3 /lab/demo/crack.py bcrypt "$(cut -d: -f2 bc6.hash)"  /lab/demo/wordlist.txt
python3 /lab/demo/crack.py bcrypt "$(cut -d: -f2 bc12.hash)" /lab/demo/wordlist.txt
```

| Command | What it does | Reads → Writes |
|---|---|---|
| `time mkpasswd -m bcrypt -R N` | compute one bcrypt hash at cost N — the defender's cost per login | → prints time |
| `cut -d: -f2 bcN.hash` | strip the `label:` prefix, leaving just the `$2b$…` hash | → the hash |
| `crack.py bcrypt HASH WORDLIST` | try each wordlist entry with the real `bcrypt.checkpw` | prints secret + time |

> **You should see:** cost 12 takes roughly **50–64× longer** than cost 6 — both to *hash* (the `time` lines) and to *crack* (over this wordlist, ~0.1 s vs ~7 s). Each `+1` of cost **doubles** the work. Both still crack because the password is in the list, but the per-guess cost is the whole game: against rockyou (14M entries) cost 12 is the difference between **minutes and weeks**. Tune production cost so one login takes ~0.25–0.5 s.

> **Why `crack.py` and not `john` here?** the distro `john` loaded the salted `$6$` hashes in B2, but this build **can't load bcrypt `$2b$` from a file** — it reports `No password hashes loaded (see FAQ)`. `crack.py bcrypt` calls the real `bcrypt.checkpw`, so it always works. (`john --test --format=bcrypt` still *benchmarks* the scheme; it just can't crack a `$2b$` file here. At scale the GPU tool is `hashcat -m 3200`.)

---

## Part C — Advanced (Thu): forge a JWT four ways (~35 min)

```bash
mkdir -p ~/auth/C && cd ~/auth/C && cp /lab/demo/*.py .
```

![A JWT is header.payload.signature — base64url, not encryption](img/jwt-anatomy.svg)

### C0. Build, read, and verify a token

```bash
python3 forge_jwt.py mint | tee token.jwt            # HS256, signed with the weak secret "secret"
# the payload is base64url — ANYONE can read it (this is not encryption):
python3 -c "import jwt;print(jwt.decode(open('token.jwt').read().strip(), options={'verify_signature':False}))"
# verifying needs the secret:
python3 -c "import jwt;print('verified:', jwt.decode(open('token.jwt').read().strip(), 'secret', algorithms=['HS256']))"
```

> **You should see:** the claims print **without any key** (base64url is reversible) — so a JWT hides nothing; its only protection is the signature. The verify step only succeeds because we supplied the secret.

### C1. alg:none — strip the signature

The oldest JWT bug: a server that doesn't **pin** the algorithm will honour a header that says `"alg":"none"` and skip signature checking.

```bash
python3 forge_jwt.py none "$(cat token.jwt)" | tee none.jwt   # role bumped to admin, empty signature
python3 vuln_verify.py "$(cat none.jwt)"                      # naive verifier vs hardened verifier
```

> **You should see:** `VULNERABLE verifier accepts: True` (it trusted `alg:none`) but `HARDENED verifier rejects: …` (it pinned `RS256`/`HS256` and required a real signature). **Fix:** never let the token choose the algorithm — the server hard-codes it.

### C2. Weak HMAC secret — crack it, mint anything

If HS256 is signed with a guessable secret, the attacker (holding only the token) brute-forces it offline, then signs **any** token. The standard tool is **hashcat** (`-m 16500` = JWT):

```bash
hashcat -m 16500 -a 0 token.jwt /lab/demo/wordlist.txt --force          # -m 16500 = JWT (HS*)
hashcat -m 16500 -a 0 token.jwt /lab/demo/wordlist.txt --force --show
```

> **Heads-up:** same as B1 — if hashcat dies with `error: unknown target CPU 'generic'`, use the portable cracker instead (it recomputes the HS256 signature for each candidate):

```bash
python3 /lab/demo/crack.py jwt "$(cat token.jwt)" /lab/demo/wordlist.txt
# with the secret, forge an admin token that verifies cleanly:
python3 -c "import jwt;t=jwt.encode({'sub':'alice','role':'admin'},'secret',algorithm='HS256');print('forged:',t);print('verifies:',jwt.decode(t,'secret',algorithms=['HS256']))"
```

| Command | What it does | Reads → Writes |
|---|---|---|
| `hashcat -m 16500 -a 0 token.jwt W --force` | crack the HS256 **secret** from the token — the real tool, **if** OpenCL builds | `token.jwt`,`wordlist.txt` → potfile |
| `crack.py jwt token.jwt W` | recompute the signature per wordlist entry until it matches — **always works** | `token.jwt`,`wordlist.txt` → prints |
| re-sign with the found secret | mint a `role:admin` token the server will accept | → prints |

> **You should see:** `CRACKED: 'secret'`, then a freshly forged admin token that **verifies**. **Fix:** HMAC secrets must be long and random (≥ 32 random bytes), never a dictionary word.

### C3. Algorithm confusion — RS256 verified as HS256

The server **issues** RS256 tokens and verifies them with its **public** key. The attacker has that public key (it's public) and signs an **HS256** token using the public-key bytes **as the HMAC secret**. A verifier that accepts both algorithms with the same key is fooled.

```bash
python3 forge_jwt.py keys                               # rsa_priv.pem (server) + rsa_pub.pem (public)
python3 forge_jwt.py confuse | tee confused.jwt         # HS256 signed with the PUBLIC key bytes
python3 vuln_verify.py "$(cat confused.jwt)" rsa_pub.pem
```

> **You should see:** the naive verifier **accepts** the forged admin token (it recomputed HMAC with the public key), while the hardened verifier (`algorithms=["RS256"]` only) **rejects** it. Note: **modern PyJWT also refuses** to use a public key as an HMAC secret — library hardening is why `forge_jwt.py` builds this token by hand. **Fix:** pin exactly one algorithm family and key type.

### C4. Missing exp / aud — replay and wrong-audience

A signature-valid token can still be abused if the server skips the **claims**:

```bash
python3 - <<'EOF'
import jwt
t = jwt.encode({"sub":"alice","role":"user","aud":"billing-api"}, "secret", algorithm="HS256")  # no exp!
# lax verifier for the DEVICE api ignores aud -> accepts a token minted for BILLING:
print("lax   :", jwt.decode(t, "secret", algorithms=["HS256"], options={"verify_aud": False}))
# strict verifier requires ITS OWN audience -> rejects:
try:
    jwt.decode(t, "secret", algorithms=["HS256"], audience="device-api")
except Exception as e:
    print("strict:", type(e).__name__, "- token was for billing-api, not device-api")
EOF
```

> **You should see:** the lax decode succeeds (cross-service token reuse); the strict decode raises `InvalidAudienceError`. And with **no `exp`**, that token is valid **forever** — a stolen one replays indefinitely. **Fix:** always set and check `exp`, and verify `aud` and `iss` against *this* service.

**The four forge-tests at a glance:**

| # | Attack | Why it works | Fix |
|---|---|---|---|
| C1 | `alg:none` | server trusts the header's algorithm | pin the algorithm server-side |
| C2 | weak HMAC secret | secret is a dictionary word | ≥ 32 random bytes, never a word |
| C3 | RS256→HS256 confusion | verifier accepts HS256 with the RSA public key | pin one alg + key type |
| C4 | missing `exp` / `aud` | claims never checked | require and verify `exp`, `aud`, `iss` |

---

## Part D — Detect & fix, like a defender (Fri) (~20 min)

A defender audits two things: **how passwords are stored**, and **how tokens are verified** — exactly what you'd check on an NMS credential store and its RESTCONF/API layer.

```bash
# 1) what scheme does the password store use? want $y$/$6$/$2b$/$argon2id$ — never $1$ or plaintext
echo 'alice:hunter2' | chpasswd
getent shadow alice | cut -d: -f2 | cut -d'$' -f2        # 'y' = yescrypt (good)

# 2) how fast could an attacker try your scheme? (lower c/s = better)
john --test=3 --format=md5crypt 2>&1 | grep c/s | tail -1    # fast, weak   -> high c/s
john --test=3 --format=bcrypt   2>&1 | grep c/s | tail -1    # slow, strong -> low  c/s

# 3) does your JWT verifier pin the algorithm and check claims?
#    the vulnerable vs hardened contrast from Part C IS the audit — re-run it on a sample token:
python3 vuln_verify.py "$(cat ~/auth/C/none.jwt)"
```

| Check | Good | Bad |
|---|---|---|
| shadow scheme (`$…$`) | `$y$`, `$6$`, `$2b$`, `$argon2id$` | `$1$`, or a plaintext/raw-hex field |
| cracker speed on the scheme | low c/s (bcrypt/argon2id) | high c/s (md5crypt, raw MD5) |
| JWT verify | pins one `alg`, requires `exp`+`aud`+`iss` | `alg:none` accepted, or no claim checks |

> **Write the finding** (reuse the shape): *where* → *what* (with the command that shows it) → *so what* → *fix + verify*. Example: "The NMS token service signs API JWTs with HS256 using a 6-character secret (`hashcat -m 16500` recovers it from one captured token in seconds). Impact: an attacker who sees any token can mint an `admin` token for the management API. Fix: rotate to a ≥32-byte random secret (or RS256 with a pinned verifier) and require `exp`/`aud`; verify by confirming `hashcat -m 16500` no longer recovers the secret within a large wordlist and that `alg:none`/cross-aud tokens are rejected."

**Clean up:** `exit` destroys the container (users, hashes, tokens — all gone).

---

## What "good" looks like this week

You can store a password the way a real system does and explain **why** each layer (hash → salt → slow KDF) exists; you can **crack** a fast or weak hash and show how salt and work factor change the attacker's cost; and you can **forge a JWT four ways** and state the one-line fix for each. That's the credential literacy a security architect uses every time someone says "just put it behind a login."
