# Week 17 · VPN: WireGuard and IPsec

> 🚪 **Start here:** open [`visual-lesson.html`](visual-lesson.html) in a browser, or in VS Code with Microsoft's **Live Preview**. GitHub shows HTML as source, so use the animations below there. Every command with its flags: [`06-commands.md`](06-commands.md).

**🎬 1. Open road**

![Open road](img/scene-1.gif)

**🎬 2. Build the tube**

![Build the tube](img/scene-2.gif)

**🎬 3. Who may use it**

![Who may use it](img/scene-3.gif)

**🎬 4. IPsec**

![IPsec](img/scene-4.gif)

## Abbreviations

| Short | Full name | In one line |
|---|---|---|
| VPN | Virtual Private Network | Protected tunnel over another network. |
| IPsec | Internet Protocol Security | Standard protection at the IP layer. |
| IKE | Internet Key Exchange | Agrees IPsec keys. |
| ESP | Encapsulating Security Payload | Encrypted IPsec data. |
| AH | Authentication Header | Integrity without secrecy. |
| SA | Security Association | Agreed settings, one direction. |
| SPI | Security Parameter Index | Tells the receiver which SA. |
| UDP | User Datagram Protocol | No-handshake transport. |
| NAT | Network Address Translation | Rewrites addresses. |
| MTU | Maximum Transmission Unit | Largest packet. |
| TLS | Transport Layer Security | Protects application sessions. |


## Basic: the tube

![Packet in packet](img/packet-in-packet.svg)

| A VPN does | A VPN does not |
|---|---|
| Hide content on the road | Clean an infected laptop |
| Prove the other end holds a key | Protect data after it leaves the tunnel |
| Join two private networks | Hide that two addresses are talking |

## Medium: WireGuard

```
keys        private (stays) ──► public (share)
handshake   A ─ initiation ─► B ─ response ─► A        fresh session keys, renewed every few minutes
data        inner packet ─► encrypt ─► UDP ─► road
allowed IPs sending: which peer gets this destination?
            receiving: may this peer use this source?
```

| Setting | Where | Meaning |
|---|---|---|
| `PrivateKey` | Interface | Who I am |
| `ListenPort` | Interface | Where I wait |
| `PublicKey` | Peer | Who you are |
| `Endpoint` | Peer | Where to send |
| `AllowedIPs` | Peer | Addresses tied to that key |
| `PersistentKeepalive = 25` | Peer | Keeps a NAT mapping open |

## Advanced: IPsec and the choice

![WireGuard vs IPsec](img/wireguard-vs-ipsec.svg)

| | Transport mode | Tunnel mode |
|---|---|---|
| Protects | Payload | Whole original packet |
| IP header seen | Original | New outer one |
| Typical use | Host to host | Site to site |

| Case | Usual choice | Reason |
|---|---|---|
| Two Linux servers you run | WireGuard | Little to configure |
| Gateways from different vendors | IPsec | Common standard |
| Staff who need one application | Zero Trust Network Access or TLS-based access | Narrow, per-user |
