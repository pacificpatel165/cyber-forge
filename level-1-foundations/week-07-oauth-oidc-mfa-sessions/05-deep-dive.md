# Week 7 · OAuth2, OIDC, MFA and sessions — Deep dive

> One sitting, ~40 min. The mechanism under the flow — why PKCE and `state`, how refresh-token rotation detects theft, what WebAuthn actually signs — then the AI/ML detection angle. Links are **optional**.

## PKCE and `state` — the two things that make the redirect safe

The authorization-code flow sends data through the **browser** (the "front channel"), which is hostile: URLs land in history, logs, and `Referer` headers, and anyone can craft a redirect. Two parameters harden it:

- **PKCE** binds the code to the client that started the flow. The **Authorization Server** stores the `code_challenge` when it issues the code at `/authorize`, then re-checks `SHA256(code_verifier)` against it at `/token` (the mismatch you forced in lab B5) — so an intercepted code is useless without the verifier, which never leaves the client. Even a confidential web app should use it now (the OAuth 2.0 Security BCP recommends PKCE for *all* clients, not just public ones) — it defends against code interception and some mix-up attacks at no real cost.
- **`state`** is a random value the client sends to `/authorize` and checks on the way back. It ties the response to *this* user's session, which is what stops **CSRF on the callback** (an attacker tricking your browser into completing *their* login). PKCE protects the code; `state` protects the session — you need both. (Our mock echoes `state`; a real client must generate it randomly and verify it.)

## Access vs refresh — and detecting a stolen refresh token

Access tokens are short-lived precisely because they're **bearer** tokens: whoever holds one can use it, and you can't easily revoke a stateless JWT. So you keep them to minutes and use a **refresh token** to get new ones without re-login. Mind *where each token goes* (the token-flow diagram in the lab): the **client** sends the short-lived **access token** to the **Resource Server / API**, but sends the long-lived **refresh token** *only* back to the **Authorization Server**'s `/token` — the API never sees it. The refresh token is the long-lived secret — protect and *rotate* it:

- **Rotation (one-time-use):** each refresh returns a **new** refresh token and invalidates the old. If an attacker steals a refresh token and uses it, the legitimate client's next refresh presents the now-invalidated token → **reuse detected** → revoke the whole family. Rotation turns theft into a detectable event instead of a silent, long-lived compromise.
- Refresh tokens live server-side and are revocable; access tokens stay stateless and short. That split is the whole design: **statelessness where you want scale (access), state where you want control (refresh + revocation)**.

## OIDC vs SAML — same job, different era

Both are SSO ("log in once, use many apps"). **SAML** is XML, browser-POST, enterprise-heavy, and everywhere in legacy B2B. **OIDC** is JSON/REST/JWT, built for mobile and SPAs, and is what new systems use. If you're integrating with an NMS vendor's existing enterprise SSO you'll meet SAML; for anything you build, OIDC. Same trust model (an IdP vouches for the user); different wire format.

## What WebAuthn actually signs

A passkey registration stores a **public key** at the site. At login the server sends a **challenge**; the authenticator signs a structure that includes the challenge, the **relying-party ID** (the site's domain), and **client data** that the browser fills with the **real origin** it's talking to. The server verifies the signature against the stored public key **and** that the origin/RP-ID match itself. This is why phishing fails: the browser, not the user, asserts the origin, and it won't lie — so a signature produced on `bank.evil.example` simply doesn't verify for `bank.example`. Add **user verification** (a biometric/PIN unlocks the key) and you have two factors in one phishing-resistant gesture. It's the Week-5 public-key chain of trust, pointed at login.

## MFA fatigue and the push problem

Push MFA ("approve this login?") is convenient but adds a human-factor attack: **MFA bombing** — spam the victim with prompts until they tap "approve" to make it stop. Mitigations: **number-matching** (the user types a number shown on the login screen, so a blind "approve" can't succeed), rate-limiting prompts, and showing location/app context. Phishing-resistant factors (WebAuthn) sidestep the whole class.

## The AI/ML angle — detecting auth abuse

Login and token events are a dense, high-value signal stream — your Elastic/telemetry background again:

- **Impossible travel** — two logins from far-apart geographies inside minutes.
- **MFA bombing** — a burst of MFA prompts to one user, especially followed by a late approval.
- **Token / session anomalies** — the same `jti` or session cookie used from two IPs at once, tokens used long after issue, a sudden scope/role shift, or `aud`/alg shapes your issuer never mints (a forgery tell).
- **New-device / new-ASN logins**, and **illicit consent grants** (a user tricked into authorizing a malicious OAuth app — watch the IdP's consent/grant events for unfamiliar client IDs and broad scopes).

**Honest caveat:** triage signals, not verdicts — VPNs and shared NAT fake "impossible travel," and travel/new phones are legitimate. The model ranks; a human (or your Level-3 pipeline) decides.

## Your NETCONF / NMS tie-in

Operators SSO into the NMS via OIDC with phishing-resistant MFA; services call RESTCONF with client-credentials, short scoped tokens, and rotating refresh. The console uses hardened, rotated session cookies. All of the detection features above become NMS security-monitoring rules in Level 3, on the same login/token telemetry you already ship through Elasticsearch.

## Optional links (follow on a revisit)
- **RFC 9700 — OAuth 2.0 Security Best Current Practice** (the "do this, not that" for flows; read this one).
- **OpenID Connect Core** and the **.well-known/openid-configuration** discovery spec.
- **W3C WebAuthn** spec and `webauthn.guide` — how passkeys sign origin-bound challenges.
- **PortSwigger Web Security Academy** — OAuth, JWT, and authentication labs.
- OWASP **Session Management** and **Authentication** cheat sheets.
