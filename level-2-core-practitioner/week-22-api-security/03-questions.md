# Week 22 · Questions

> [!TIP]
> **Instant answers and a score:** open [`visual-lesson.html`](visual-lesson.html) in a browser or with VS Code **Live Preview**.

🟩 Basic → 🟦 Medium → 🟪 Advanced. Choose first, then open the key under that level.

## 🟩 Basic

**1. BOLA means...**

- A) access to another user's object
- B) a broken password
- C) a slow API

**2. IDOR is closely related to...**

- A) BOLA
- B) DNS
- C) ARP

**3. Status 429 means...**

- A) too many requests
- B) not found
- C) created

**4. Returning a password hash to the client is...**

- A) excessive data exposure
- B) normal
- C) encryption

**5. Every request should be...**

- A) authorized on the server
- B) trusted after login
- C) cached

**Say it aloud**

6. Authentication against authorization?
7. What is an object id?
8. Why limit rates?

<details><summary>🟩 Show Basic answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | The object check is missing. | 2.4 |
| 2 | **A** | Insecure Direct Object Reference. | 2.4 |
| 3 | **A** | Rate limit. | 4.1 |
| 4 | **A** | Send only what is needed. | 2.4 |
| 5 | **A** | Check each time. | 4.1 |

6. Identity, then permission.
7. The number or name that selects one record.
8. To slow guessing and protect capacity.

</details>

## 🟦 Medium

**1. Mass assignment is...**

- A) accepting fields the user should not set
- B) assigning many users
- C) a kind of DNS

**2. Do random ids fix BOLA?**

- A) No, they only make guessing harder
- B) Yes
- C) Only with HTTPS

**3. Why answer 404 for others' objects?**

- A) not to confirm they exist
- B) to be rude
- C) for speed

**4. Rate limit only by address is weak because...**

- A) attackers can use many addresses
- B) it costs money
- C) JSON forbids it

**5. A sign of BOLA probing?**

- A) one user requesting many sequential ids
- B) one login
- C) a health check

**Say it aloud**

6. How do you test for BOLA?
7. Why response models?
8. Why tests for authorization?

<details><summary>🟦 Show Medium answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | Bind only listed fields. | 2.4 |
| 2 | **A** | Ids leak. Check ownership. | 4.1 |
| 3 | **A** | Less information to the prober. | 4.1 |
| 4 | **A** | Limit per account too. | 4.1 |
| 5 | **A** | Watch the pattern. | 4.4 |

6. Two users; use one user's token on the other's object ids.
7. So new internal fields do not leak by accident.
8. A later change can remove a check silently.

</details>

## 🟪 Advanced

**1. GraphQL adds which concern?**

- A) one request can ask for deeply nested or many objects
- B) no authentication possible
- C) no JSON

**2. Function level authorization covers...**

- A) whether a role may call an admin route
- B) field colours
- C) TLS

**3. An old v1 route left running is...**

- A) unmanaged attack surface
- B) a backup
- C) harmless

**4. Where to enforce ownership?**

- A) in server code close to the data
- B) in the mobile app
- C) in CSS

**5. Useful audit record for an API?**

- A) caller, object, action, result, time
- B) only errors
- C) full passwords

**Say it aloud**

6. Design authorization for 50 routes.
7. Where does a gateway help?
8. Your RESTCONF angle?

<details><summary>🟪 Show Advanced answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | Limit depth and check each object. | 2.4 |
| 2 | **A** | Separate from object checks. | 4.1 |
| 3 | **A** | Keep an inventory. | 2.4 |
| 4 | **A** | Clients cannot be trusted. | 4.1 |
| 5 | **A** | Enough to reconstruct misuse. | 4.8 |

6. One central policy, deny by default, object checks in data access, tests per route.
7. Authentication, limits and logs. It rarely knows who owns an object.
8. NACM rules per path and operation are object and function level authorization for configuration data.

</details>

## 🎯 Security+ (SY0-801) map

| Objective | Topic |
|---|---|
| 2.4 | Vulnerabilities and attack surfaces |
| 4.1 | Hardening and mitigating controls |
| 4.4 | Alerting and monitoring |
| 4.8 | Data sources for investigation |
