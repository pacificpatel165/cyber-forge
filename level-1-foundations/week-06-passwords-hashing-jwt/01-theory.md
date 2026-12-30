# Week 6 · Passwords, hashing and JWTs — Theory

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> 45 minutes, Monday. Weeks 4–5 were about keys and the trust around them. This week is **"what you know and what you carry"**: how a system stores a password *without knowing it*, how attackers get it back, and how a signed token (JWT) proves who you are to an API — plus every way that token gets forged. It all maps to your NMS/RESTCONF world, where services authenticate with bearer tokens and device credentials sit in a store.

---

## Contents

- [Authentication in one picture](#authentication-in-one-picture)
- [Why you never store a password](#why-you-never-store-a-password)
- [Fast hashes are the wrong tool](#fast-hashes-are-the-wrong-tool)
- [Salt — the per-user random](#salt--the-per-user-random)
- [Slow by design — password hashing functions (KDFs)](#slow-by-design--password-hashing-functions-kdfs)
- [How Linux stores it — /etc/shadow](#how-linux-stores-it--etcshadow)
- [Tokens — proving identity without a password each time](#tokens--proving-identity-without-a-password-each-time)
- [The JWT](#the-jwt)
- [Where it all goes wrong (preview of the lab)](#where-it-all-goes-wrong-preview-of-the-lab)
- [Your NETCONF / NMS tie-in](#your-netconf--nms-tie-in)
- [What's current vs broken (2026)](#whats-current-vs-broken-2026)
- [The through-line](#the-through-line)

---

## Authentication in one picture

Three **factors**: something you **know** (password, PIN), something you **have** (a phone, a hardware key, a token), something you **are** (fingerprint, face). This week is **"know"** (passwords) plus a bearer credential you **"have"** (a JWT). Combining factors (**MFA**) and delegated login (**OAuth2 / OIDC**) are Week 7.

## Why you never store a password

If the database stores the plaintext, one breach leaks **every** password — and because people reuse passwords, it leaks their other accounts too. So you store a **one-way function** of the password: `hash(password)`. On login the server hashes the input and compares; it never needs the plaintext back. That is necessary but **not sufficient** — a plain hash has three fatal weaknesses the rest of this page fixes.

## Fast hashes are the wrong tool

MD5 and the SHA family are designed to be **fast** — perfect for file integrity, catastrophic for passwords. A modern GPU computes **billions of SHA-256 per second**, so a short password falls in minutes to hours. Worse:

- **Identical passwords → identical hashes**, so cracking one reveals everyone who shares it.
- **Precomputation:** an attacker builds a table of `hash → password` once (a **rainbow table**) and then inverts common hashes **instantly**.

The hash isn't broken mathematically — it's just *too fast and too deterministic* for secrets humans pick.

## Salt — the per-user random

A **salt** is a random value generated per user, stored next to the hash, and mixed in: `hash(salt + password)`. Now:

- Identical passwords produce **different** hashes (the salt differs), so one crack no longer reveals the rest.
- **Rainbow tables are useless** — an attacker would have to rebuild the whole table *for every salt*.

A salt is **not secret** — it only has to be **unique per user**. (A **pepper** is different: a single *secret* value kept **out** of the database — in an HSM or env var — so that a database-only breach can't crack even weak passwords without also stealing the pepper.)

## Slow by design — password hashing functions (KDFs)

Salt kills precomputation but not raw speed. The real fix is a hash that is **deliberately slow and tunable**:

- **bcrypt** — a **work factor** (`cost`): each step costs 2^cost iterations; cost 12 ≈ ~0.25 s per hash. (Caps the input at 72 bytes.)
- **scrypt** — **memory-hard**: needs a lot of RAM, which blunts the GPU/ASIC advantage.
- **argon2id** — the current winner (Password Hashing Competition, 2015): tunable **time**, **memory**, and **parallelism**, memory-hard, and the `id` variant resists both side-channel and GPU attacks. **Use this for new systems.**

The knob is the whole point: set the cost so **one** login takes ~0.25–0.5 s on your server — trivial for a single sign-in, ruinous for an attacker trying billions.

## How Linux stores it — /etc/shadow

A shadow line is `user:$id$params$salt$hash:...`. The `$id$` prefix names the scheme:

| Prefix | Scheme | Verdict |
|---|---|---|
| `$1$` | md5crypt | legacy, weak |
| `$5$` | sha256crypt | ok, fast-ish |
| `$6$` | sha512crypt | ok, common default |
| `$2b$` | bcrypt | good (cost in the field) |
| `$y$` | yescrypt | good — **Ubuntu's current default** |
| `$argon2id$` | argon2id | best |

The **salt and cost parameters live right in the field**, so the verifier can reproduce the hash. You'll read and crack several of these in the lab.

## Tokens — proving identity without a password each time

After you log in, the server hands you a credential to present on each later request. Two models:

- **Session (stateful):** a random session ID in a cookie; the server keeps the session server-side. Easy to **revoke instantly**, but needs server storage and lookups.
- **Token (stateless):** a **self-contained, signed** token the server can verify *without* a database lookup. The **JWT** is the standard here, and the one every API uses.

## The JWT

A JWT is three **base64url** parts joined by dots: `header.payload.signature`.

- **header** — `{"alg":"HS256","typ":"JWT"}` (which algorithm signed it).
- **payload (claims)** — standard: `sub` (subject), `iss` (issuer), `aud` (audience), `exp` (expiry), `iat`, `nbf`; plus app claims like `role`.
- **signature** — over `header.payload`, using either a **shared secret** (HS256 = HMAC) or a **private key** (RS256 / ES256 = asymmetric, verified with the public key).

**Base64url is not encryption** — anyone can read the payload (`echo <payload> | base64 -d`). The *only* thing protecting a JWT is the **signature** and the server **actually checking it** (plus checking `exp` / `aud` / `iss`). Every JWT attack is a failure of exactly that.

## Where it all goes wrong (preview of the lab)

- The server **doesn't verify** the signature, or accepts **`alg:none`** (a token with no signature).
- The **HMAC secret is weak** → crack it offline, then mint any token you like.
- **Algorithm confusion:** the server verifies an attacker's **HS256** token using its **RSA public key** (which is public) as the HMAC secret → forgery.
- **No `exp` / `aud` check** → replay an old token, or reuse a token meant for another service.

You'll do all four in Part C and read exactly what makes each succeed or fail.

## Your NETCONF / NMS tie-in

RESTCONF and NMS REST APIs authenticate with **bearer tokens**, very often JWTs. Service accounts (NMS ↔ a microservice) use **machine tokens**. Device credentials and shared secrets live in a **credential store**. If that store keeps **fast, unsalted hashes**, a dump of it is cracked overnight; if the API **trusts unverified tokens**, one forged JWT owns the management plane. The same two rules cover both: **store secrets slow and salted**, and **verify every token's signature and claims**.

## What's current vs broken (2026)

- **Password storage:** argon2id / bcrypt (cost ≥ 12) / yescrypt ✔ · unsalted MD5/SHA, any fast hash ✘.
- **Salt:** unique per user ✔ · none, or one shared global salt ✘.
- **JWT algorithm:** pinned RS256/ES256, or HS256 with a long random secret ✔ · `alg:none`, caller-controlled `alg`, weak HMAC secret ✘.
- **JWT checks:** verify signature **and** `exp` **and** `aud` **and** `iss` ✔ · decode-and-trust ✘.
- **Second factor:** TOTP / WebAuthn (Week 7) ✔ · password-only ✘.

## The through-line

Week 6 is **the credential at rest and in transit**: a password you must store without knowing it, and a token you must trust without a database. Store it **slow and salted**; verify every token's **signature and claims**. In Level 2 you'll *attack* weak auth (credential stuffing, `alg:none` bypass); in Level 3 you'll *detect* it (brute-force bursts, impossible-travel, anomalous token use). Learn to crack a hash and forge a token in the lab, and designing auth that resists both stops being guesswork.
