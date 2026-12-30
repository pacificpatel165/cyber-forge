# Week 16 · Firewalls and segmentation: my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections are below the line. -->

## My capture

### What I learned (in my own words)


### Which rule wins, and why


### input against forward


### My zones and the arrows I allowed


### What broke / gotchas (mine)


### Follow-ups / questions for next week (VPN)


---

# Glossary: abbreviations and keywords

| Term | Meaning |
|---|---|
| **nftables** | Linux packet filtering framework |
| **conntrack** | connection tracking table |
| **default deny** | refuse what is not named |
| **shadowed rule** | can never match |
| **micro-segmentation** | rules around each workload |
| **zero trust** | location alone earns no trust |

# Reference

```bash
sudo nft list ruleset              # everything loaded
sudo nft -c -f file.nft            # check only
sudo nft -a list ruleset           # show handles
sudo nft delete rule inet fw forward handle 6
sudo conntrack -L
```
