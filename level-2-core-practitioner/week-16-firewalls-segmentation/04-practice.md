# Week 16 · Practice: six missions

> [!CAUTION]
> Use only your own isolated lab (`192.168.56.0/24`) or the sample files.

```mermaid
flowchart LR
  M1["1. Before and after<br/>10 min"]
  M2["2. Break it by order<br/>10 min"]
  M3["3. Fix it yourself<br/>15 min"]
  M4["4. Drop against reject<br/>10 min"]
  M5["5. Guard the Ubuntu VM<br/>20 min"]
  M6["6. Draw your zones<br/>10 min"]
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

## 🟩 Mission 1: Before and after (10 min)

**Goal:** Show what a user can reach without and with rules.

<details><summary>💡 Hint</summary>

Run the table twice.

</details>

<details><summary>⌨️ Commands</summary>

**demo folder**

```bash
sudo bash zones_lab.sh up
```

**demo folder**

```bash
sudo bash check.sh
```

**demo folder**

```bash
sudo ip netns exec cf16-fw nft -f zones.nft
```

**demo folder**

```bash
sudo bash check.sh
```

</details>

- [ ] **Done when:** users to port 22 changed from OPEN to blocked.

## 🟦 Mission 2: Break it by order (10 min)

**Goal:** Load the broken rules and find the line that never runs.

<details><summary>💡 Hint</summary>

Read the counters.

</details>

<details><summary>⌨️ Commands</summary>

**demo folder**

```bash
sudo ip netns exec cf16-fw nft -f shadowed.nft
```

**demo folder**

```bash
sudo bash check.sh
```

**demo folder**

```bash
sudo ip netns exec cf16-fw nft list chain inet fw forward
```

</details>

- [ ] **Done when:** You found the rule with 0 packets and said why.

## 🟪 Mission 3: Fix it yourself (15 min)

**Goal:** Edit a copy of shadowed.nft so users reach 80 but not 22.

<details><summary>💡 Hint</summary>

Specific lines first, or remove the broad one.

</details>

<details><summary>⌨️ Commands</summary>

**demo folder**

```bash
cp shadowed.nft mine.nft && nano mine.nft
```

**demo folder**

```bash
sudo ip netns exec cf16-fw nft -f mine.nft && sudo bash check.sh
```

</details>

- [ ] **Done when:** The table matches zones.nft.

## 🟫 Mission 4: Drop against reject (10 min)

**Goal:** Make Nmap report closed, then filtered.

<details><summary>💡 Hint</summary>

insert puts your rule first.

</details>

<details><summary>⌨️ Commands</summary>

**demo folder**

```bash
sudo ip netns exec cf16-fw nft -f zones.nft
```

**demo folder**

```bash
sudo ip netns exec cf16-user nmap -Pn -p 22 10.16.20.5
```

**demo folder**

```bash
sudo ip netns exec cf16-fw nft insert rule inet fw forward iifname "users" tcp dport 22 reject with tcp reset
```

**demo folder**

```bash
sudo ip netns exec cf16-user nmap -Pn -p 22 10.16.20.5
```

</details>

- [ ] **Done when:** You saw both words and can explain them.

## 🟥 Mission 5: Guard the Ubuntu VM (20 min)

**Goal:** Allow SSH to .30 only from Kali, with automatic undo.

<details><summary>💡 Hint</summary>

Keep the VM console open.

</details>

<details><summary>⌨️ Commands</summary>

**Kali**

```bash
nmap -Pn -p 22,80 192.168.56.30
```

**Server .30**

```bash
sudo sh -c 'nft -f host.nft; sleep 120; nft flush ruleset' &
```

**Kali**

```bash
ssh <you>@192.168.56.30
```

**Windows host**

```bash
ssh <you>@192.168.56.30   (should time out)
```

</details>

- [ ] **Done when:** Kali gets in, the Windows host does not.

## 🟨 Mission 6: Draw your zones (10 min)

**Goal:** Draw users, servers and management for a network you know from work, then list the allowed arrows.

<details><summary>💡 Hint</summary>

Every arrow needs a source, a destination, a port and a reason.

</details>

<details><summary>⌨️ Commands</summary>

**Paper**

```bash
zone -> zone : port : reason
```

</details>

- [ ] **Done when:** No arrow says 'any'.

## 🏁 Boss level: teach it (20 min)

Explain to a colleague why a perimeter firewall is not enough. Use scene 4 and the reorder panel.

- [ ] Done

## My notes / blockers

-
