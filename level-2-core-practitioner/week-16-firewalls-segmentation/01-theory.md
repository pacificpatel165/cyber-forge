# Week 16 · Firewalls and segmentation

> 🚪 **Start here:** open [`visual-lesson.html`](visual-lesson.html) in a browser, or in VS Code with Microsoft's **Live Preview**. GitHub shows HTML as source, so use the animations below there. Every command with its flags: [`06-commands.md`](06-commands.md).

**🎬 1. Default deny**

![Default deny](img/scene-1.gif)

**🎬 2. It remembers**

![It remembers](img/scene-2.gif)

**🎬 3. Silent or rude**

![Silent or rude](img/scene-3.gif)

**🎬 4. Zero trust**

![Zero trust](img/scene-4.gif)

## Abbreviations

| Short | Full name | In one line |
|---|---|---|
| IP | Internet Protocol | Addresses and moves packets. |
| TCP | Transmission Control Protocol | Connections with a handshake. |
| UDP | User Datagram Protocol | Single messages, no handshake. |
| SYN | synchronise | First TCP packet. |
| RST | reset | TCP refusal. |
| SSH | Secure Shell | Encrypted remote login, port 22. |
| NAT | Network Address Translation | Rewrites addresses. |
| DMZ | demilitarised zone | Zone for public servers. |
| WAF | Web Application Firewall | Reads web requests. |
| NACM | NETCONF Access Control Model | Who may read or change device data. |
| ZTNA | Zero Trust Network Access | Per-application access. |


## Basic: the guard and the list

![Road of a packet](img/netfilter-path.svg)

| Word | Meaning |
|---|---|
| **table** | A container. `inet` covers IPv4 and IPv6. |
| **chain** | An ordered list, attached to a hook. |
| **rule** | match → verdict (`accept`, `drop`, `reject`). |
| **policy** | The verdict when nothing matched. |

```
packet ─► rule 1 match? ─no─► rule 2 match? ─no─► … ─► policy
                 │yes                │yes
              verdict             verdict
```

- `log` and `counter` do not end the walk.
- `accept` ends this chain only. Another table on the same hook may still drop.

## Medium: memory and zones

![Zones](img/zones.svg)

| State | Means | Usual rule |
|---|---|---|
| `new` | First packet of a talk | Allow only named cases |
| `established` | Seen in both directions | Accept |
| `related` | Caused by an allowed talk | Accept |
| `invalid` | Fits no talk | Drop |

**How to design a rule set**

1. List zones by trust.
2. List needed arrows: source, destination, port, reason.
3. Set policy `drop`.
4. Write one line per arrow, specific before broad.
5. Log what is refused, with a rate limit.
6. Test what must work **and** what must fail.

## Advanced: inside is not trusted

```
perimeter only          zones                   micro-segmentation + zero trust
[ wall ][ all open ]    [users]|[srv]|[mgmt]    every workload has its own wall,
                                                every request is checked
```

| Limit of a port firewall | What helps |
|---|---|
| Cannot see inside encrypted traffic | Endpoint controls, proxy, logs |
| Allows anything on an allowed port | Application firewall, destination limits |
| Blind to same-subnet traffic | Host firewall, private VLAN (Virtual Local Area Network) |
| Rules pile up and shadow each other | Review counters, remove unused rules |

**Your terrain:** management protocols such as NETCONF (port 830) and SNMP (port 161) belong in the management zone.
