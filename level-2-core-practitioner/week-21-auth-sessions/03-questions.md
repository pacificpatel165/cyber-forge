# Week 21 · Questions

> [!TIP]
> **Instant answers and a score:** open [`visual-lesson.html`](visual-lesson.html) in a browser or with VS Code **Live Preview**.

🟩 Basic → 🟦 Medium → 🟪 Advanced. Choose first, then open the key under that level.

## 🟩 Basic

**1. A JWT's claims are...**

- A) readable by anyone
- B) encrypted
- C) secret

**2. The signature proves...**

- A) the token was not altered
- B) the user is online
- C) the password

**3. exp means...**

- A) expiry time
- B) export
- C) exponent

**4. Session fixation reuses...**

- A) an id known before login
- B) a password hash
- C) a port

**5. After login the server should...**

- A) issue a new session id
- B) keep the old id
- C) email the id

**Say it aloud**

6. Name the three JWT parts.
7. Signed or encrypted?
8. What is fixation?

<details><summary>🟩 Show Basic answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | Only encoded. | 2.4 |
| 2 | **A** | Integrity and origin. | 4.1 |
| 3 | **A** | After it, reject. | 4.1 |
| 4 | **A** | The attacker chose it. | 2.4 |
| 5 | **A** | Renew on privilege change. | 4.1 |

6. Header, claims, signature.
7. Usually signed: readable, not changeable.
8. Forcing a known session id before login.

</details>

## 🟦 Medium

**1. Who should choose the algorithm?**

- A) the server's code
- B) the token header
- C) the user

**2. A weak HMAC secret...**

- A) can be guessed offline
- B) only slows login
- C) is fine

**3. Revoking a signed token early needs...**

- A) extra server state or short life
- B) nothing
- C) a new browser

**4. The aud claim stops...**

- A) a token for one service being used on another
- B) replay of passwords
- C) XSS

**5. Which event deserves an alert?**

- A) many failures then a success
- B) one logout
- C) a page view

**Say it aloud**

6. What must a verifier check?
7. Why short lifetimes?
8. Why the same message for bad user and bad password?

<details><summary>🟦 Show Medium answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | Never trust the token to say how to check it. | 4.1 |
| 2 | **A** | HMAC: Hash-based Message Authentication Code. | 2.4 |
| 3 | **A** | It verifies on its own. | 4.1 |
| 4 | **A** | Check the audience. | 4.1 |
| 5 | **A** | Possible guessing. | 4.4 |

6. Signature, allowed algorithm, expiry, issuer, audience.
7. Less time to abuse a stolen token.
8. So accounts cannot be listed.

</details>

## 🟪 Advanced

**1. RS256 against HS256?**

- A) RS256 verifiers cannot sign
- B) RS256 is unsigned
- C) no difference

**2. Where should a browser keep a session?**

- A) an HttpOnly Secure cookie
- B) the URL
- C) a page variable shared with scripts

**3. A token in server logs is...**

- A) a credential leak
- B) harmless
- C) useful backup

**4. Password reset links should be...**

- A) single use and short lived
- B) permanent
- C) guessable

**5. Best investigation data for account takeover?**

- A) sign-in records with source and device
- B) fan speed
- C) screen size

**Say it aloud**

6. Design logout for tokens.
7. Where do secrets live?
8. Link to NACM?

<details><summary>🟪 Show Advanced answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | Private key signs, public key checks. | 4.1 |
| 2 | **A** | Out of script reach. | 4.1 |
| 3 | **A** | Do not log tokens. | 4.8 |
| 4 | **A** | They act as credentials. | 4.1 |
| 5 | **A** | Who, when, from where. | 4.8 |

6. Short access token, revocable refresh token, deny list for urgent cases.
7. A secret store or protected environment, never in the repository.
8. Authentication names the user; NACM (NETCONF Access Control Model) then decides what data that user may touch.

</details>

## 🎯 Security+ (SY0-801) map

| Objective | Topic |
|---|---|
| 2.4 | Vulnerabilities and attack surfaces |
| 4.1 | Hardening and mitigating controls |
| 4.4 | Alerting and monitoring |
| 4.8 | Data sources for investigation |
