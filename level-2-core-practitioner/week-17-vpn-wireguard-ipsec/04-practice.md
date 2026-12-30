# Week 17 · Practice: six missions

> [!CAUTION]
> Use only your own isolated lab (`192.168.56.0/24`) or the sample files.

```mermaid
flowchart LR
  M1["1. Read it in the open<br/>5 min"]
  M2["2. Same request, sealed<br/>15 min"]
  M3["3. Break and repair<br/>10 min"]
  M4["4. Tunnel between your VMs<br/>25 min"]
  M5["5. Outside and inside<br/>10 min"]
  M6["6. Pick a VPN<br/>10 min"]
  B["Boss: teach it"]
  M1 --> M2 --> M3 --> M4 --> M5 --> M6 --> B
  style M1 fill:#0f7a45,color:#fff,stroke:#0f7a45
  style M2 fill:#1363d2,color:#fff,stroke:#1363d2
  style M3 fill:#6a35c9,color:#fff,stroke:#6a35c9
  style M4 fill:#94552c,color:#fff,stroke:#94552c
  style M5 fill:#b82424,color:#fff,stroke:#b82424
  style M6 fill:#0b6f80,color:#fff,stroke:#0b6f80
  style B fill:#1b1a17,color:#ffcb2e,stroke:#ffcb2e
```

Try first. Then the hint. Then the commands.

## 🟩 Mission 1: Read it in the open (5 min)

**Goal:** Find the secret in the clear capture.

<details><summary>💡 Hint</summary>

Print the payload as text.

</details>

<details><summary>⌨️ Commands</summary>

**Week folder**

```bash
tcpdump -nn -r demo/samples/clear.pcap -A | grep -a secret
```

</details>

- [ ] **Done when:** You saw the demo card value.

## 🟦 Mission 2: Same request, sealed (15 min)

**Goal:** Run the practice tunnel and search the outside capture.

<details><summary>💡 Hint</summary>

Capture on wan0, not on the tunnel.

</details>

<details><summary>⌨️ Commands</summary>

**demo folder**

```bash
sudo bash vpn_lab.sh up && sudo bash vpn_lab.sh wireguard
```

**terminal 2**

```bash
sudo ip netns exec cf17-b tcpdump -U -i wan0 -w /tmp/wg.pcap
```

**demo folder**

```bash
sudo ip netns exec cf17-a curl -s http://10.17.0.2:8000/
```

**demo folder**

```bash
grep -ac secret /tmp/wg.pcap
```

</details>

- [ ] **Done when:** The count is 0 and the page still arrived.

## 🟪 Mission 3: Break and repair (10 min)

**Goal:** Set wrong allowed IPs, watch the ping fail, repair it.

<details><summary>💡 Hint</summary>

The command changes a running tunnel.

</details>

<details><summary>⌨️ Commands</summary>

**demo folder**

```bash
sudo ip netns exec cf17-a wg set wga peer "$(sudo cat /tmp/cf17/b.pub)" allowed-ips 10.99.0.0/24
```

**demo folder**

```bash
sudo ip netns exec cf17-a wg set wga peer "$(sudo cat /tmp/cf17/b.pub)" allowed-ips 10.17.0.2/32
```

</details>

- [ ] **Done when:** Ping fails, then works.

## 🟫 Mission 4: Tunnel between your VMs (25 min)

**Goal:** Kali 10.17.0.1 to Ubuntu 10.17.0.2 over the host-only network.

<details><summary>💡 Hint</summary>

Follow Part B of the lab. If Week 16 rules are loaded on .30, allow UDP 51820.

</details>

<details><summary>⌨️ Commands</summary>

**Both VMs**

```bash
umask 077; wg genkey | tee private.key | wg pubkey > public.key
```

**Both VMs**

```bash
sudo wg-quick up wg0
```

**Kali**

```bash
ping -c2 10.17.0.2
```

</details>

- [ ] **Done when:** wg show reports a recent handshake on both.

## 🟥 Mission 5: Outside and inside (10 min)

**Goal:** Capture on eth1 and on wg0 during one request.

<details><summary>💡 Hint</summary>

Two terminals.

</details>

<details><summary>⌨️ Commands</summary>

**Kali**

```bash
sudo tcpdump -nn -i eth1 udp port 51820
```

**Kali**

```bash
sudo tcpdump -nn -i wg0
```

</details>

- [ ] **Done when:** You can name what each one shows.

## 🟨 Mission 6: Pick a VPN (10 min)

**Goal:** For a branch office, a travelling employee and a vendor, pick a VPN type and give one reason.

<details><summary>💡 Hint</summary>

Think of vendor support, user sign-in and how much each needs to reach.

</details>

<details><summary>⌨️ Commands</summary>

**Paper**

```bash
case -> choice : reason : allowed destinations
```

</details>

- [ ] **Done when:** Each row has limited destinations.

## 🏁 Boss level: teach it (20 min)

Draw the packet inside the packet for someone else. Then explain what a VPN does not protect.

- [ ] Done

## My notes / blockers

-
