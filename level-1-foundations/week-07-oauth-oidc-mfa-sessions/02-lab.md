# Week 7 · OAuth2, OIDC, MFA and sessions — Lab

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> [!IMPORTANT]
> **Start clean, even if you jumped straight to this week.**
> **You need:** Docker. A fresh container and mock provider are created below.
> From the repo folder, list leftovers from any week, then remove them:
> ```bash
> bash tools/lab-reset.sh          # lists only
> bash tools/lab-reset.sh --yes    # removes what was listed
> ```

> Everything runs in a throwaway Ubuntu container you own, against a **mock OpenID Connect provider** you start locally — no external IdP, no real accounts. You'll walk the **authorization-code + PKCE** flow with `curl`, decode the tokens, prove **PKCE** stops a stolen code, get a **machine-to-machine** token, generate and verify **TOTP** codes, watch a **passkey defeat phishing**, and harden a **session cookie**.

![The authorization-code + PKCE flow — who talks to whom, and what PKCE binds](img/oauth-pkce-flow.svg)

---

## Contents

- [How to read this lab](#how-to-read-this-lab)
- [Set up the box and start the mock provider](#set-up-the-box-and-start-the-mock-provider)
- [Part A — Basic (Tue): OAuth2/OIDC anatomy + PKCE (~15 min)](#part-a--basic-tue-oauth2oidc-anatomy--pkce-15-min)
- [Part B — Intermediate (Wed): the auth-code + PKCE flow (~35 min)](#part-b--intermediate-wed-the-auth-code--pkce-flow-35-min)
- [Part C — Advanced (Thu): MFA — TOTP and passkeys (~30 min)](#part-c--advanced-thu-mfa--totp-and-passkeys-30-min)
- [Part D — Detect & fix (Fri): sessions, cookies, and the audit (~20 min)](#part-d--detect--fix-fri-sessions-cookies-and-the-audit-20-min)
- [What "good" looks like this week](#what-good-looks-like-this-week)

---

## How to read this lab

Each command block is followed by a **Command · What it does · Result** table. The flow in Part B is a chain — each step's output (the PKCE pair, the code, the tokens) feeds the next, so run it top to bottom in one shell.

**Legal line:** the only server you touch is the mock provider you start on `127.0.0.1`. Never point these commands at a real IdP, your company SSO, or anyone's account — walking an OAuth flow against a system you don't own is unauthorised access.

---

## Set up the box and start the mock provider

> **Fastest path** — from your WSL repo:
>
> ```bash
> cd ~/MyWorkSpace/AI_Projects/Cyber-Forge/level-1-foundations/week-07-oauth-oidc-mfa-sessions
> bash start-lab.sh
> ```
>
> Then inside the container:
>
> ```bash
> bash /lab/setup.sh                       # python3+pyjwt, curl, openssl, oathtool
> cp -r /lab/demo ~/demo && cd ~/demo
> python3 mock_idp.py &                     # mock OIDC provider on 127.0.0.1:9000
> sleep 1
> curl -s 127.0.0.1:9000/.well-known/openid-configuration   # it's alive
> ```

The `demo/` folder holds `mock_idp.py` (the provider), `jwtdecode.py` (decode a token's header+payload), and `passkey_demo.py` (the phishing-resistance demo).

**What you just started — the client, the server, and its routes:**

![Lab architecture: the client (curl) and the mock provider's routes — what each GET/POST does](img/lab-architecture.svg)

`mock_idp.py` is a single Python process that plays **both** OAuth roles — the **Authorization Server** (issues tokens at `/authorize` and `/token`) and the **Resource Server / API** (checks them at `/userinfo`). Each route's method and purpose is in the diagram above; the lab is just you (curl, the *client*) calling those routes in order. Real deployments split these roles across separate services over HTTPS — the lab collapses them into one loopback server so the whole flow fits on one screen.

---

## Part A — Basic (Tue): OAuth2/OIDC anatomy + PKCE (~15 min)

```bash
mkdir -p ~/auth7 && cd ~/auth7
```

![The three tokens — who holds each and what it's for](img/token-types.svg)

A real OIDC provider advertises everything about itself. Read its **discovery** document and its **public keys**:

```bash
curl -s 127.0.0.1:9000/.well-known/openid-configuration    # endpoints + capabilities
curl -s 127.0.0.1:9000/jwks                                 # public keys to verify id_tokens
```

Now build a **PKCE** pair — a random secret (`code_verifier`) and the hash you'll send up front (`code_challenge`):

```bash
VERIFIER=$(openssl rand -base64 48 | tr -dc 'A-Za-z0-9' | cut -c1-48)
CHALLENGE=$(printf '%s' "$VERIFIER" | openssl dgst -binary -sha256 | openssl base64 -A | tr '+/' '-_' | tr -d '=')
echo "verifier  (secret, stays in the client): $VERIFIER"
echo "challenge (sent to the auth server)    : $CHALLENGE"
```

| Command | What it does | Result |
|---|---|---|
| `curl …/.well-known/openid-configuration` | the provider's self-description (auth/token/userinfo/jwks URLs) | JSON |
| `curl …/jwks` | the RS256 **public** key(s) clients use to verify id_tokens | JSON |
| `openssl rand … \| tr …` | a random high-entropy **`code_verifier`** | a 48-char string |
| `… sha256 \| base64url` | **`code_challenge` = BASE64URL(SHA256(verifier))** | the hash |

> **You should see:** the discovery JSON lists `authorization_endpoint`, `token_endpoint`, `userinfo_endpoint`, `jwks_uri`, and `code_challenge_methods_supported: ["S256"]`. Keep `$VERIFIER` and `$CHALLENGE` in this shell — Part B uses them.

---

## Part B — Intermediate (Wed): the auth-code + PKCE flow (~35 min)

> **Read this first — who runs what.** Every command in Part B is run by **you, the client** (`curl` in the lab box). The server is `mock_idp.py` — already running, it only ever *responds*; you never run anything "on the server" by hand. What changes step to step is **which server role you call**: the **Authorization Server** (`GET /authorize`, `POST /token`) or the **Resource Server / API** (`GET /userinfo`). Each step carries a banner — **Client → ⟨role⟩ · `METHOD /path`** — so you always know which box on the lab-architecture diagram you are talking to.

### B1 · Client → Authorization Server · `GET /authorize`

**Goal — get a one-time `code`.** You send the server your **`code_challenge`** (the *public hash* of your secret verifier from Part A). The server authenticates the user (our mock auto-consents), stores that challenge against the new code, and **redirects back** with `?code=…`.

```bash
CODE=$(curl -s -o /dev/null -w '%{redirect_url}' \
  "127.0.0.1:9000/authorize?response_type=code&client_id=lab-client&redirect_uri=http://localhost/cb&scope=openid%20email%20device:read&state=xyz&code_challenge=$CHALLENGE&code_challenge_method=S256" \
  | sed -n 's/.*code=\([^&]*\).*/\1/p')
echo "authorization code: $CODE"
```

**Reading the command:** `-o /dev/null` discards the (empty) body; `-w '%{redirect_url}'` prints the **`Location`** header the server redirected to; `sed` extracts the `code=` value from that URL. So `$CODE` is exactly what a browser would have carried back to your app's `redirect_uri`. Note what you did **not** send — the secret `code_verifier` itself. Only its hash (`$CHALLENGE`) left the client. Hold that thought for B5.

### B2 · Client → Authorization Server · `POST /token`

**Goal — swap the code for tokens.** Now you send **both** the `code` **and** the original secret **`code_verifier`**. The server recomputes `SHA256(code_verifier)` and checks it equals the `code_challenge` it stored in B1; on a match it mints tokens. *This is step 1 → 2 on the token-flow diagram below: your POST, and its `200 OK` carrying three tokens.*

```bash
curl -s -X POST 127.0.0.1:9000/token \
  -d grant_type=authorization_code -d code=$CODE -d code_verifier=$VERIFIER \
  -d redirect_uri=http://localhost/cb -d client_id=lab-client > tokens.json
python3 -m json.tool tokens.json
```

**What comes back — the `200 OK` body, saved to `tokens.json`:**

```json
{
  "token_type": "Bearer",
  "expires_in": 300,
  "scope": "openid email device:read",
  "access_token": "eyJ...   <- signed JWT, aud = device-api",
  "id_token":     "eyJ...   <- signed JWT, aud = lab-client",
  "refresh_token": "a long opaque string"
}
```

Three tokens in one response — the heart of OIDC, and each has a **different audience and destination**. Here is the architecture of who issues each, who holds it, and who it's for:

![The three tokens across client and server — id_token for the client, access_token for the API, refresh_token back to the token endpoint](img/token-flow.svg)

The rule to carry away: the **id_token** is the client's proof of *who* logged in (its `aud` is the **client**, so the client reads it and never forwards it); the **access_token** is the key the client presents to the **API** (its `aud` is `device-api`, short-lived); the **refresh_token** is an opaque ticket the client keeps and sends **only back to `/token`** to mint fresh access tokens without a new login.

### B3 · Client (local, no network) · decode the two JWTs

**Goal — see the difference with your own eyes.** This runs **entirely on the client**: decoding a JWT needs no server, because its header and payload are just **base64url** (Week 6). You are *reading* the tokens here, not verifying them.

```bash
python3 ~/demo/jwtdecode.py "$(python3 -c "import json;print(json.load(open('tokens.json'))['id_token'])")"
python3 ~/demo/jwtdecode.py "$(python3 -c "import json;print(json.load(open('tokens.json'))['access_token'])")"
```

**Compare the two:** the **id_token**'s `aud` is `lab-client` (it is *for you, the client*); the **access_token**'s `aud` is `device-api` (it is *for the API*). Same login, two tokens, two audiences — that is the whole point.

### B4 · Client → Resource Server / API · `GET /userinfo`

**Goal — actually use the access token.** You present it as a **`Bearer`** token; the API (a different role on the same mock) **verifies** it — RS256 signature (public key from `/jwks`) + `aud=device-api` + `iss` — and only then returns data. *This is step 4 → 6 on the token-flow diagram.*

```bash
AT=$(python3 -c "import json;print(json.load(open('tokens.json'))['access_token'])")
curl -s -H "Authorization: Bearer $AT" 127.0.0.1:9000/userinfo
```

**Why it works:** the token was signed with the Authorization Server's private key; the API checks it with the matching **public** key. You never sent a password to the API — the verified token *is* your proof.

| Command | What it does | Result |
|---|---|---|
| `/authorize?…&code_challenge=…` | user authenticates; server returns a one-time **code** (here via redirect) | `code=…` |
| `/token` with `code` + `code_verifier` | server checks PKCE, issues **access + id + refresh** tokens | `tokens.json` |
| `jwtdecode.py id_token` | **who logged in** — `sub`, `iss`, `aud=lab-client`, `email` | prints claims |
| `jwtdecode.py access_token` | **what it may do** — `aud=device-api`, `scope`, short `exp` | prints claims |
| `/userinfo` with `Bearer` | the resource server **verifies** the token (RS256 + `aud` + `iss`) and returns claims | user JSON |

> **You should see:** three tokens; the **id_token**'s `aud` is the **client** (`lab-client`), the **access_token**'s `aud` is the **API** (`device-api`) — that's the "id_token for the client, access_token for the API" rule, live. `/userinfo` returns Alice's claims only because the token verifies.

### B5 · Forge-tests — three attacks, and exactly what makes each fail

Here **you play the attacker**. Read the comment above each command — it says who you are pretending to be and, crucially, **what you send wrong**.

```bash
# (a) STOLEN CODE, WRONG VERIFIER.
#     A code grabbed from the redirect URL is useless without the verifier —
#     and the verifier NEVER left the real client (B1 sent only its hash).
#     So: mint a fresh code bound to the REAL $CHALLENGE, then try to redeem it
#     with a DIFFERENT secret, the way an attacker who only has the code must.
WRONG_VERIFIER=$(openssl rand -base64 48 | tr -dc 'A-Za-z0-9' | cut -c1-48)
echo "real  verifier (victim's, never on the wire): $VERIFIER"
echo "wrong verifier (attacker's guess)           : $WRONG_VERIFIER"
CODE2=$(curl -s -o /dev/null -w '%{redirect_url}' "127.0.0.1:9000/authorize?response_type=code&client_id=lab-client&redirect_uri=http://localhost/cb&scope=openid&code_challenge=$CHALLENGE&code_challenge_method=S256" | sed -n 's/.*code=\([^&]*\).*/\1/p')
curl -s -X POST 127.0.0.1:9000/token -d grant_type=authorization_code -d code=$CODE2 -d code_verifier=$WRONG_VERIFIER -d redirect_uri=http://localhost/cb -d client_id=lab-client; echo

# (b) TAMPERED TOKEN. Append one character to the access token, then call the API.
curl -s -H "Authorization: Bearer ${AT}x" 127.0.0.1:9000/userinfo; echo

# (c) REPLAY. Reuse $CODE from B1 — the one you already spent in B2.
curl -s -X POST 127.0.0.1:9000/token -d grant_type=authorization_code -d code=$CODE -d code_verifier=$VERIFIER -d redirect_uri=http://localhost/cb -d client_id=lab-client; echo
```

> **You should see — and exactly why:**
>
> - **(a)** `invalid_grant … PKCE code_verifier does not match code_challenge`. When `/authorize` issued `$CODE2`, the server stored `code_challenge = SHA256($VERIFIER)`. At redemption it computes `SHA256($WRONG_VERIFIER)`, compares the two hashes, and they differ — so it refuses. The real verifier was **never transmitted** (B1 sent only its hash), so an attacker who sniffs the `code` out of the redirect URL still cannot finish the swap. *That is precisely what PKCE buys you.*
> - **(b)** `invalid_token`. The extra `x` breaks the RS256 signature; the API rejects the token **before it trusts a single claim** (Week 6, live).
> - **(c)** `invalid_grant … unknown or already-used code`. The server deleted (`pop`ped) the code the instant it was redeemed in B2, so it no longer exists — codes burn after one use, which kills replay.

### B6 · Client → Authorization Server · `POST /token` (client_credentials)

**No user, no PKCE.** Here the client *is* a service, authenticating as **itself** for a scoped token — your NMS service-account case. Same `/token` endpoint as B2, but a different `grant_type`, and the response carries **only an access_token** (no id_token — there is no human to identify; no refresh_token — the service just re-authenticates when it needs a new one).

```bash
curl -s -X POST 127.0.0.1:9000/token -d grant_type=client_credentials -d client_id=nms-service -d scope=device:read > svc.json
python3 ~/demo/jwtdecode.py "$(python3 -c "import json;print(json.load(open('svc.json'))['access_token'])")"
```

> **You should see:** an access token with `sub: nms-service`, `aud: device-api`, `scope: device:read`, and a short `exp` — exactly what a RESTCONF service account should present, instead of a static shared password.

---

## Part C — Advanced (Thu): MFA — TOTP and passkeys (~30 min)

![The three factors, and why a passkey resists phishing where TOTP can't](img/mfa-factors.svg)

### C1. TOTP (RFC 6238): shared secret + time → a 6-digit code

```bash
SECRET=$(head -c20 /dev/urandom | base32 | tr -d '=')   # the secret an authenticator app would store
echo "TOTP secret (base32): $SECRET"
oathtool --totp -b "$SECRET"                             # the code valid right now (changes every 30s)
```

### C2. Verify a code the way a server does (allow ±1 step of clock skew)

```bash
CODE=$(oathtool --totp -b "$SECRET"); echo "user enters: $CODE"
oathtool --totp -b "$SECRET" -w 1 "$CODE" && echo "ACCEPTED (code valid in the window)" || echo "REJECTED"
oathtool --totp -b "$SECRET" -w 1 "000000" && echo "ACCEPTED" || echo "REJECTED (wrong code)"
```

### C3. HOTP (counter-based) for contrast

```bash
oathtool --hotp -b "$SECRET" -c 1       # same algorithm, but advanced by a counter, not time
```

| Command | What it does | Result |
|---|---|---|
| `oathtool --totp -b SECRET` | compute the current TOTP code from `secret + time` | 6 digits |
| `oathtool --totp -b SECRET -w 1 CODE` | verify `CODE`, allowing ±1 time step (exit 0 = match) | prints offset / exit code |
| `oathtool --hotp -b SECRET -c N` | HOTP: same, but from a **counter** `N` instead of time | 6 digits |

> **You should see:** the valid code is `ACCEPTED`, `000000` is `REJECTED`. The code lives ~30–60s — but note **you typed it in**, which is exactly why TOTP (and SMS) are **phishable**: a fake site relays your code to the real one in real time.

### C4. Why a passkey beats TOTP — phishing, defeated

```bash
python3 ~/demo/passkey_demo.py
```

> **You should see:** `legit login … ACCEPTED`, `phished login … REJECTED (origin mismatch)`. A passkey signs a challenge **bound to the site's origin**; on a lookalike domain the signature won't verify for the real site, and there is **no code to relay**. That's the WebAuthn/FIDO2 property — the Week-5 public-key trust model applied to login.

---

## Part D — Detect & fix (Fri): sessions, cookies, and the audit (~20 min)

![A session cookie's flags — and the attack each one stops](img/session-cookie.svg)

After login the server keeps you in with a **session cookie**. Its flags are its security:

```bash
curl -s -i 127.0.0.1:9000/login | grep -i set-cookie
```

> **You should see:** `Set-Cookie: sid=…; Secure; HttpOnly; SameSite=Strict`. `Secure` = HTTPS-only (no plaintext leak), `HttpOnly` = JavaScript can't read it (an XSS bug can't steal the session), `SameSite=Strict` = not sent cross-site (blocks CSRF). A cookie **missing** these is the finding.

**The auth-stack audit** — what a defender checks on an NMS/RESTCONF login, each one you just exercised:

| Check | Good | Bad |
|---|---|---|
| OAuth flow | authorization code **+ PKCE** | implicit / password grant, or no PKCE |
| Access token | short `exp`, correct `aud`, pinned alg (Week 6) | long-lived, no `aud` check, `alg:none` accepted |
| Service auth | **client-credentials**, scoped | a static shared password in a config file |
| Second factor | WebAuthn/passkey, or TOTP | SMS-only or none |
| Session cookie | `Secure; HttpOnly; SameSite` + rotate on login | any flag missing; same ID before/after login |

> **Write the finding** (reuse the shape): *where* → *what* (with the command) → *so what* → *fix + verify*. Example: "The NMS operator console issues its session cookie **without `HttpOnly`** (`curl -i /login` shows `Set-Cookie: sid=…; Path=/` only). **Impact:** any stored-XSS on the console lets an attacker read `document.cookie` and hijack an operator session — full management-plane access. **Fix:** add `Secure; HttpOnly; SameSite=Strict` and rotate the session ID on login. **Verify:** `curl -i /login` shows all three flags, and the pre-login ID differs from the post-login ID."

**Clean up:** `pkill -f mock_idp.py` stops the provider; `exit` destroys the container.

---

## What "good" looks like this week

You can walk the **authorization-code + PKCE** flow end to end and say what each token is for; you can show **why PKCE, single-use codes, and signature checks** each stop an attack; you can generate and verify a **TOTP** code and explain why a **passkey** resists the phishing TOTP can't; and you can read a **Set-Cookie** and name the attack each flag blocks. That's the delegated-identity literacy a security architect uses to design an SSO that a phisher can't walk through.
