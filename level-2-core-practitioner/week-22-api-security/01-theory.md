# Week 22 · API security

> 🚪 **Start here:** open [`visual-lesson.html`](visual-lesson.html) in a browser, or in VS Code with Microsoft's **Live Preview**. GitHub shows HTML as source, so use the animations below there. Every command with its flags: [`06-commands.md`](06-commands.md).

**🎬 1. Whose order?**

![Whose order?](img/scene-1.gif)

**🎬 2. Too much in, too much out**

![Too much in, too much out](img/scene-2.gif)

**🎬 3. Guess all day**

![Guess all day](img/scene-3.gif)

## Abbreviations

| Short | Full name | In one line |
|---|---|---|
| API | Application Programming Interface | How programs talk. |
| REST | Representational State Transfer | Resources over HTTP. |
| BOLA | Broken Object Level Authorization | Others' objects. |
| IDOR | Insecure Direct Object Reference | Same family. |
| NACM | NETCONF Access Control Model | Permissions on device data. |


## Basic: logged in is not allowed
![API checks](img/api-checks.svg)

## Medium: four common failures
| Failure | Example | Fix |
|---|---|---|
| BOLA | Change 101 to 102 | Filter by owner |
| Excessive data | Password hash returned | Response model |
| Mass assignment | `role: admin` accepted | Strict input model |
| No limits | Try every PIN | Rate and size limits |

## Advanced
- **GraphQL:** one request can ask for many nested objects. Check each object, limit depth and cost.
- **Inventory:** old versions and test routes stay reachable until removed.
- **Your terrain:** NACM path rules are object and function authorization for configuration data.
