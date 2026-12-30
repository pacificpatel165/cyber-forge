# Week 17 · Command sheet: 15 commands, decoded

> Interactive version: [`visual-lesson.html`](visual-lesson.html). Lab use only.

## 🟩 Basic

### 1 · Build the two sites

**Run in the week-17 demo folder (WSL or Kali)**

```bash
sudo bash vpn_lab.sh up
```

| Part | What it does |
|---|---|
| `vpn_lab.sh` | two network namespaces joined by one link |
| `up` | also starts a web page on site B |

<details><summary>Output</summary>

```text
lab up: A=203.0.113.1  B=203.0.113.2:8000
```

</details>

### 2 · Read the page in the open

**Run on any Linux box, in the week-17 folder**

```bash
tcpdump -nn -r demo/samples/clear.pcap -A 2>/dev/null | grep -a secret
```

| Part | What it does |
|---|---|
| `-r` | read a saved capture |
| `-A` | print payload as text |
| `grep -a` | treat binary as text |

<details><summary>Output</summary>

```text
........card=4111-DEMO secret=meet-at-noon
```

</details>

### 3 · Start the WireGuard tunnel

**Run in the week-17 demo folder (WSL or Kali)**

```bash
sudo bash vpn_lab.sh wireguard
```

| Part | What it does |
|---|---|
| `wireguard` | make keys, add interfaces wga and wgb, set peers |

<details><summary>Output</summary>

```text
tunnel up: A=10.17.0.1  B=10.17.0.2
```

</details>

### 4 · Look at the tunnel

**Run in the week-17 demo folder (WSL or Kali)**

```bash
sudo ip netns exec cf17-a wg show
```

| Part | What it does |
|---|---|
| `wg show` | peers, endpoint, allowed IPs, last handshake, bytes |

<details><summary>Output</summary>

```text
interface: wga
  public key: 6GUz...PUkY=
  private key: (hidden)
  listening port: 51820
peer: +RDh...bJDU=
  endpoint: 203.0.113.2:51820
  allowed ips: 10.17.0.2/32
  latest handshake: 2 seconds ago
  transfer: 1.01 KiB received, 964 B sent
```

</details>

### 5 · Use it

**Run in the week-17 demo folder (WSL or Kali)**

```bash
sudo ip netns exec cf17-a curl -s http://10.17.0.2:8000/
```

| Part | What it does |
|---|---|
| `10.17.0.2` | the tunnel address of site B |

<details><summary>Output</summary>

```text
card=4111-DEMO secret=meet-at-noon
```

</details>

## 🟦 Medium

### 6 · Read the handshake and data

**Run on any Linux box, in the week-17 folder**

```bash
tshark -r demo/samples/wireguard.pcap 2>/dev/null | head -5
```

| Part | What it does |
|---|---|
| `tshark` | reads the capture and names each WireGuard message |
| `head -5` | first five lines |

<details><summary>Output</summary>

```text
    1   0.000000  203.0.113.1 → 203.0.113.2  WireGuard 190 Handshake Initiation, sender=0x7CD9DFCF
    2   0.000488  203.0.113.2 → 203.0.113.1  WireGuard 134 Handshake Response, sender=0xBA4D9E2F, receiver=0x7CD9DFCF
    3   0.000799  203.0.113.1 → 203.0.113.2  WireGuard 170 Transport Data, receiver=0xBA4D9E2F, counter=0, datalen=96
    4   0.001030  203.0.113.2 → 203.0.113.1  WireGuard 170 Transport Data, receiver=0x7CD9DFCF, counter=0, datalen=96
    5   1.000917  203.0.113.1 → 203.0.113.2  WireGuard 170 Transport Data, receiver=0xBA4D9E2F, counter=1, datalen=96
```

</details>

### 7 · Search the sealed capture

**Run on any Linux box, in the week-17 folder**

```bash
grep -ac secret demo/samples/wireguard.pcap || true
```

| Part | What it does |
|---|---|
| `-c` | count matching lines |
| `\|\| true` | grep reports failure on zero matches; ignore that |

<details><summary>Output</summary>

```text
0
```

</details>

### 8 · Make a key pair

**Run on both Kali .10 and Ubuntu .30**

```bash
umask 077
wg genkey | tee private.key | wg pubkey > public.key
```

| Part | What it does |
|---|---|
| `umask 077` | new files readable by you only |
| `wg genkey` | new private key |
| `tee private.key` | save it and pass it on |
| `wg pubkey` | derive the public key |

> [!NOTE]
> Do not commit private.key. The repo ignores *.key.

### 9 · Bring the tunnel up from a file

**Run on both Kali .10 and Ubuntu .30**

```bash
sudo wg-quick up wg0
sudo wg show
```

| Part | What it does |
|---|---|
| `wg-quick` | reads /etc/wireguard/wg0.conf, adds the interface, address and routes |
| `up / down` | start / stop |

> [!NOTE]
> The config file holds the private key: keep it mode 600. Not run on your VMs.

### 10 · See the routes it added

**Run in the week-17 demo folder (WSL or Kali)**

```bash
sudo ip -n cf17-a route
```

| Part | What it does |
|---|---|
| `-n cf17-a` | look inside that namespace |
| `route` | routing table |

<details><summary>Output</summary>

```text
10.17.0.0/24 dev wga proto kernel scope link src 10.17.0.1
203.0.113.0/24 dev wan0 proto kernel scope link src 203.0.113.1
```

</details>

## 🟪 Advanced

### 11 · Capture inside the tube

**Run in the week-17 demo folder (WSL or Kali)**

```bash
sudo ip netns exec cf17-b tcpdump -nn -i wgb
```

| Part | What it does |
|---|---|
| `-i wgb` | the tunnel interface: packets after decryption |

<details><summary>Output</summary>

```text
IP 10.17.0.1.44732 > 10.17.0.2.8000: Flags [S] ... mss 1380
IP 10.17.0.2.8000 > 10.17.0.1.44732: Flags [S.]
```

</details>

> [!NOTE]
> Run curl from site A while this waits. Compare with a capture on wan0.

### 12 · Break it with allowed IPs

**Run in the week-17 demo folder (WSL or Kali)**

```bash
sudo ip netns exec cf17-a wg set wga peer "$(sudo cat /tmp/cf17/b.pub)" allowed-ips 10.99.0.0/24
sudo ip netns exec cf17-a ping -c1 -W1 10.17.0.2
```

| Part | What it does |
|---|---|
| `wg set` | change a running tunnel |
| `peer <public key>` | which peer to change |
| `allowed-ips` | addresses this peer may send from and receive |

<details><summary>Output</summary>

```text
1 packets transmitted, 0 received, 100% packet loss
```

</details>

> [!NOTE]
> Fix: run the same command with 10.17.0.2/32.

### 13 · IPsec with hand-set keys

**Run in the week-17 demo folder (WSL or Kali)**

```bash
sudo bash vpn_lab.sh ipsec
sudo ip -n cf17-a xfrm state
```

| Part | What it does |
|---|---|
| `xfrm state` | the Security Associations: SPI, keys, algorithm |
| `xfrm policy` | which traffic must use them |

> [!NOTE]
> Run 'vpn_lab.sh up' first, on a fresh lab. Not run when this lesson was built. Real IPsec uses IKE, never hand-typed keys.

### 14 · Watch for ESP

**Run in the week-17 demo folder (WSL or Kali)**

```bash
sudo ip netns exec cf17-b tcpdump -nn -i wan0 esp
```

| Part | What it does |
|---|---|
| `esp` | capture filter for IP protocol 50 |

> [!NOTE]
> Expected: lines showing ESP(spi=0x00000100,...). Not run when this lesson was built.

### 15 · Remove the practice network

**Run in the week-17 demo folder (WSL or Kali)**

```bash
sudo bash vpn_lab.sh down
```

| Part | What it does |
|---|---|
| `down` | delete namespaces and temporary keys |

<details><summary>Output</summary>

```text
lab removed
```

</details>

---

The cleartext and WireGuard results come from a practice network of Linux network namespaces, using the userspace wireguard-go program, not from your VMs; the sample captures in demo/samples were recorded there. The IPsec steps and the VM tunnel were not run.
