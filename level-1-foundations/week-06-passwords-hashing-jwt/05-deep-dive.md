# Week 6 · Passwords, hashing and JWTs — Deep dive

> One sitting, ~40 min. The mechanism under the lab — *why* slow hashes and signed tokens actually resist attackers — then the economics, the move to passkeys, and the AI/ML detection angle. Links are **optional**.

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
