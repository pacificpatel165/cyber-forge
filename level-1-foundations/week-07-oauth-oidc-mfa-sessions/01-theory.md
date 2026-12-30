# Week 7 · OAuth2, OIDC, MFA and sessions — Theory

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> 45 minutes, Monday. Week 6 was the **credential** — a password you store without knowing it, a JWT you trust without a database. Week 7 is how you **prove identity with those**: delegated login (**OAuth2 / OIDC**), a **second factor** (MFA), and keeping the logged-in state (**sessions/cookies**). This is the "what you have / who vouches for the login" half of authentication, and it maps straight onto your NMS world — operators logging in via SSO, services authenticating to RESTCONF with machine tokens.

---

## Contents

- [Abbreviations (quick reference)](#abbreviations-quick-reference)
- [The problem OAuth2 solves](#the-problem-oauth2-solves)
- [The four roles](#the-four-roles)
- [Grant types — pick the right flow](#grant-types--pick-the-right-flow)
- [PKCE — why the modern flow is safe](#pkce--why-the-modern-flow-is-safe)
- [The three tokens (and OIDC)](#the-three-tokens-and-oidc)
- [MFA — the second factor](#mfa--the-second-factor)
- [Why TOTP is phishable and passkeys are not](#why-totp-is-phishable-and-passkeys-are-not)
- [Sessions and cookies](#sessions-and-cookies)
- [Your NETCONF / NMS tie-in](#your-netconf--nms-tie-in)
- [What's current vs broken (2026)](#whats-current-vs-broken-2026)
- [The through-line](#the-through-line)

---

## Abbreviations (quick reference)

Skim this once, then refer back as the terms appear below.

| Term | Expands to | In one line |
|---|---|---|
| **OAuth2** | Open Authorization 2.0 | delegated **authorization** — an app gets a scoped token, not your password |
| **OIDC** | OpenID Connect | a thin **authentication** layer on OAuth2 — adds the `id_token` (*who* logged in) |
| **IdP** | Identity Provider | the Authorization Server that authenticates you (Okta, Entra ID, Keycloak) |
| **SSO** | Single Sign-On | log in once, use many apps |
| **SPA** | Single-Page Application | a browser app (React/Angular) — a "public" client that can't keep a secret |
| **PKCE** | Proof Key for Code Exchange | binds the auth code to the client that started the flow |
| **JWT** | JSON Web Token | a signed, self-describing token (Week 6) |
| **JWKS** | JSON Web Key Set | the Authorization Server's public keys, used to verify token signatures |
| **MFA** | Multi-Factor Authentication | require a second factor from a different category |
| **TOTP** | Time-based One-Time Password | RFC 6238 — a 6-digit code from `secret + current time` |
| **HOTP** | HMAC-based One-Time Password | the counter-based cousin of TOTP |
| **SMS** | Short Message Service | text-message codes — phishable, SIM-swappable |
| **WebAuthn / FIDO2** | Web Authentication / Fast IDentity Online 2 | the passkey standard — origin-bound, phishing-resistant |
| **CSRF** | Cross-Site Request Forgery | tricking your browser into sending an authenticated request |
| **XSS** | Cross-Site Scripting | attacker JavaScript running inside your page |
| **ROPC** | Resource Owner Password Credentials | a deprecated grant where the app handles your password |
| **API** | Application Programming Interface | the Resource Server endpoint a token calls |
| **Bearer token** | — | a token where possession = permission; sent as `Authorization: Bearer <token>` |
| **Introspection** | RFC 7662 | the API asks the Authorization Server "is this (opaque) token valid?", per request |
| **NMS** | Network Management System | your domain — the platform that manages network devices |
| **NETCONF / RESTCONF** | Network Configuration / REST Configuration | the protocols the NMS uses to configure devices |

---

## The problem OAuth2 solves

You want app A ("print my photos") to access your photos on service B, **without giving A your B password**. Handing over the password would give A everything, forever, with no way to scope or revoke. **OAuth2** is the protocol for **delegated authorization**: B issues A a scoped, revocable **access token** instead of your password. OAuth2 is about **access** ("what may this app do"), *not* about proving who you are — that gap is what OIDC fills (below).

## The four roles

Every OAuth2 flow has the same cast:

- **Resource owner** — you (the human who owns the data).
- **Client** — the app that wants access (a web app, a mobile app, an NMS microservice).
- **Authorization server** — issues tokens after the owner consents (the "IdP": Okta, Entra ID, Keycloak, your own).
- **Resource server** — the API that holds the data and accepts the access token (a RESTCONF endpoint, a photo API).

The client never sees the password; it gets a **token** from the authorization server and presents it to the resource server.

![The four roles and who talks to whom — the client collects a token from the Authorization Server and spends it at the Resource Server](img/oauth-four-roles.svg)

## Grant types — pick the right flow

The **grant type** is how the client obtains the token. Use the right one:

- **Authorization code + PKCE** — the modern default for anything a user logs into (web, mobile, SPA). The user authenticates at the authorization server, the client gets a short-lived **code**, and exchanges it for tokens. **This is the one you learn hands-on.**
- **Client credentials** — **machine-to-machine**, no user: a service authenticates as *itself* with its own credentials. **This is your NMS ↔ microservice case** (a service account calling RESTCONF).
- **Device code** — for input-constrained devices (a TV: "go to example.com/activate and enter ABCD").
- **Deprecated:** **implicit** (tokens in the URL — leaks) and **password/ROPC** (the app handles the password — defeats the point). Don't use these.

## PKCE — why the modern flow is safe

![The authorization-code + PKCE flow — who talks to whom, and what PKCE binds](img/oauth-pkce-flow.svg)

A **public client** (a mobile app, a SPA) can't keep a secret — anyone can unpack the app. So an attacker who **intercepts the authorization code** could redeem it. **PKCE (Proof Key for Code Exchange)** fixes this:

1. Before starting, the client makes a random **`code_verifier`** and sends only its hash, the **`code_challenge` = BASE64URL(SHA256(verifier))**, to the authorization server.
2. When the client later redeems the code, it must present the original **`code_verifier`**.
3. The server recomputes the hash and checks it matches the challenge it stored.

A stolen code is useless without the verifier, which never left the client. You'll compute the verifier/challenge by hand and watch a wrong one get rejected.

## The three tokens (and OIDC)

OAuth2 gives you an **access token** and (usually) a **refresh token**. **OpenID Connect (OIDC)** is a thin layer *on top* of OAuth2 that adds authentication — *who logged in* — via a third token, the **id_token**:

| Token | For whom | Purpose | Lifetime |
|---|---|---|---|
| **access_token** | the **resource server** (API) | "this bearer may call the API with these scopes" | short (minutes) |
| **refresh_token** | the **authorization server** | get a new access token without re-login | long, revocable |
| **id_token** (OIDC) | the **client** | "*who* logged in" — a signed JWT with `sub`, `iss`, `aud`, `nonce` | short |

![The three tokens — who holds each and what it's for](img/token-types.svg)

The rule of thumb: **the access token is for the API, the id_token is for the client.** A client should *read* the id_token (who is this user) and *send* the access token (to call the API) — never inspect or trust the access token's contents itself. OIDC also standardises **discovery** (`/.well-known/openid-configuration`), the **JWKS** endpoint (public keys to verify id_tokens), and **userinfo** (claims about the user). You'll hit all of these in the lab.

### How the API verifies a Bearer token — the "missing arrow"

A natural question from the four-roles picture: the client sends the access token to the API as a **`Bearer`** token, yet there's no arrow from the API back to the Authorization Server — so **how does the API know the token is real** without asking? First, the key point: the client did **not** create that token — it only **relays** the access token the Authorization Server signed, and it *couldn't* forge it. So the API only has to check the issuer's work, and there are three ways that happens:

![Three ways an API verifies a Bearer token — offline JWT signature, online introspection, or same-organization internal lookup](img/token-verification.svg)

1. **Self-contained (JWT) — verified offline.** The token carries its claims **and** a signature. The API fetches the Authorization Server's **public keys** from `JWKS` **once** (then caches them), and after that verifies every token's signature locally — checking `exp`, `aud`, `iss` too. **No per-request call.** It's Week 5's public-key trust applied to Week 6's JWT, and it's what the lab's `/userinfo` does (RS256 via `/jwks`).
2. **Opaque token — verified online.** If the token is a random string with no readable claims, the API can't check it alone; it calls the Authorization Server's **introspection** endpoint (RFC 7662) per request (often cached briefly) to ask "valid? what scopes?". *That* is a real per-request arrow.
3. **Same organization — no boundary at all.** Very often the Authorization Server and the Resource Server are **the same company** — your `Myself → Claude → GitHub` case. GitHub both issues the token (`gho_…`) and serves your repos, so it verifies with an **internal token-store lookup** that never leaves GitHub. There's no arrow because there's no network boundary.

So the "missing arrow" is correct: the API trusts a token by its **signature** (offline) or a **shared store** (same org), and only *sometimes* by an explicit **introspection** call — never by trusting the client, who merely carried it.

## MFA — the second factor

![The three factors, and why a passkey resists phishing where TOTP can't](img/mfa-factors.svg)

A password is one factor ("know"). **MFA (Multi-Factor Authentication)** requires a second, from a different category:

- **Something you know** — password, PIN.
- **Something you have** — a phone (TOTP app), a hardware key, a passkey.
- **Something you are** — fingerprint, face.

Common second factors, weakest to strongest: **SMS code** (phishable, SIM-swappable) < **TOTP** (Time-based One-Time Password, RFC 6238 — a 6-digit code from `shared secret + current time`) ≈ **push** (phishable via "MFA fatigue") < **WebAuthn / passkeys** (phishing-resistant). You'll generate and verify TOTP codes by hand.

## Why TOTP is phishable and passkeys are not

TOTP and SMS share a fatal weakness: **you type the code into whatever site asked for it.** A phishing page relays your password *and* your TOTP code to the real site in real time — the code is valid, so it works. **WebAuthn / passkeys** close this: a passkey is an **asymmetric keypair** (Week 5's idea) where the private key never leaves your device, the site stores only the **public key**, and login is a **signed challenge bound to the site's origin**. On a lookalike phishing site the origin differs, so the signature won't verify for the real site — there is **no code to relay**. You'll see this defeat phishing in ~30 lines of code.

## Sessions and cookies

![A session cookie's flags — and the attack each one stops](img/session-cookie.svg)

After you authenticate, the server keeps you logged in with a **session** — usually a random **session ID in a cookie** (server-side session) or a token. The cookie's flags are its security:

- **`Secure`** — only sent over HTTPS (never leaks in plaintext).
- **`HttpOnly`** — JavaScript can't read it (an XSS bug can't steal the session).
- **`SameSite=Strict/Lax`** — not sent on cross-site requests (blocks **CSRF**).

Two classic attacks: **session fixation** (attacker sets a known session ID *before* you log in, then rides it — fix: rotate the ID on login) and **session hijacking** (steal the cookie via XSS or a plaintext channel — fix: the three flags above).

## Your NETCONF / NMS tie-in

Operators log into the NMS via **OIDC SSO** (with MFA on the management plane). NMS microservices authenticate to RESTCONF with the **client-credentials** grant and short-lived, scoped access tokens — never a shared static password. The id_token tells the UI *who* the operator is; the access token (scoped `device:read` / `device:write`) is what RESTCONF checks. Session/cookie hardening protects the operator console. Get the grant type, the token scoping, and MFA right and the management plane stops being the soft target.

## What's current vs broken (2026)

- **Flow:** authorization code **+ PKCE** ✔ · implicit / password (ROPC) grants ✘.
- **Tokens:** short access + rotating refresh ✔ · long-lived static bearer tokens ✘.
- **Token checks:** verify signature + `exp` + `aud` + `iss` (Week 6) ✔ · decode-and-trust ✘.
- **MFA:** WebAuthn / passkeys, or TOTP ✔ · SMS-only, or no MFA ✘.
- **Cookies:** `Secure; HttpOnly; SameSite` + rotate on login ✔ · naked session cookies ✘.

## The through-line

Week 6 made the credential; Week 7 **uses** it safely: delegate access with a scoped token instead of a password, add a phishing-resistant second factor, and keep the session in a hardened cookie. In Level 2 you'll *attack* weak auth (OAuth redirect/`state` bugs, missing PKCE, MFA-fatigue, session fixation); in Level 3 you'll *detect* it (impossible travel, MFA-bombing, token reuse). Learn the auth-code + PKCE flow, TOTP, and cookie flags here, and you can design a login that a phisher can't walk through.
