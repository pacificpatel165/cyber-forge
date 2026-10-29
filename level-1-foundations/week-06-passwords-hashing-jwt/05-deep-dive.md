# Week 6 · Passwords, hashing and JWTs — Deep dive

> One sitting, ~40 min. The mechanism under the lab — *why* slow hashes and signed tokens actually resist attackers — then the economics, the move to passkeys, and the AI/ML detection angle. Links are **optional**.

## A real login — where a bank password is hashed (and where it isn't)

Here is what actually happens when you type your password into a bank's login page. It clears up a misconception baked into the question most people ask: **your browser does *not* hash the password and send the hash.**

![Bank login: the password rides inside TLS, the server hashes it, the DB stores only a slow salted hash](img/bank-login-flow.svg)

**The sequence:**

0. **TLS first (Week 5).** Before you submit anything, your browser and the bank complete a TLS handshake, so an **encrypted tunnel** already exists between you and the server. Everything below rides inside it.
1. **You submit.** The browser sends `POST /login` with `{ username, password }`. The password is **plaintext inside the request body**, but the whole request is wrapped in TLS — so on the wire it is ciphertext, and a wiretap sees nothing usable.
2. **The server looks you up.** The app server queries the DB for your record.
3. **The DB returns your stored hash** — something like `$argon2id$v=19$m=65536,t=3,p=1$<salt>$<digest>`. The DB holds **no password and nothing reversible** — only the salt, the cost parameters, and the one-way digest.
4. **The server hashes what you typed.** Using the **salt and parameters from your stored record**, it computes `argon2id(salt, params, entered_password)`. It does not "decrypt" anything — hashing is one-way; it simply re-runs the same recipe on what you typed.
5. **Constant-time compare.** It compares the freshly computed digest to the stored one with a **constant-time** check, so response timing can't leak how many characters matched.
6. **Result.** Match → the server creates a **session** (the `Set-Cookie` / token from Week 7) and you're in. No match → `401`, and after a few tries, **rate-limiting / lockout** (plus MFA — Week 7).

**The two misconceptions this kills:**

- **"The password is hashed in the browser and the hash is sent."** No — and you wouldn't want it to be. If the hash were what travels *and* what the server checks, then **the hash *is* the password**: anyone who grabs it (on the wire, or from the DB) can replay it — classic **pass-the-hash**. So the browser sends the password (inside TLS) and the **server** does the hashing.
- **"Hashing is what protects the password on the network."** No. **TLS** protects it *in transit*; **the salted slow hash** protects it *at rest* in the database. Two different defences for two different places. The password is only ever in cleartext in **exactly two spots** — inside the TLS tunnel, and briefly in the server's RAM during step 4 — never on the wire in the clear, never on disk.

**Where it's going (so the server never even sees it):** advanced schemes — **PAKE** (Password-Authenticated Key Exchange), such as **SRP** or **OPAQUE** — do client-side crypto so the server can verify you **without ever receiving the password**, which defeats both phishing and server-side leaks. Mainstream banking still uses TLS + server-side **argon2id/bcrypt**, which — done right (slow, salted, peppered, rate-limited, paired with MFA) — is solid.

## The foundations, as one story — following a single password

> A short detour that ties this week's threads together. Follow **one password** from your keyboard to the database and back at the next login. Every hard question about hashing is a *station* on that trip — this is the whole journey, start to end.

### Station 1 — the wire: is TLS "foolproof"?

The password leaves your keyboard and crosses the network. TLS wraps it (Week 5) — but *foolproof* is the wrong word. TLS is **computationally** secure: safe only because the math is *currently* too hard, not impossible. And it guards exactly one thing — data **in transit** — reaching three surfaces unevenly:

![Is TLS foolproof — the wire, the endpoints, the trust model, and the quantum horizon](img/tls-three-surfaces.svg)

- **the wire** — protected (confidentiality, integrity, authentication);
- **the endpoints** — *not* protected: TLS ends at the server, so the plaintext still sits in your PC and briefly in server RAM, where malware reads it before or after encryption (the crypto was never broken — and it didn't matter);
- **the trust model** — the soft spot: TLS proves you reached the cert-holder for *that* domain, not the one you *meant*; a rogue or mis-issued cert, or a loaded corporate root, defeats it without breaking any crypto.

On the horizon: **quantum.** Shor's algorithm breaks the RSA/ECC key exchange, so adversaries **"harvest now, decrypt later"** — record today's TLS and crack it once a quantum machine exists (this even defeats forward secrecy). The fix is already shipping — **post-quantum hybrid key exchange** (ML-KEM / Kyber) — and for your **long-lived field devices** it's a live problem, not a future one. *Takeaway: TLS protects the journey, not the destination — the password still arrives as plaintext and has to be hashed at rest.*

### Station 2 — the one-way door: a public algorithm you still can't reverse

The password reaches the server and is **hashed** before storage. The surprise: the algorithm (SHA-256, bcrypt, argon2) is **completely public** — nothing to leak, nothing to reverse-engineer. Relying on a *secret* method is "security through obscurity," a known mistake; good crypto assumes the enemy has the blueprints (**Kerckhoffs's principle**).

![Many different inputs collapse onto one fixed-size hash — forward is easy, backward has no inverse](img/hash-oneway-collapse.svg)

So why can't you reverse it? Because a hash **destroys information**: an any-size input becomes a *fixed* 256-bit output, so infinitely many inputs collapse onto each hash. The original isn't hidden — it's **gone** (a public meat-grinder: you can buy the same model and still can't un-grind the burger). That's why cracking tools never *reverse* anything — they **guess forward**, hashing millions of candidates and comparing (exactly your Part B).

### Station 3 — "but it's deterministic, so isn't it reversible?"

A fair objection: comparison only works because the *same* password always yields the *same* hash — so the process is orderly and repeatable. But **deterministic ≠ reversible**. `15 mod 12 = 3` every single time (deterministic — which is what lets you compare), yet "3" never tells you the input was 15 (irreversible) — the same is true of multiply-by-zero, absolute value, and rounding. So a login **never compares plaintext to a hash**; it re-hashes what you typed and compares **hash-to-hash**, re-walking the one-way road to check you land on the same spot, never travelling back. (And **salt** is simply *part of the input* — same salt + same password → same hash — which is exactly why the salt is stored in the open, right beside the digest.)

### Station 4 — then do two inputs ever collide?

Yes — pigeonhole *guarantees* collisions exist; the only real question is **finding** one.

![Collisions are guaranteed but unfindable — the birthday bound, and why passwords care about preimage not collisions](img/collision-birthday.svg)

Two *specific* inputs colliding is `1/2^256` (pick the same atom in the universe twice). But *any* collision in a big pile follows the **birthday paradox** — reachable at only `2^(n/2)`, the square root of the space. That's why **MD5 (128-bit → 2^64)** and **SHA-1 (160-bit → 2^80)** fell while **SHA-256 (2^128)** stands. The twist for *passwords*: collisions barely matter — the attacker has *your* hash and needs a **preimage** (the full `2^256`, not halved), found only by guessing forward. **MD5 is unsafe for passwords because it's fast, not because it's collision-broken** — which is why the fix is salt + a slow KDF, not a bigger hash.

### Station 5 — operating it over years: the algorithm ages, or the DB leaks

Because hashes are one-way, you can **never convert** old hashes to a new algorithm — there's no plaintext to re-feed. Two triggers, two playbooks:

![Two migration paths: invisible upgrade for a weak algorithm vs forced resets for a real breach, with the password onion in the middle](img/hash-migration-paths.svg)

- **Weak algorithm, no breach (yet)** → migrate **invisibly**: **rehash-on-login** upgrades active users silently (the server holds the plaintext for an instant at login); the **password onion** — `argon2id(old_hash)` — upgrades the dormant millions as a background batch, no plaintext, no downtime.
- **DB actually breached** → re-hashing can't un-steal the dumped copy; the only real fix is **invalidating** passwords: forced resets (staggered, risk-based) + session kill + MFA + notification.

The **readiness** instinct is right, but timing is everything: don't keep a strong DB "on a shelf" to swap in *after* a breach — the attacker steals whatever is **live**. Make the live copy strong **now** (the onion), then unwrap to clean single-layer hashes on login over time. Real precedents: **Dropbox** had onion-wrapped *before* its 2012 dump surfaced in 2016 (those accounts held); **LinkedIn** stored unsalted SHA-1 and was mass-cracked (the cautionary opposite).

### How the story ends — the one idea underneath all of it

A password is never *un-done* — only **re-walked**. Every property falls out of that single fact: public yet safe (Kerckhoffs), deterministic yet irreversible (information destroyed), collision-guaranteed yet collision-proof in practice (`2^(n/2)`), and upgradeable without ever recovering a plaintext (the onion). **TLS guards the journey; hashing guards the destination; and because the math *ages*, the job is never finished** — which is why an architect thinks in *migration paths and quantum horizons*, not just "which algorithm today."

## Why "slow and memory-hard" actually works — the attacker economics

A password hash isn't fighting mathematics; it's fighting **budget**. The defender runs the hash **once per login**; the attacker runs it **once per guess**, across billions of guesses, on the cheapest hardware they can rent.

- **bcrypt** forces `2^cost` iterations of a Blowfish-based key schedule. Each `+1` to the cost **doubles** the attacker's bill. It's CPU-bound and deliberately unfriendly to the simple parallelism GPUs are good at.
- **scrypt / argon2** add **memory hardness**: the hash must fill (and keep touching) a large block of RAM. GPUs and ASICs win by packing thousands of tiny compute cores — but those cores **starve for memory bandwidth**, so a memory-hard hash erases most of the attacker's hardware advantage. argon2id lets you set **memory (`m`), time (`t`), parallelism (`p`)** independently, so you can target, say, 64 MiB and ~0.3 s per hash — trivial for one login, ruinous at scale.

The whole design goal: make the **marginal cost of a guess** high enough that an offline wordlist run stops being economical, while a single legitimate login stays imperceptible.

## HMAC vs asymmetric JWT signing — and why it matters at scale

- **HS256 (HMAC-SHA256):** one **shared secret** signs *and* verifies. Simple and fast, but **every service that verifies must hold the signing secret** — so any one compromised service can **mint** tokens, and the secret must be long and random (the Part C crack is what happens when it isn't).
- **RS256 / ES256 (asymmetric):** the issuer signs with a **private** key; everyone else verifies with the **public** key. Verifiers can't forge, the signing key lives in one place (ideally an HSM), and you can rotate via a published key set (JWKS). This is the Week-5 PKI idea again: distribute trust via public keys, keep the private key home.

For a single app, HS256 with a strong secret is fine. For **many services verifying one issuer's tokens** (an NMS platform with microservices), **asymmetric is the safer default** — it removes the "every verifier can also forge" problem. And whichever you pick, **pin it**: the algorithm-confusion attack (C3) exists precisely because some verifiers let the *token* choose.

## The real-world threat isn't cracking — it's reuse

Most account takeover today isn't someone cracking *your* hash; it's **credential stuffing**: attackers replay username/password pairs from *other* sites' breaches, because people reuse passwords. Defences layer up:

- **Slow, salted hashing** (this week) limits damage *if your* DB leaks.
- **Breach-corpus checks**: reject passwords known to be breached. **Have I Been Pwned** exposes this via **k-anonymity** — the client sends only the first 5 hex of the SHA-1 of the password and gets back the matching suffixes, so the full password never leaves.
- **Rate limiting, lockout, and MFA** (Week 7) stop online guessing and make a stolen password insufficient on its own.

## Where this is going — passkeys

Passwords are a shared secret, and shared secrets get phished, reused, and breached. **Passkeys (WebAuthn/FIDO2)** replace them with an **asymmetric keypair per site**: the private key stays in the device's secure element, the site stores only the **public key**, login is a signed challenge, and the browser binds the signature to the site's **origin** — so a phishing lookalike gets a signature that won't verify for the real domain. No shared secret, nothing to crack in a dump, nothing to phish. It's the same public-key trust you built in Week 5, turned into a login. (Hands-on in Week 7.)

## The AI/ML angle — detecting the attack you can't prevent

You can't stop someone trying a stolen password, but the **attempts are a signal stream** — exactly your telemetry/Elastic background:

- **Credential stuffing / brute force:** failed-login bursts, one IP against many accounts (spray) or many IPs against one account, sudden spikes from a new ASN or datacenter range, and the classic **impossible travel** (logins from two far-apart geos inside minutes). These are cheap, high-signal features for an anomaly model or Elastic detection rule.
- **Anomalous token use:** the same `jti` presented from two IPs at once, tokens used long after issue, a sudden shift in the `role`/scope mix a client requests, or tokens with `alg`/claim shapes your issuer never mints (a forgery tell).
- **Offline-cracking aftermath:** a wave of *successful* logins to dormant accounts right after a breach disclosure.

**Honest caveat:** these are **triage signals, not verdicts** — VPNs and shared NATs create false "impossible travel," and legitimate automation looks bursty. Same discipline as the earlier weeks: the model ranks, a human (or your Level-3 pipeline) decides.

## Your NETCONF / NMS tie-in

The management plane is a credential store **and** a token issuer. Device/service secrets must be stored **slow + salted + peppered**; the RESTCONF/NMS API must **verify every token's signature and claims** and prefer **asymmetric** signing so a single compromised microservice can't mint admin tokens. The detection features above become NMS security-monitoring rules in Level 3.

## Optional links (follow on a revisit)
- OWASP **Password Storage** and **JSON Web Token** cheat sheets — the canonical "do this, not that."
- `hashcat --help` (hash modes) and `john --list=formats` — the real tool surface.
- **Have I Been Pwned** API (k-anonymity range model) — breach-corpus checks done privately.
- RFC 7519 (JWT), RFC 7518 (JWA — the algorithms), RFC 8725 (**JWT Best Current Practices** — read this one).
