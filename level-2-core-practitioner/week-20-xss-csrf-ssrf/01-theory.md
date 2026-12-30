# Week 20 · XSS, CSRF and SSRF

> 🚪 **Start here:** open [`visual-lesson.html`](visual-lesson.html) in a browser, or in VS Code with Microsoft's **Live Preview**. GitHub shows HTML as source, so use the animations below there. Every command with its flags: [`06-commands.md`](06-commands.md).

**🎬 1. XSS**

![XSS](img/scene-1.gif)

**🎬 2. CSRF**

![CSRF](img/scene-2.gif)

**🎬 3. SSRF**

![SSRF](img/scene-3.gif)

## Abbreviations

| Short | Full name | In one line |
|---|---|---|
| XSS | Cross-Site Scripting | Your input runs as page script. |
| CSRF | Cross-Site Request Forgery | Another site uses your login. |
| SSRF | Server-Side Request Forgery | The server fetches for an attacker. |
| CSP | Content Security Policy | Script source rules. |
| URL | Uniform Resource Locator | Web address. |


## Basic: name the victim
![Three flaws](img/three-flaws.svg)

## Medium: the right fix
| Flaw | Main fix | Second layer |
|---|---|---|
| XSS | Escape on output | CSP, HttpOnly |
| CSRF | Token tied to the session | SameSite cookie |
| SSRF | Allow-list of targets | Egress firewall, no redirects |

| XSS type | Where the input sits |
|---|---|
| Reflected | In the link, echoed back |
| Stored | Saved, shown to many |
| DOM-based (Document Object Model) | Handled unsafely by page script |

## Advanced: how they combine
- XSS on your own page can read the CSRF token, so CSRF defence does not excuse XSS.
- SSRF to a cloud metadata service can yield credentials.
- Segmentation (Week 16) limits what SSRF can reach.
