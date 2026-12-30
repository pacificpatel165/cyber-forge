# Week 20 · Questions

> [!TIP]
> **Instant answers and a score:** open [`visual-lesson.html`](visual-lesson.html) in a browser or with VS Code **Live Preview**.

🟩 Basic → 🟦 Medium → 🟪 Advanced. Choose first, then open the key under that level.

## 🟩 Basic

**1. XSS runs attacker code in...**

- A) the victim's browser
- B) the database
- C) the router

**2. The main XSS fix is...**

- A) escaping output
- B) longer cookies
- C) a new port

**3. CSRF abuses...**

- A) cookies sent automatically
- B) weak Wi-Fi
- C) DNS

**4. SSRF makes which machine connect?**

- A) the server
- B) the victim's phone
- C) the DNS root

**5. A CSRF token is...**

- A) a secret the other site cannot read
- B) a password
- C) an IP address

**Say it aloud**

6. XSS in one line?
7. CSRF in one line?
8. SSRF in one line?

<details><summary>🟩 Show Basic answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | As the trusted site. | 2.4 |
| 2 | **A** | Text stays text. | 4.1 |
| 3 | **A** | The browser adds them. | 2.4 |
| 4 | **A** | Its network position is borrowed. | 2.4 |
| 5 | **A** | It proves the request came from your page. | 4.1 |

6. Input becomes script in another person's browser.
7. A forged request rides your logged-in browser.
8. The server is made to request something for the attacker.

</details>

## 🟦 Medium

**1. Stored XSS differs from reflected because it...**

- A) is saved and served to others
- B) needs no browser
- C) is harmless

**2. Can another site read your page's token?**

- A) No, the same-origin policy blocks reading
- B) Yes always
- C) Only on Fridays

**3. XSS and CSRF tokens:**

- A) XSS can read the token, so fix XSS too
- B) tokens stop XSS
- C) unrelated

**4. Weakest SSRF filter?**

- A) block the word localhost
- B) exact allow-list
- C) fixed names

**5. A state change should use...**

- A) POST or PATCH with protection
- B) GET
- C) a comment

**Say it aloud**

6. Escape on input or output?
7. Why does SameSite help?
8. Why allow names, not URLs?

<details><summary>🟦 Show Medium answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | One entry hits many users. | 2.4 |
| 2 | **A** | It can send but not read. | 4.1 |
| 3 | **A** | Script on your page sees the page. | 2.4 |
| 4 | **A** | Many spellings reach the same place. | 4.1 |
| 5 | **A** | GET should not change things. | 4.1 |

6. On output, for the context.
7. The cookie is not sent with cross-site posts.
8. Nothing is left to manipulate.

</details>

## 🟪 Advanced

**1. Why refuse redirects in a fetcher?**

- A) an allowed site could bounce you elsewhere
- B) they are slow
- C) they break TLS

**2. In a cloud, SSRF is serious because...**

- A) metadata services can give credentials
- B) DNS stops
- C) cookies expire

**3. CSP alone against XSS is...**

- A) a useful layer, not the fix
- B) complete
- C) useless

**4. A sign of SSRF probing in logs?**

- A) fetch targets pointing at internal addresses
- B) many logouts
- C) large images

**5. Which evidence shows where the server connected?**

- A) egress or proxy logs
- B) browser history
- C) keyboard log

**Say it aloud**

6. Does an API with bearer tokens need CSRF tokens?
7. How to design a safe webhook feature?
8. Where does segmentation help?

<details><summary>🟪 Show Advanced answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | The check must cover the final target. | 4.1 |
| 2 | **A** | The server is trusted there. | 2.4 |
| 3 | **A** | Still escape. | 4.1 |
| 4 | **A** | Outbound requests tell the story. | 4.4 |
| 5 | **A** | Record outbound traffic. | 4.8 |

6. If the browser does not attach the credential by itself, classic CSRF does not apply.
7. Allow-list, resolve and check addresses, no redirects, separate network, logs.
8. It limits what a fooled server can reach.

</details>

## 🎯 Security+ (SY0-801) map

| Objective | Topic |
|---|---|
| 2.4 | Vulnerabilities and attack surfaces |
| 4.1 | Hardening and mitigating controls |
| 4.4 | Alerting and monitoring |
| 4.8 | Data sources for investigation |
