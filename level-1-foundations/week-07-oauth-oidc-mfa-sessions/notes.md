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
