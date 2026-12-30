# Week 21 · Authentication and session flaws

> 🚪 **Start here:** open [`visual-lesson.html`](visual-lesson.html) in a browser, or in VS Code with Microsoft's **Live Preview**. GitHub shows HTML as source, so use the animations below there. Every command with its flags: [`06-commands.md`](06-commands.md).

**🎬 1. Inside a token**

![Inside a token](img/scene-1.gif)

**🎬 2. The unchecked pass**

![The unchecked pass](img/scene-2.gif)

**🎬 3. The planted ticket**

![The planted ticket](img/scene-3.gif)

## Abbreviations

| Short | Full name | In one line |
|---|---|---|
| JWT | JSON Web Token | Signed set of claims. |
| HMAC | Hash-based Message Authentication Code | Signature with a shared key. |
| HS256 | HMAC with SHA-256 | Shared secret signing. |
| RS256 | RSA signature with SHA-256 | Private signs, public checks. |
| MFA | Multi-Factor Authentication | Two kinds of proof. |
| NACM | NETCONF Access Control Model | Permissions on device data. |


## Basic: signed is not secret
![Checks](img/jwt-checks.svg)

## Medium: how logins fail
| Flaw | Effect | Fix |
|---|---|---|
| Signature not verified | Anyone is admin | Verify, fix the algorithm |
| Weak secret | Key guessed offline | 32 random bytes or a key pair |
| No expiry | Stolen token works for ever | Short `exp` |
| Same session id after login | Fixation | New id |
| Logout only in the browser | Copy still works | Delete on the server |
| Unlimited tries | Guessing | Rate limit and alert |

## Advanced: sessions or tokens
| | Server session | Signed token |
|---|---|---|
| Lookup per request | Yes | No |
| Revoke early | Easy | Needs extra state |
| Contents visible to client | No | Yes |
