# Week 7 · OAuth2, OIDC, MFA and sessions — my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections are below the line. -->

## My capture

### What I learned (in my own words)


### OAuth2 vs OIDC, in one line each


### The three tokens (who holds each, what it's for)
- access_token —
- refresh_token —
- id_token —


### PKCE in one sentence (what it stops)


### Why a passkey beats TOTP against phishing


### What broke / gotchas (mine)


### Follow-ups / questions for next week (access control: RBAC/ABAC/NACM)


---

# Glossary — abbreviations & keywords

Quick lookup for every term this week throws at you. (Token building blocks - JWT, HMAC, RS256, base64url - are in the Week 6 glossary.)

| Term | Meaning |
|---|---|
| **OAuth2** | delegated **authorization** - an app gets a scoped token to act for you, not your password |
| **OIDC** (OpenID Connect) | an **authentication** layer on top of OAuth2; adds the id_token (who you are) |
| **IdP** (Identity Provider) | the authorization server that authenticates users + issues tokens (Okta, Entra ID, Keycloak) |
| **The 4 roles** | **resource owner** (you) / **client** (the app) / **authorization server** (the IdP) / **resource server** (the API) |
| **Grant type** | how a client gets a token: `authorization_code`, `client_credentials`, `device_code`, `refresh_token` |
| **Authorization code** | a short, one-time code the client exchanges for tokens |
| **PKCE** (Proof Key for Code Exchange) | binds the code to the client: `code_challenge = SHA256(code_verifier)` |
| **code_verifier / code_challenge** | the PKCE secret, and the hash of it sent up front |
| **client_credentials** | the machine-to-machine grant (a service authenticates as *itself*) - the NMS<->service case |
| **access_token** | short-lived bearer token **for the API** (resource server) |
| **refresh_token** | long-lived, revocable token used to get new access tokens |
| **id_token** | an OIDC **JWT for the client** that identifies the user |
| **Scope** | what a token is allowed to do (`openid`, `email`, `device:read`) |
| **Bearer token** | a token where possession = access ("the bearer may use it") |
| **JWKS** (JSON Web Key Set) | the endpoint publishing public keys used to verify tokens |
| **Discovery** (`/.well-known/openid-configuration`) | the IdP's machine-readable self-description |
| **userinfo** | the OIDC endpoint returning user claims for a valid access token |
| **`state`** | a random value tying the auth response to the user's session - blocks **CSRF on the callback** |
| **`nonce`** | a value binding an id_token to one auth request - replay protection |
| **MFA** (Multi-Factor Authentication) | require factors from >=2 categories: **know / have / are** |
| **TOTP** (Time-based One-Time Password, RFC 6238) | a 6-digit code from `shared secret + current time` |
| **HOTP** (HMAC-based One-Time Password) | the counter-based variant of the same algorithm |
| **WebAuthn / FIDO2** | the web standard for passkeys - origin-bound public-key login |
| **Passkey** | an asymmetric credential (private key on the device, public key at the site) - **phishing-resistant** |
| **Phishing-resistant** | login that can't be relayed because the signature is bound to the real **origin** |
| **MFA fatigue / bombing** | spamming push prompts until the user taps "approve" |
| **SSO** (Single Sign-On) | log in once, use many apps |
| **SAML** | the older XML-based SSO standard (OIDC is the JSON/REST successor) |
| **ROPC** | Resource Owner Password Credentials - the **deprecated** "password" grant |
| **Session** | the logged-in state the server keeps for you (usually a cookie) |
| **Secure / HttpOnly / SameSite** | the three session-cookie flags: HTTPS-only / no-JS-read / no-cross-site |
| **CSRF** (Cross-Site Request Forgery) | tricking your browser into using your session on another site - `SameSite` blocks it |
| **XSS** (Cross-Site Scripting) | injected JavaScript - `HttpOnly` stops it reading the cookie |
| **Session fixation** | planting a known session ID *before* login - fix: **rotate the ID on login** |
| **Session hijacking** | stealing the session cookie/token to ride the session |
| **NACM** | NETCONF Access Control Model - next week's authorization topic |

# Reference

## 1. Setup + start the mock provider

```bash
bash start-lab.sh
bash /lab/setup.sh                       # curl, openssl, oathtool, python3+pyjwt
cp -r /lab/demo ~/demo && cd ~/demo
python3 mock_idp.py &                     # mock OIDC provider on 127.0.0.1:9000
curl -s 127.0.0.1:9000/.well-known/openid-configuration
```

## 2. Auth-code + PKCE flow (run top to bottom in one shell)

```bash
VERIFIER=$(openssl rand -base64 48 | tr -dc 'A-Za-z0-9' | cut -c1-48)
CHALLENGE=$(printf '%s' "$VERIFIER" | openssl dgst -binary -sha256 | openssl base64 -A | tr '+/' '-_' | tr -d '=')
CODE=$(curl -s -o /dev/null -w '%{redirect_url}' \
  "127.0.0.1:9000/authorize?response_type=code&client_id=lab-client&redirect_uri=http://localhost/cb&scope=openid%20device:read&code_challenge=$CHALLENGE&code_challenge_method=S256" \
  | sed -n 's/.*code=\([^&]*\).*/\1/p')
curl -s -X POST 127.0.0.1:9000/token -d grant_type=authorization_code -d code=$CODE \
  -d code_verifier=$VERIFIER -d redirect_uri=http://localhost/cb -d client_id=lab-client > tokens.json
python3 ~/demo/jwtdecode.py "$(python3 -c "import json;print(json.load(open('tokens.json'))['id_token'])")"
AT=$(python3 -c "import json;print(json.load(open('tokens.json'))['access_token'])")
curl -s -H "Authorization: Bearer $AT" 127.0.0.1:9000/userinfo
# machine-to-machine:
curl -s -X POST 127.0.0.1:9000/token -d grant_type=client_credentials -d client_id=nms-service -d scope=device:read
```

## 3. TOTP / HOTP (MFA)

```bash
SECRET=$(head -c20 /dev/urandom | base32 | tr -d '=')
oathtool --totp -b "$SECRET"                        # current code
oathtool --totp -b "$SECRET" -w 1 "$CODE" && echo OK # verify ±1 step (exit 0 = match)
oathtool --hotp -b "$SECRET" -c 1                   # counter-based
python3 ~/demo/passkey_demo.py                      # why a passkey resists phishing
```

## 4. Session cookie

```bash
curl -s -i 127.0.0.1:9000/login | grep -i set-cookie   # Secure; HttpOnly; SameSite=Strict
```

## 5. Gotchas

| Symptom | Cause | Fix |
|---|---|---|
| `/token` -> `invalid_grant: PKCE … does not match` | wrong/missing `code_verifier` | send the exact verifier whose SHA256 made the challenge |
| `/token` -> `invalid_grant: already-used code` | codes are single-use | get a fresh code from `/authorize` for each exchange |
| `%{redirect_url}` is empty | curl followed the redirect, or no `-w` | don't use `-L`; capture with `-o /dev/null -w '%{redirect_url}'` |
| `/userinfo` -> `invalid_token` | tampered/expired token, or wrong `aud` | present the real access_token (aud=device-api), unexpired |
| `mock_idp.py` won't start: address in use | an old copy is running | `pkill -f mock_idp.py` then restart |

## 6. Tie-in + where this goes

- **NETCONF/NMS:** operators SSO via OIDC auth-code+PKCE + phishing-resistant MFA; services use client-credentials with short scoped tokens; console sessions use Secure+HttpOnly+SameSite cookies rotated on login.
- **Next week (access control):** RBAC vs ABAC and **NETCONF NACM** — what an authenticated identity is actually *allowed* to do (authorization, the step after this week's authentication).
- **Detection (Level 3):** impossible travel, MFA bombing, token/session reuse from two IPs — Elastic rules on login/token telemetry.
