# Week 6 · Passwords, hashing and JWTs — Practice

> One sitting, ~40 min. A from-memory drill in your container, plus **one optional** guided room. Do the drill first; expand the model answers only after you've tried.

## Core drill — from memory, in the container (~30 min)

Spin up a fresh box (`bash start-lab.sh`, then `bash /lab/setup.sh`, then `cp -r /lab/demo ~/demo && mkdir -p ~/auth && cd ~/auth`) and do these **without looking at the lab file**:

1. **Store it.** Produce the **same password** as md5crypt, sha512crypt, bcrypt (cost 12), and argon2id. Say in one line which you'd ship and why.
2. **Crack a fast hash.** Make a raw unsalted MD5 of a wordlist password and crack it with `crack.py`. Note how fast it falls.
3. **Feel the salt.** Make two sha512crypt hashes of the **same** password with **different** salts; crack both with `john`; say why the attacker got no discount.
4. **Feel the work factor.** Make bcrypt cost 6 and cost 12 of a wordlist password; crack both with `crack.py bcrypt`; report the **crack-time** difference and what it means against rockyou.
5. **Forge a JWT three ways.** Mint an HS256 token, then (a) `alg:none` to `role:admin`, (b) crack the secret with `crack.py` and re-sign as admin, (c) show a verifier that **rejects** both.
6. **Write the one-paragraph finding** for an API that signs JWTs with a 6-character secret and never checks `aud`.

> **Done when:** you cracked a fast and a slow hash and can explain the cost gap, and you forged a JWT and named the one-line fix for each attack.

<details><summary>Show model answers</summary>

**1.**
```bash
openssl passwd -1 -salt AAAAAAAA hunter2            # md5crypt (legacy)
openssl passwd -6 -salt AAAAAAAA hunter2            # sha512crypt
mkpasswd -m bcrypt -R 12 hunter2                    # bcrypt cost 12
echo -n hunter2 | argon2 saltsalt12 -id -t 3 -m 16 -p 1 -e   # argon2id
```
Ship **argon2id** (memory-hard, tunable) — or bcrypt cost ≥ 12 / yescrypt if argon2 isn't available. Never md5crypt.

**2.**
```bash
printf '%s' hunter2 | md5sum | awk '{print $1}' > md5.hash
python3 ~/demo/crack.py md5 "$(cat md5.hash)" ~/demo/wordlist.txt
```
Instant — a fast unsalted hash offers no resistance once the password is in a wordlist.

**3.**
```bash
{ echo "amy:$(openssl passwd -6 -salt AMYSALT01 hunter2)";
  echo "ben:$(openssl passwd -6 -salt BENSALT99 hunter2)"; } > s.hashes
john --wordlist=~/demo/wordlist.txt s.hashes ; john --show s.hashes
```
Both crack to `hunter2`, but john tried the list **per salt** — identical passwords no longer share a hash, so there's no bulk shortcut and no rainbow table.

**4.**
```bash
echo "w:$(mkpasswd -m bcrypt -R 6  hunter2)"  > bc6.hash
echo "s:$(mkpasswd -m bcrypt -R 12 hunter2)" > bc12.hash
python3 ~/demo/crack.py bcrypt "$(cut -d: -f2 bc6.hash)"  ~/demo/wordlist.txt   # ~0.1 s
python3 ~/demo/crack.py bcrypt "$(cut -d: -f2 bc12.hash)" ~/demo/wordlist.txt   # ~7 s
```
Cost 12 runs ~**64×** slower per guess than cost 6 (6 doublings). Against rockyou (14M) that's minutes vs weeks.

**5.**
```bash
cd ~/demo
python3 forge_jwt.py mint | tee token.jwt
python3 forge_jwt.py none "$(cat token.jwt)" | tee none.jwt     # (a) alg:none -> admin
python3 vuln_verify.py "$(cat none.jwt)"                        #     naive accepts, hardened rejects
python3 crack.py jwt "$(cat token.jwt)" wordlist.txt           # (b) crack the secret "secret"
python3 -c "import jwt;print(jwt.encode({'sub':'alice','role':'admin'},'secret',algorithm='HS256'))"
```
(c) The hardened verifier in `vuln_verify.py` pins the algorithm and requires a real signature + `exp`, so it rejects both forgeries.

**6. Model finding:**

> **Forgeable API tokens (Severity: High).** The token service signs API JWTs with **HS256 using a 6-character secret** and does **not** verify `aud`. `crack.py` (or `hashcat -m 16500` on a GPU host) recovers the secret from a single captured token in seconds; the service also accepts tokens minted for other audiences. **Impact:** any party who observes one token can mint an `admin` token for the management API, and tokens leak across services. **Fix:** rotate to a ≥ 32-byte random secret (or RS256 with a pinned verifier), require `exp`/`aud`/`iss`. **Verify:** a dictionary run no longer recovers the secret within a large wordlist, and `alg:none` / cross-`aud` tokens are rejected.

</details>

## Optional guided room (later, not required)

Free, legal practice targets: **TryHackMe** has "John The Ripper: The Basics" and JWT rooms; **hashcat** ships example hashes (`hashcat --example-hashes`); **PentesterLab** and **portswigger Web Security Academy** have JWT labs. `jwt.io` decodes a token in the browser — only paste tokens **you** minted.

**Rules of engagement:** crack only hashes and tokens **you created or own**. Never run `john`/`hashcat` against a real login, a captured corporate hash, your employer's tokens, or anyone else's accounts — that's unauthorised access, not practice.
