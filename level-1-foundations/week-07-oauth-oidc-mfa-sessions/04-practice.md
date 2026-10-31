# Week 7 · OAuth2, OIDC, MFA and sessions — Practice

> One sitting, ~40 min. A from-memory drill against your mock provider, plus **one optional** guided set of web labs. Do the drill first; expand the model answers only after you've tried.

## Core drill — from memory, in the container (~30 min)

Start the box, run `bash /lab/setup.sh`, `cp -r /lab/demo ~/demo && cd ~/demo`, then `python3 mock_idp.py &`. Now, **without looking at the lab file**:

> **Keep the roles straight (same as the lab):** you are always the **client** (`curl`). Each task just calls a different **server role** — the **Authorization Server** (`/authorize`, `/token`) or the **Resource Server / API** (`/userinfo`, `/login`). Each task below names the role it exercises.

1. **Walk the flow.** *(Client → Authorization Server → Resource Server.)* Compute a PKCE `verifier`/`challenge`, hit `/authorize` to get a code, exchange it at `/token`, and decode both tokens. Say which token's `aud` is the **client** and which is the **API**.
2. **Prove PKCE + single-use.** *(Client → Authorization Server, `/token`.)* Get a fresh code and redeem it with the **wrong** verifier — name the error and say *why* it fails. Then replay an **already-used** code — name the error.
3. **Service token.** *(Client-as-service → Authorization Server, `/token`.)* Get a **client-credentials** token and decode it. Say in one line why it beats a static password in a config file, and why it has **no** id_token or refresh_token.
4. **MFA.** *(Client-side factor check.)* Make a TOTP secret, generate a code, verify it with a ±1 window; then run `passkey_demo.py` and explain **why the phished login fails**.
5. **Sessions.** *(Resource Server, `/login`.)* Read the `Set-Cookie` from `/login` and name the attack each flag blocks. Write the one-paragraph finding for a cookie **missing `HttpOnly`**.

> **Done when:** you walked auth-code+PKCE end to end, forced the PKCE and single-use failures, and can explain why a passkey resists the phishing TOTP can't.

<details><summary>Show model answers</summary>

### 1 · Walk the flow — Client → Authorization Server → Resource Server

```bash
VERIFIER=$(openssl rand -base64 48 | tr -dc 'A-Za-z0-9' | cut -c1-48)
CHALLENGE=$(printf '%s' "$VERIFIER" | openssl dgst -binary -sha256 | openssl base64 -A | tr '+/' '-_' | tr -d '=')
# (client -> AuthZ /authorize) get a one-time code, bound to SHA256(verifier)
CODE=$(curl -s -o /dev/null -w '%{redirect_url}' "127.0.0.1:9000/authorize?response_type=code&client_id=lab-client&redirect_uri=http://localhost/cb&scope=openid%20device:read&code_challenge=$CHALLENGE&code_challenge_method=S256" | sed -n 's/.*code=\([^&]*\).*/\1/p')
# (client -> AuthZ /token) swap code + the ORIGINAL secret verifier for tokens
curl -s -X POST 127.0.0.1:9000/token -d grant_type=authorization_code -d code=$CODE -d code_verifier=$VERIFIER -d redirect_uri=http://localhost/cb -d client_id=lab-client > t.json
# (client, local) decode — no server needed, a JWT is just base64url
python3 ~/demo/jwtdecode.py "$(python3 -c "import json;print(json.load(open('t.json'))['id_token'])")"
python3 ~/demo/jwtdecode.py "$(python3 -c "import json;print(json.load(open('t.json'))['access_token'])")"
```

**What you should see, and why:** `t.json` holds three tokens. The **id_token**'s `aud = lab-client` — it is *for the client*, proof of **who** logged in, so the client reads it and never forwards it. The **access_token**'s `aud = device-api` — it is *for the API*, the key to **what** you may do, so it travels to the Resource Server in task-4 style. The two audiences are the whole point: the API can trust the access_token without ever seeing your identity, and the client can confirm your identity without holding an API credential.

### 2 · Prove PKCE + single-use — Client → Authorization Server (`/token`)

```bash
WRONG=$(openssl rand -base64 48 | tr -dc 'A-Za-z0-9' | cut -c1-48)    # a DIFFERENT secret from $VERIFIER
# (a) fresh code bound to the REAL $CHALLENGE, redeemed with the WRONG verifier
CODE2=$(curl -s -o /dev/null -w '%{redirect_url}' "127.0.0.1:9000/authorize?response_type=code&client_id=lab-client&redirect_uri=http://localhost/cb&scope=openid&code_challenge=$CHALLENGE&code_challenge_method=S256" | sed -n 's/.*code=\([^&]*\).*/\1/p')
curl -s -X POST 127.0.0.1:9000/token -d grant_type=authorization_code -d code=$CODE2 -d code_verifier=$WRONG    -d redirect_uri=http://localhost/cb -d client_id=lab-client; echo   # invalid_grant: PKCE mismatch
# (b) replay $CODE from task 1 — already spent at /token there
curl -s -X POST 127.0.0.1:9000/token -d grant_type=authorization_code -d code=$CODE  -d code_verifier=$VERIFIER -d redirect_uri=http://localhost/cb -d client_id=lab-client; echo   # invalid_grant: already-used code
```

**What you should see, and why:**
- **(a)** `invalid_grant … PKCE code_verifier does not match code_challenge`. `/authorize` stored `code_challenge = SHA256($VERIFIER)` against `$CODE2`. At `/token` the server computes `SHA256($WRONG)` and compares — the hashes differ, so it refuses. Because the real verifier **never left the client** (only its hash did), an attacker who steals the `code` from the redirect URL cannot complete the exchange. That is exactly the protection PKCE adds.
- **(b)** `invalid_grant … unknown or already-used code`. The server deleted `$CODE` the moment task 1 redeemed it, so it no longer exists. One code, one use — replay is dead on arrival.

### 3 · Service token — Client-as-service → Authorization Server (`/token`)

```bash
curl -s -X POST 127.0.0.1:9000/token -d grant_type=client_credentials -d client_id=nms-service -d scope=device:read > s.json
python3 ~/demo/jwtdecode.py "$(python3 -c "import json;print(json.load(open('s.json'))['access_token'])")"
```

**What you should see, and why:** one access_token with `sub = nms-service`, `aud = device-api`, `scope = device:read`, and a short `exp` — and **no id_token, no refresh_token**. No id_token because there is no human to identify; no refresh_token because a service just re-authenticates with its own credential when it needs a fresh token. It beats a static config password on three counts: it **expires fast** (a leak's blast radius is minutes, not forever), it is **scoped** (least privilege — `device:read` only), and it is **attributable** (`sub` names the caller in the audit log).

### 4 · MFA — client-side factor check, then origin binding

```bash
SECRET=$(head -c20 /dev/urandom | base32 | tr -d '=')
oathtool --totp -b "$SECRET" -w 1 "$(oathtool --totp -b "$SECRET")" && echo ACCEPTED
oathtool --totp -b "$SECRET" -w 1 "000000" && echo ACCEPTED || echo "REJECTED (wrong code)"
python3 ~/demo/passkey_demo.py
```

**What you should see, and why:** the current code is `ACCEPTED`, `000000` is `REJECTED`. `oathtool` derives the code from `HMAC(secret, current-30s-window)`; `-w 1` tells the verifier to accept the code from the window before/after too, covering clock skew. Then `passkey_demo.py` prints `legit … ACCEPTED` and `phished … REJECTED (origin mismatch)`. The difference is everything: a TOTP code is **typed in**, so a real-time phishing proxy can relay it to the real site; a passkey **signs a challenge bound to the site's origin**, so on a lookalike domain the signature won't verify for the real site — and there is no code to relay. That is the WebAuthn/FIDO2 property, the Week-5 public-key trust model turned into a login.

### 5 · Sessions — Resource Server (`/login`)

```bash
curl -s -i 127.0.0.1:9000/login | grep -i set-cookie   # Secure; HttpOnly; SameSite=Strict
```

**What you should see, and why:** `Set-Cookie: sid=…; Max-Age=900; Path=/; Secure; HttpOnly; SameSite=Strict`. Each flag stops a specific attack:
- **`Secure`** — the cookie is sent only over HTTPS, so it can't leak over a plain-HTTP or SSL-stripped connection.
- **`HttpOnly`** — JavaScript can't read `document.cookie`, so a stored-XSS payload can't steal the session.
- **`SameSite=Strict`** — the browser won't attach the cookie to cross-site requests, which blocks CSRF.
- (and rotating the session ID *on login* blocks **session fixation** — an attacker-planted ID stops being valid the moment you authenticate.)

**Model finding (missing `HttpOnly`):**
> **Session cookie missing `HttpOnly` (Severity: High).** `GET /login` returns `Set-Cookie: sid=…; Path=/` with no `HttpOnly` (`curl -i /login`). **Impact:** any stored-XSS on the console reads `document.cookie` and hijacks an operator session — full management-plane access. **Fix:** set `Secure; HttpOnly; SameSite=Strict` and rotate the session ID on login. **Verify:** `curl -i /login` shows all three flags; the pre-login ID differs from the post-login ID.

</details>

## Optional guided labs (later, not required)

Free, legal: **PortSwigger Web Security Academy** has excellent **OAuth**, **JWT**, and **authentication** labs; **TryHackMe** has OAuth/OIDC rooms. Keep experimenting against your own `mock_idp.py`.

**Rules of engagement:** run these flows only against the mock provider or a lab you own. Never test OAuth, MFA, or session handling against a real IdP, your company SSO, or anyone's account — that's unauthorised access, not practice.
