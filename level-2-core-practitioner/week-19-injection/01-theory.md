# Week 19 · Injection: SQL and command

> 🚪 **Start here:** open [`visual-lesson.html`](visual-lesson.html) in a browser, or in VS Code with Microsoft's **Live Preview**. GitHub shows HTML as source, so use the animations below there. Every command with its flags: [`06-commands.md`](06-commands.md).

**🎬 1. The glued query**

![The glued query](img/scene-1.gif)

**🎬 2. Login bypass**

![Login bypass](img/scene-2.gif)

**🎬 3. The shell reads punctuation**

![The shell reads punctuation](img/scene-3.gif)

## Abbreviations

| Short | Full name | In one line |
|---|---|---|
| SQL | Structured Query Language | Database language. |
| ORM | Object-Relational Mapper | Objects instead of SQL. |
| LDAP | Lightweight Directory Access Protocol | Directory lookups. |
| WAF | Web Application Firewall | Filters web requests. |
| CLI | Command Line Interface | Typed commands. |


## Basic: one channel for two things
![Glued against bound](img/glued-vs-bound.svg)

```
sentence = instructions + data     ← mixed: data can turn into instructions
sentence, data                     ← separate: data stays data
```
## Medium: the characters that matter
| Interpreter | Special | Fix |
|---|---|---|
| SQL | `'` `--` `;` | Parameters |
| Shell | `;` `|` `&` `$( )` backticks | No shell, argument list |
| HTML | `<` `>` `"` | Escape on output (Week 20) |

## Advanced: beyond the obvious
- **Blind injection:** no data shown, but true/false behaviour or delays leak it.
- **Second-order:** input is stored safely, then glued into a query later.
- Table and column names cannot be parameters: pick them from a fixed list.
- **Your terrain:** device names placed into CLI commands or XML carry the same risk.
