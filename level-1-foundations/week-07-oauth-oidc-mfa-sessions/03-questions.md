# Week 7 · OAuth2, OIDC, MFA and sessions — Questions

> Answer without looking first, then expand **Show … answers** under each level to check.

## 🟩 Basic (recall + understanding)

1. What problem does OAuth2 solve, and why is giving an app your password the wrong answer?
2. What's the difference between **OAuth2** and **OIDC**, and which token tells you *who logged in*?
3. Which token do you **send to the API**, and which do you **read in the client**?
4. What is **PKCE** protecting against, in one sentence?
5. Name the three cookie flags and what each one stops.
6. In the lab, `mock_idp.py` plays **two OAuth server roles**. Name them, say which endpoints belong to each, and which role **you** play.

<details><summary>🟩 Show Basic answers</summary>

1. OAuth2 lets an app access your data on another service through a **scoped, revocable access token** instead of your password. Handing over the password gives the app **everything, forever**, with no way to scope it down or revoke it.
2. **OAuth2 = authorization** (an access token: *what* an app may do). **OIDC** is a thin layer on top that adds **authentication** (*who* you are) via the **id_token** (a signed JWT). The **id_token** tells you who logged in.
3. **Send the access_token** to the **Resource Server / API** (its `aud` is `device-api`); **read the id_token** in the **client** (its `aud` is the client — it says who the user is). The third token, the **refresh_token**, the client keeps and sends **only back to the Authorization Server's `/token`**. The client should never inspect or trust the access token's contents.
4. PKCE stops a **stolen authorization code** from being redeemed — the client must also present the secret **`code_verifier`**, which never left it (the Authorization Server checks `SHA256(verifier)` against the stored challenge).
5. **`Secure`** (HTTPS-only → no plaintext leak), **`HttpOnly`** (JS can't read it → XSS can't steal it), **`SameSite`** (not sent cross-site → blocks CSRF).
6. The **Authorization Server** — issues tokens: `/authorize` and `/token`, with `/jwks` and `/.well-known/openid-configuration` supporting it — and the **Resource Server / API** — consumes tokens: `/userinfo` (and the `/login` session demo). **You** are always the **client** (`curl`); the lab just collapses both server roles into one loopback process that real deployments split across separate services over HTTPS.

</details>

## 🟦 Mid (apply + analyse)

1. Why is **auth-code + PKCE** preferred over the **implicit** grant? What did implicit do wrong?
2. A service must call RESTCONF with **no user present**. Which grant, and why not just store a password?
3. TOTP and SMS get phished the same way. Describe the attack, and why **WebAuthn** stops it.
4. What is **session fixation**, and the one-line fix?

<details><summary>🟦 Show Mid answers</summary>

1. **Implicit** returned tokens directly in the redirect **URL fragment** (browser history, logs, `Referer` leaks) with no code-exchange step. **Auth-code + PKCE** returns a **one-time code** (not a token) and exchanges it on the **back channel** (client → Authorization Server `/token`, no browser in the middle), with PKCE **binding the exchange to the client** — so an intercepted code is useless. Implicit is deprecated.
2. **Client-credentials**: the service authenticates as **itself** and gets a short-lived, **scoped** access token. A static password in a config is long-lived, unscoped, painful to rotate, and leaks in dumps/logs; a client-credentials token expires in minutes and carries only the scopes it needs.
3. **Real-time relay phishing:** a fake site captures your password **and** your TOTP/SMS code and replays both to the real site before the code expires — the code is valid, so it works. **WebAuthn** stops it because login is a **signed challenge bound to the site's origin**: on the fake origin the signature won't verify for the real site, and there is **no code to type or relay**.
4. The attacker plants a **known session ID** in your browser *before* you log in, then reuses it afterwards to ride your authenticated session. **Fix:** **rotate (regenerate) the session ID on every login** and privilege change.

</details>

## 🟪 Advanced (design + evaluate — architect level)

1. Design the **login + token strategy** for the NetMind NMS — operators (humans) and microservices (machines) — resistant to phishing and token theft. Cover grant types, token lifetimes/scopes, MFA, and sessions.
2. Access tokens are short-lived; refresh tokens are long-lived. How do you handle **refresh-token theft**, and what's the trade-off versus just making access tokens long?
3. "We added TOTP, so we're MFA-secure." Where is this still weak, and what closes the gap?
4. Stateless JWT access tokens can't be revoked instantly, but you must be able to **cut off a compromised operator now**. How do you reconcile that?

<details><summary>🟪 Show Advanced answers</summary>

1. **Humans:** log in via OIDC **auth-code + PKCE** at the IdP with **phishing-resistant MFA** (passkeys/WebAuthn; TOTP as fallback). The console reads the **id_token** (who) and calls RESTCONF with a **short-lived (minutes) access token scoped per action** (`device:read`/`device:write`), verified with **pinned RS256 + `aud` + `iss`** (Week 6). **Machines:** **client-credentials** with their own keys and scoped tokens — no static passwords. **Refresh tokens:** rotating, revocable, server-side. **Sessions:** `Secure; HttpOnly; SameSite` cookies, rotated on login, with idle + absolute timeouts. **Authorization** (what a role may do) is enforced at RESTCONF/NACM on the token's `sub`/`scope` (Week 8). Net: phishing-resistant login, least-privilege short tokens, revocable refresh, hardened sessions.
2. Make refresh tokens **rotating / one-time-use**: each refresh issues a new refresh token and invalidates the old one. If a **stolen** refresh token is used, the legitimate client's next refresh fails — **reuse detected** — and you revoke the whole token family. Keep them server-side and revocable. **Trade-off:** this needs state and reuse-detection logic, but it beats long-lived access tokens (unrevocable, long theft window). Short access + rotating refresh bounds both the theft window and the detection gap.
3. TOTP is **phishable** (real-time relay), and the **shared secret** can leak at enrollment or from the server's secret store; **push** adds MFA-fatigue/bombing. The gap closes with **origin-bound, phishing-resistant factors** — WebAuthn/passkeys or FIDO2 keys — plus **number-matching** on push and rate-limiting/anomaly detection on MFA prompts. Treat TOTP as *better-than-password*, not the end state.
4. **Short TTL + a thin revocation layer.** Keep access tokens short (minutes) so the window is small, and have the resource server consult a server-side check for the **immediate** case — a `jti`/`sub` **deny-list**, or a per-user **token-version** counter bumped on "revoke all". You trade a little statelessness for the ability to kill a compromised operator **now**; for the management plane that's the right trade.

</details>
