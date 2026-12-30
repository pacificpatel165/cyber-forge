# Week 6 · Passwords, hashing and JWTs — Questions

> Answer without looking first, then expand **Show … answers** under each level to check. Write your answer under each question first.

## 🟩 Basic (recall + understanding)

1. Why is a *fast* hash like SHA-256 a poor choice for storing passwords, even though it's cryptographically strong?
2. What two things does a **salt** prevent, and does a salt need to be secret?
3. In a JWT, which part is protected by the signature, and which parts can **anyone** read?
4. What does **`alg:none`** mean, and why is it dangerous?
5. Name the fields inside a `$6$salt$digest` shadow entry.

<details><summary>🟩 Show Basic answers</summary>

1. "Strong" means hard to invert mathematically, but passwords are low-entropy guesses. SHA-256 is **fast** (billions/sec on a GPU) and **deterministic/unsalted**, so an attacker brute-forces cheaply, identical passwords collide, and rainbow tables invert common ones instantly. Password storage needs a **deliberately slow, salted** function (bcrypt/argon2id).
2. It prevents **precomputation** (rainbow tables become useless — they'd need rebuilding per salt) and **cross-user correlation** (two users with the same password get different hashes). A salt does **not** need to be secret — only **unique per user**. (A secret value kept out of the DB is a *pepper*.)
3. The signature covers **header + payload**, but anyone can base64url-decode and **read** both — a JWT is **not encrypted**. Only the signature, *and the server actually checking it*, provides integrity/authenticity.
4. `alg:none` is a JWT whose header declares no signature algorithm and carries an empty signature. A server that doesn't **pin** the algorithm will accept it **unsigned**, so anyone can forge any claims. Fix: hard-code the accepted algorithm server-side.
5. The **scheme id** (`$6$` = sha512crypt), the **salt**, and the **digest** (hash). Some schemes also encode cost/parameters in the field — `$2b$12$…` (bcrypt cost 12), `$argon2id$v=19$m=…,t=…,p=…$…`.

</details>

## 🟦 Mid (apply + analyse)

1. Two users choose the same password. With an **unsalted** hash vs a **salted** hash, how does the attacker's effort differ?
2. You raise bcrypt's cost from **10 to 13**. What happens to a legitimate login, and to an attacker's guessing rate?
3. Explain the **RS256→HS256 algorithm-confusion** attack in two sentences. What single server-side rule prevents it?
4. A JWT's signature verifies and it isn't expired, but it was minted for a **different service**. What check catches this, and which claim does it use?

<details><summary>🟦 Show Mid answers</summary>

1. **Unsalted:** identical password → identical hash, so cracking it once reveals **both** (and a rainbow table may invert it with no cracking at all). **Salted:** the two hashes differ, so the attacker must run the wordlist **against each salt separately** — no bulk discount, no precomputation. Salt doesn't make any single hash harder; it removes the attacker's economies of scale.
2. `+3` cost = `2^3 = 8×` more work **per hash**. A tuned login goes from ~0.1 s to ~0.8 s (still fine); the attacker's guesses/sec drop ~8×. Each `+1` doubles the cost for **both** sides — but the defender pays it **once per login**, the attacker pays it **per guess**, which is why the knob favours the defender.
3. The server issues **RS256** and verifies with its **public** key; the attacker signs an **HS256** token using that public key's bytes as the HMAC secret, and a verifier that accepts *both* algorithms with the same key recomputes HMAC and accepts the forgery. **Fix:** pin exactly one algorithm (and key type) server-side — never let the token's header choose.
4. The **audience** check: the verifier must **require its own `aud`** value, so a token with `aud: billing-api` is rejected by the `device-api` verifier. (Also verify `iss` so only your issuer's tokens are accepted.)

</details>

## 🟪 Advanced (design + evaluate — architect level)

1. Design how NetMind should **store** device/service credentials and **issue + verify** API tokens for RESTCONF/NMS, so the system survives **both** a database dump **and** a forged token. Cover hashing choice, token type, and verification rules.
2. "We salt our passwords, so we're fine." Why is salt **necessary but not sufficient**, and what else is required?
3. Passwords are being replaced by **passkeys (WebAuthn/FIDO2)**. In crypto terms, what changes, and why is a passkey **phishing-resistant** where password + TOTP is not? (preview of Week 7)
4. You issue **millions of stateless JWTs**. Revocation is hard for stateless tokens — how do you handle a compromised token or a logout, and what's the trade-off?

<details><summary>🟪 Show Advanced answers</summary>

1. **At rest:** hash credentials with **argon2id** (or bcrypt cost ≥ 12 / yescrypt), a **unique salt** per credential, plus a **pepper** held in an HSM/secret store so a DB-only dump can't be cracked offline. **Tokens:** issue **JWTs**, preferably **RS256/ES256** so the signing key never leaves the issuer and every service verifies with the **public** key (symmetric HS256 is fine only with a ≥ 32-byte random secret). **Verification on every service:** pin the algorithm, verify the signature, and require **`exp`** (short-lived — minutes), **`aud`** (this service), **`iss`** (your issuer); renew with **refresh tokens**. Machine-to-machine (NMS ↔ microservice) uses the client-credentials grant (Week 7). Net: slow+salted+pepper defeats the dump; pinned-alg + claim checks + asymmetric keys defeat the forgery.
2. Salt defeats **precomputation** and **correlation**, but does nothing about **speed** — with a fast hash the attacker still brute-forces each salted hash at billions/sec. You also need a **slow, tunable KDF** (bcrypt/scrypt/argon2id): salt removes the bulk discount, the **work/memory factor** makes each remaining guess expensive. Both, together.
3. A passkey is an **asymmetric keypair** (think a per-site client cert): the **private key never leaves** the device's secure element, the site stores only the **public key**, and login is a **signed challenge** — there's no shared secret to breach or phish. It's **phishing-resistant** because the browser binds the signature to the real site's **origin**: a lookalike phishing page receives a signature that won't verify for the true domain, whereas a human will happily type a password + TOTP into the fake page. It's the Week-5 public-key trust model applied to login.
4. Keep **access tokens short-lived** (minutes) so a stolen one self-expires, and pair them with **refresh tokens** that you *can* revoke (checked against a server-side store). For an immediate kill, keep a small **deny-list of revoked token IDs (`jti`)** that each verifier consults. Trade-off: stateless tokens buy scale and no per-request DB lookup, but **true instant revocation needs some state** — so the common answer is **short TTL + refresh + a `jti` deny-list** for the rare forced logout, accepting a tiny window where a leaked access token still works until it expires.

</details>
