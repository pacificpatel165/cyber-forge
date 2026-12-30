# Week 18 · Questions

> [!TIP]
> **Instant answers and a score:** open [`visual-lesson.html`](visual-lesson.html) in a browser or with VS Code **Live Preview**.

🟩 Basic → 🟦 Medium → 🟪 Advanced. Choose first, then open the key under that level.

## 🟩 Basic

**1. HTTP on its own is...**

- A) stateless
- B) encrypted
- C) a database

**2. Status 401 means...**

- A) not authenticated
- B) success
- C) server crash

**3. A session cookie is...**

- A) a ticket that stands for your login
- B) a virus
- C) your password

**4. HttpOnly stops...**

- A) scripts reading the cookie
- B) HTTPS
- C) logout

**5. Which data can a client change?**

- A) all of the request
- B) only the path
- C) nothing

**Say it aloud**

6. What are the parts of a request?
7. Why cookies?
8. GET against POST?

<details><summary>🟩 Show Basic answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | Each request stands alone. | 2.4 |
| 2 | **A** | Prove who you are. | 4.8 |
| 3 | **A** | It is sent instead of the password. | 2.4 |
| 4 | **A** | The browser hides it from page code. | 4.1 |
| 5 | **A** | Treat it all as untrusted. | 2.4 |

6. Method, path, headers and an optional body.
7. HTTP forgets; the cookie carries identity.
8. GET reads; POST sends data that may change something.

</details>

## 🟦 Medium

**1. Secure flag means...**

- A) sent only over HTTPS
- B) encrypted on disk
- C) signed

**2. A good session id is...**

- A) long and random
- B) the user number
- C) the user name

**3. 403 differs from 401 because 403 means...**

- A) you are known but not allowed
- B) you are unknown
- C) page moved

**4. Logout should...**

- A) end the session on the server
- B) only hide the button
- C) change the port

**5. Why run the lab on 127.0.0.1?**

- A) others cannot reach the weak app
- B) it is faster
- C) cookies need it

**Say it aloud**

6. Authentication against authorization?
7. What does SameSite do?
8. Why not put secrets in a URL?

<details><summary>🟦 Show Medium answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | No cleartext travel. | 4.1 |
| 2 | **A** | It must not be guessable. | 4.1 |
| 3 | **A** | Authorization against authentication. | 4.8 |
| 4 | **A** | A copied cookie would still work otherwise. | 4.1 |
| 5 | **A** | It limits who can attack it. | 4.1 |

6. Who you are, then what you may do.
7. Controls whether the cookie goes with requests started by other sites.
8. URLs end up in history and logs.

</details>

## 🟪 Advanced

**1. A Content-Security-Policy is...**

- A) an extra browser-enforced limit
- B) a replacement for escaping
- C) a firewall

**2. A stolen cookie with HttpOnly set...**

- A) still works if stolen another way
- B) is useless
- C) expires at once

**3. Which log helps spot a stolen session?**

- A) same session from two distant addresses
- B) CPU temperature
- C) font list

**4. A proxy such as Burp lets a tester...**

- A) read and change requests
- B) break TLS anywhere
- C) skip login

**5. Client-side validation is...**

- A) helpful but not a security control
- B) enough
- C) encryption

**Say it aloud**

6. Cookie sessions against tokens?
7. What would you log for a login?
8. How does this meet your RESTCONF work?

<details><summary>🟪 Show Advanced answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | Defence in depth. | 4.1 |
| 2 | **A** | The flag limits one theft route. | 2.4 |
| 3 | **A** | Look for impossible use. | 4.4 |
| 4 | **A** | It sits between own browser and server. | 4.8 |
| 5 | **A** | The server must check again. | 4.1 |

6. Sessions are looked up on the server and easy to revoke; signed tokens are checked without lookup and harder to revoke.
7. Time, user, source, result, and never the password.
8. RESTCONF is HTTP: the same methods, status codes and authentication concerns.

</details>

## 🎯 Security+ (SY0-801) map

| Objective | Topic |
|---|---|
| 2.4 | Vulnerabilities and attack surfaces |
| 4.1 | Hardening and mitigating controls |
| 4.4 | Alerting and monitoring |
| 4.8 | Data sources for investigation |
