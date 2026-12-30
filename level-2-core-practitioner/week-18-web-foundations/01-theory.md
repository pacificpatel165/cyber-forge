# Week 18 · HTTP, cookies and sessions

> 🚪 **Start here:** open [`visual-lesson.html`](visual-lesson.html) in a browser, or in VS Code with Microsoft's **Live Preview**. GitHub shows HTML as source, so use the animations below there. Every command with its flags: [`06-commands.md`](06-commands.md).

**🎬 1. One exchange**

![One exchange](img/scene-1.gif)

**🎬 2. The ticket**

![The ticket](img/scene-2.gif)

**🎬 3. Guard the ticket**

![Guard the ticket](img/scene-3.gif)

## Abbreviations

| Short | Full name | In one line |
|---|---|---|
| HTTP | HyperText Transfer Protocol | Request and response. |
| HTTPS | HTTP Secure | HTTP inside TLS. |
| TLS | Transport Layer Security | Encryption for the session. |
| HTML | HyperText Markup Language | Page structure. |
| URL | Uniform Resource Locator | Web address. |
| CSP | Content Security Policy | Browser rules for a page. |
| OWASP | Open Worldwide Application Security Project | Community behind Top 10 and Juice Shop. |


## Basic: one exchange
```
GET /echo?x=1 HTTP/1.1          ← method, path, query
Host: 127.0.0.1:8018            ← headers
                                
HTTP/1.1 200 OK                 ← status
content-type: application/json
{"method":"GET", ...}           ← body
```
| Status | Meaning |
|---|---|
| 200 / 201 | OK / created |
| 301 / 302 | Go elsewhere |
| 400 / 401 / 403 / 404 | Bad request / who are you / not allowed / not found |
| 429 | Too many requests |
| 500 | The server failed |

## Medium: the ticket
![Session flow](img/session-flow.svg)

| Flag | Stops |
|---|---|
| `HttpOnly` | Scripts reading the cookie |
| `Secure` | Sending it over plain HTTP |
| `SameSite` | Other sites making the browser use it |
| `Max-Age` | A stolen cookie living for ever |

## Advanced: the browser's rules
- **Origin** = scheme + host + port. A page may *send* to another origin but not *read* the answer (same-origin policy).
- **Security headers** ask the browser to refuse risky things. They are a second layer, not a repair.
- **Your terrain:** RESTCONF is HTTP, so the same methods, status codes and authentication questions apply.
