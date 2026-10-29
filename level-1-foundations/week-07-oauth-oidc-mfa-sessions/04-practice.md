# Week 7 · OAuth2, OIDC, MFA and sessions — Practice

> One sitting, ~40 min. A from-memory drill against your mock provider, plus **one optional** guided set of web labs. Do the drill first; expand the model answers only after you've tried.

## Core drill — from memory, in the container (~30 min)

Start the box, run `bash /lab/setup.sh`, `cp -r /lab/demo ~/demo && cd ~/demo`, then `python3 mock_idp.py &`. Now, **without looking at the lab file**:

1. **Walk the flow.** Compute a PKCE `verifier`/`challenge`, hit `/authorize` to get a code, exchange it at `/token`, and decode both tokens. Say which token's `aud` is the **client** and which is the **API**.
2. **Prove PKCE + single-use.** Get a fresh code and redeem it with the **wrong** verifier — name the error. Then replay an **already-used** code — name the error.
3. **Service token.** Get a **client-credentials** token and decode it. Say in one line why it beats a static password in a config file.
4. **MFA.** Make a TOTP secret, generate a code, verify it with a ±1 window; then run `passkey_demo.py` and explain **why the phished login fails**.
5. **Sessions.** Read the `Set-Cookie` from `/login` and name the attack each flag blocks. Write the one-paragraph finding for a cookie **missing `HttpOnly`**.

> **Done when:** you walked auth-code+PKCE end to end, forced the PKCE and single-use failures, and can explain why a passkey resists the phishing TOTP can't.

<details><summary>Show model answers</summary>

**1.**
```bash
VERIFIER=$(openssl rand -base64 48 | tr -dc 'A-Za-z0-9' | cut -c1-48)
CHALLENGE=$(printf '%s' "$VERIFIER" | openssl dgst -binary -sha256 | openssl base64 -A | tr '+/' '-_' | tr -d '=')
CODE=$(curl -s -o /dev/null -w '%{redirect_url}' "127.0.0.1:9000/authorize?response_type=code&client_id=lab-client&redirect_uri=http://localhost/cb&scope=openid%20device:read&code_challenge=$CHALLENGE&code_challenge_method=S256" | sed -n 's/.*code=\([^&]*\).*/\1/p')
curl -s -X POST 127.0.0.1:9000/token -d grant_type=authorization_code -d code=$CODE -d code_verifier=$VERIFIER -d redirect_uri=http://localhost/cb -d client_id=lab-client > t.json
python3 ~/demo/jwtdecode.py "$(python3 -c "import json;print(json.load(open('t.json'))['id_token'])")"
python3 ~/demo/jwtdecode.py "$(python3 -c "import json;print(json.load(open('t.json'))['access_token'])")"
```
id_token `aud = lab-client` (for the **client**); access_token `aud = device-api` (for the **API**).

**2.**
```bash
CODE2=$(curl -s -o /dev/null -w '%{redirect_url}' "127.0.0.1:9000/authorize?response_type=code&client_id=lab-client&redirect_uri=http://localhost/cb&scope=openid&code_challenge=$CHALLENGE&code_challenge_method=S256" | sed -n 's/.*code=\([^&]*\).*/\1/p')
curl -s -X POST 127.0.0.1:9000/token -d grant_type=authorization_code -d code=$CODE2 -d code_verifier=WRONG -d redirect_uri=http://localhost/cb   # invalid_grant: PKCE mismatch
curl -s -X POST 127.0.0.1:9000/token -d grant_type=authorization_code -d code=$CODE  -d code_verifier=$VERIFIER -d redirect_uri=http://localhost/cb  # invalid_grant: already-used code
```

**3.**
```bash
curl -s -X POST 127.0.0.1:9000/token -d grant_type=client_credentials -d client_id=nms-service -d scope=device:read > s.json
python3 ~/demo/jwtdecode.py "$(python3 -c "import json;print(json.load(open('s.json'))['access_token'])")"
```
It's short-lived, scoped (`device:read`), and identifies the service (`sub=nms-service`) — unlike a static password it expires fast, carries least privilege, and rotates automatically.

**4.**
```bash
SECRET=$(head -c20 /dev/urandom | base32 | tr -d '=')
oathtool --totp -b "$SECRET" -w 1 "$(oathtool --totp -b "$SECRET")" && echo ACCEPTED
python3 ~/demo/passkey_demo.py
```
The phished login fails because the passkey signs the challenge **bound to the browser's origin**; on the lookalike domain the signature won't verify for the real site — there's no code to relay.

**5.**
```bash
curl -s -i 127.0.0.1:9000/login | grep -i set-cookie   # Secure; HttpOnly; SameSite=Strict
```
`Secure` → no plaintext leak; `HttpOnly` → XSS can't read it; `SameSite` → blocks CSRF.

**Model finding (missing `HttpOnly`):**
> **Session cookie missing `HttpOnly` (Severity: High).** `GET /login` returns `Set-Cookie: sid=…; Path=/` with no `HttpOnly` (`curl -i /login`). **Impact:** any stored-XSS on the console reads `document.cookie` and hijacks an operator session — full management-plane access. **Fix:** set `Secure; HttpOnly; SameSite=Strict` and rotate the session ID on login. **Verify:** `curl -i /login` shows all three flags; the pre-login ID differs from the post-login ID.

</details>

## Optional guided labs (later, not required)

Free, legal: **PortSwigger Web Security Academy** has excellent **OAuth**, **JWT**, and **authentication** labs; **TryHackMe** has OAuth/OIDC rooms. Keep experimenting against your own `mock_idp.py`.

**Rules of engagement:** run these flows only against the mock provider or a lab you own. Never test OAuth, MFA, or session handling against a real IdP, your company SSO, or anyone's account — that's unauthorised access, not practice.
