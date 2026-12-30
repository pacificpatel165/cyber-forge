# Week 17 · VPN: WireGuard and IPsec: my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections are below the line. -->

## My capture

### What I learned (in my own words)


### What is visible outside the tunnel


### What AllowedIPs does


### WireGuard against IPsec: when I would pick each


### What broke / gotchas (mine)


### Follow-ups / questions for next week (web security)


---

# Glossary: abbreviations and keywords

| Term | Meaning |
|---|---|
| **VPN** | protected tunnel |
| **cryptokey routing** | a key tied to allowed addresses |
| **IKE** | agrees IPsec keys |
| **ESP** | encrypted IPsec data |
| **SA** | agreed settings for one direction |
| **MTU** | largest packet a link carries |

# Reference

```bash
sudo wg show                                     # peers and last handshake
sudo wg-quick up wg0 ; sudo wg-quick down wg0
ip route                                         # did the tunnel add routes?
sudo ip xfrm state ; sudo ip xfrm policy         # IPsec view
```
