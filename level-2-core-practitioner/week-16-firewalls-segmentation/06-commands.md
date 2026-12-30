# Week 16 · Command sheet: 15 commands, decoded

> Interactive version: [`visual-lesson.html`](visual-lesson.html). Lab use only.

## 🟩 Basic

### 1 · Build the practice network

**Run in the week-16 demo folder (WSL or Kali)**

```bash
sudo bash zones_lab.sh up
```

| Part | What it does |
|---|---|
| `zones_lab.sh` | makes 4 network namespaces: users, servers, mgmt, firewall |
| `up` | create (use down to remove) |

<details><summary>Output</summary>

```text
lab up: users .10.5, servers .20.5 (ports 80 and 22), mgmt .30.5, firewall .1 on each
```

</details>

### 2 · Who can reach what?

**Run in the week-16 demo folder (WSL or Kali)**

```bash
sudo bash check.sh
```

| Part | What it does |
|---|---|
| `check.sh` | tries web requests from each zone and prints a table |

<details><summary>Output</summary>

```text
FROM -> TO         srv:80   srv:22  
user -> server     OPEN     OPEN    
mgmt -> server     OPEN     OPEN    
server -> user     OPEN (ping)
```

</details>

### 3 · Load the zone rules

**Run in the week-16 demo folder (WSL or Kali)**

```bash
sudo ip netns exec cf16-fw nft -f zones.nft
```

| Part | What it does |
|---|---|
| `ip netns exec cf16-fw` | run inside the firewall namespace |
| `nft` | the nftables command |
| `-f zones.nft` | load rules from a file, all at once or not at all |

> [!NOTE]
> No output means success. Run check.sh again.

### 4 · Read the rules and counters

**Run in the week-16 demo folder (WSL or Kali)**

```bash
sudo ip netns exec cf16-fw nft list chain inet fw forward
```

| Part | What it does |
|---|---|
| `list chain` | print one chain |
| `inet` | IPv4 and IPv6 together |
| `fw / forward` | table name / chain name |
| `counter` | packets and bytes that matched this line |

<details><summary>Output</summary>

```text
type filter hook forward priority filter; policy drop;
ct state established,related counter packets 33 bytes 2562 accept
iifname "users" oifname "servers" tcp dport 80 counter packets 1 bytes 60 accept
iifname "mgmt" oifname "servers" tcp dport { 22, 80 } counter packets 2 bytes 120 accept
counter packets 3 bytes 204
```

</details>

> [!NOTE]
> Shortened: comments and the logging line are left out.

### 5 · Check a file without loading it

**Run in the week-16 demo folder (WSL or Kali)**

```bash
sudo ip netns exec cf16-fw nft -c -f zones.nft && echo syntax-ok
```

| Part | What it does |
|---|---|
| `-c` | check only, change nothing |
| `&&` | run the next command only if this one succeeded |

<details><summary>Output</summary>

```text
syntax-ok
```

</details>

## 🟦 Medium

### 6 · See the notebook

**Firewall namespace of the practice network**

```bash
sudo ip netns exec cf16-fw conntrack -L -p tcp
```

| Part | What it does |
|---|---|
| `conntrack` | reads the connection tracking table |
| `-L` | list |
| `-p tcp` | only TCP |

<details><summary>Output</summary>

```text
tcp 6 118 TIME_WAIT src=10.16.30.5 dst=10.16.20.5 sport=60032 dport=80 src=10.16.20.5 dst=10.16.30.5 sport=80 dport=60032 [ASSURED]
```

</details>

> [!NOTE]
> Each line holds both directions, which is why the reply needs no rule.

### 7 · Rules with their handles

**Firewall namespace of the practice network**

```bash
sudo ip netns exec cf16-fw nft -a list chain inet fw forward
```

| Part | What it does |
|---|---|
| `-a` | show a handle number for every rule |
| `handle` | the number you use to delete or insert next to a rule |

<details><summary>Output</summary>

```text
ct state established,related ... accept # handle 2
... tcp dport 80 ... accept # handle 4
... tcp dport { 22, 80 } ... accept # handle 6
```

</details>

> [!NOTE]
> Delete one with: nft delete rule inet fw forward handle 6

### 8 · Insert a reject at the top

**Firewall namespace of the practice network**

```bash
sudo ip netns exec cf16-fw nft insert rule inet fw forward iifname "users" tcp dport 22 reject with tcp reset
```

| Part | What it does |
|---|---|
| `insert` | put at the top (add puts at the bottom) |
| `iifname` | arrived on this interface |
| `reject with tcp reset` | refuse and say so |

> [!NOTE]
> Position decides whether a rule is ever reached.

### 9 · Scan it as a user

**Run in the week-16 demo folder (WSL or Kali)**

```bash
sudo ip netns exec cf16-user nmap -Pn -p 22,80,443 10.16.20.5
```

| Part | What it does |
|---|---|
| `-Pn` | skip the ping check |
| `-p` | ports to test |

<details><summary>Output</summary>

```text
drop rules:            reject rule added:
22/tcp  filtered       22/tcp  closed
80/tcp  open           80/tcp  open
443/tcp filtered       443/tcp filtered
```

</details>

### 10 · Prove the order trap

**Firewall namespace of the practice network**

```bash
sudo ip netns exec cf16-fw nft -f shadowed.nft && sudo bash check.sh
```

| Part | What it does |
|---|---|
| `shadowed.nft` | broad accept above the block |

<details><summary>Output</summary>

```text
user -> server     OPEN     OPEN    
```

</details>

> [!NOTE]
> Counters show it: the "never reached" line stays at 0 packets.

## 🟪 Advanced

### 11 · Follow one packet through

**Firewall namespace of the practice network**

```bash
sudo ip netns exec cf16-fw nft add rule inet tr pre tcp dport 22 meta nftrace set 1
sudo ip netns exec cf16-fw nft monitor trace
```

| Part | What it does |
|---|---|
| `meta nftrace set 1` | mark matching packets for tracing |
| `monitor trace` | print every rule the marked packet visits |
| `inet tr pre` | a helper chain you create first (see the lab) |

<details><summary>Output</summary>

```text
trace ... inet fw forward packet: iif "users" oif "servers" ... tcp dport 22 tcp flags == syn
trace ... inet fw forward rule limit rate 5/second ... log prefix "FW-DROP " (verdict continue)
trace ... inet fw forward rule counter ... (verdict continue)
trace ... inet fw forward policy drop
```

</details>

### 12 · Micro-segmentation on a host

**Run on the server .30 (console open)**

```bash
sudo nft -f host.nft
```

| Part | What it does |
|---|---|
| `host.nft` | hook input: protects this machine itself |
| `ip saddr 192.168.56.10` | SSH only from Kali |

> [!NOTE]
> It replaces all nftables rules on that machine. Use the safe-apply command next.

### 13 · Safe apply with automatic undo

**Run on the server .30 (console open)**

```bash
sudo sh -c 'nft -f host.nft; sleep 60; nft flush ruleset' &
```

| Part | What it does |
|---|---|
| `sh -c '...'` | run the three steps as one root job |
| `sleep 60` | your time to test |
| `flush ruleset` | remove all rules again |
| `&` | run in the background so your shell stays usable |

> [!NOTE]
> If you are locked out, wait 60 seconds. When it works, load host.nft again. Not run on your VMs.

### 14 · Older tool, same idea

**Run in the week-16 demo folder (WSL or Kali)**

```bash
sudo ip netns exec cf16-user iptables -A OUTPUT -p tcp --dport 22 -j DROP
sudo ip netns exec cf16-user iptables -L OUTPUT -n -v --line-numbers
```

| Part | What it does |
|---|---|
| `-A OUTPUT` | append to the chain for traffic this machine sends |
| `-p tcp --dport 22` | match |
| `-j DROP` | action |
| `-L -n -v` | list, numbers only, with counters |

<details><summary>Output</summary>

```text
num   pkts bytes target  prot  ...  destination
1        0     0 DROP    6    ...  0.0.0.0/0   tcp dpt:22
```

</details>

> [!NOTE]
> Modern iptables writes nftables rules underneath (iptables --version shows nf_tables).

### 15 · Remove the practice network

**Run in the week-16 demo folder (WSL or Kali)**

```bash
sudo bash zones_lab.sh down
```

| Part | What it does |
|---|---|
| `down` | delete the four namespaces and their web servers |

<details><summary>Output</summary>

```text
lab removed
```

</details>

---

Outputs come from a practice network of Linux network namespaces, not from your VMs, and some are shortened. The VM steps (host firewall on .30 and safe apply) were not run.
