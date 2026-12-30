# Week 1: Build and isolate the lab — Questions

Answer without looking first, then click **Show … answers** under each level to check.

## 🟩 Basic (recall + understanding)
1. Name the three network modes and, in one line each, what they allow (reach out? / reach in?).
2. Why should a deliberately vulnerable target never be on a **bridged** network?
3. What is a snapshot, and what is the **container** equivalent you used this week?
4. In `docker network create --driver bridge cf-lab-net`, what does each part do, and what does the `--internal` flag add?

<details><summary>🟩 Show Basic answers</summary>

1. **NAT** — reach out yes, reach in no. **Host-only** — VMs+host only, no internet, no inbound from LAN. **Bridged** — full LAN member: reach out yes, reach in yes.
2. Bridged gives the box a real IP on your LAN, reachable by every device there (and anything that has compromised one) — the exact exposure a lab exists to prevent.
3. A saved point-in-time machine state you can revert to. Container equivalent: `docker commit <container> <image:tag>` (freeze to an image), or simply rebuild since containers are disposable.
4. `docker network create` = make a network; `--driver bridge` = a host-local software switch with private IPs and name-based DNS; `cf-lab-net` = its name. `--internal` additionally blocks the containers' **outbound** internet, making it truly air-gapped.

</details>

## 🟦 Mid (apply + analyse — scenario based)
1. You need Kali to download tools from the internet, but the **target** must be unreachable from your home LAN and ideally offline. How do you set up networking for each box?
2. `docker port cf-target` prints nothing. What exactly does that prove — and what does it **not** prove about the target's internet access?
3. In a capture you see: `SYN → SYN,ACK → ACK` on port 22, and `SYN → RST` on port 23. What is each telling you? What would **no reply at all** suggest?
4. A colleague says "I'll just test this exploit against a spare Raspberry Pi on my home Wi-Fi." What's the risk, and what would you suggest instead?

<details><summary>🟦 Show Mid answers</summary>

1. Kali: on the lab network for attacking, plus the default outbound path (or a NAT adapter) for installs. Target: on the lab network only, and moved to an `--internal` network once its tools are installed so it has no path to LAN or internet.
2. It proves **no inbound path from your host/LAN** to the target (no published ports). It does **not** prove the target lacks outbound internet — on a normal bridge it can still reach out (that's how apt worked). Use `--internal` to remove that too.
3. Port 22 completed the handshake → **open** (something listening — sshd). Port 23 answered `SYN → RST` → **closed** (nothing listening). No reply at all → likely **filtered** (a firewall dropping the packet).
4. The Pi shares the LAN with everything he owns; a working exploit/worm can spread, and scanning shared infrastructure can breach ISP terms. Use an isolated host-only/container lab with snapshots instead.

</details>

## 🟪 Advanced (design + evaluate — architect level)
1. Design an isolated lab for a team of five: testers must never reach production or the corporate LAN but must share target boxes. Sketch the segmentation and name the single most important control.
2. Compare `-sT` and `-sS` from a **detection** standpoint: what does each leave in the target's logs and on the wire, and which is easier to catch, where (host vs network)?
3. Your detect one-liner counts SYNs per **source IP**, not per source IP+port. Why does that distinction decide whether the detection works at all?

<details><summary>🟪 Show Advanced answers</summary>

1. A dedicated lab segment (VLAN/virtual network) with **no route** to production or corporate, enforced at the gateway with **default-deny egress**. Shared targets live inside it; testers enter only via a jump host. Single most important control: the **egress boundary** — isolation is the property the whole lab depends on.
2. `-sT` completes the handshake, so the connection is more likely to hit the **application/service logs** and shows as full sessions on the wire — easy for the host to log. `-sS` never finishes (RST after SYN,ACK), so it often leaves less in app logs, but the pattern (many SYNs/RSTs, no data) is still visible to **network** monitoring/IDS. Either way, volume to many ports from one source in a short time is the giveaway.
3. Every SYN from a scanner uses a **different ephemeral source port**, so counting by IP+port makes every packet look unique (count = 1 each) and the scan disappears into noise. Counting by **source IP** collapses them into one big number — which is exactly the signal. The detection only works if you aggregate at the right key.

</details>
