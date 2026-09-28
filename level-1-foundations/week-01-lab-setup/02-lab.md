# Week 1: Build and isolate the lab — Lab

> Time: Tue 45 min (basic) → Wed 60 min (intermediate) → Thu 60–75 min (advanced + detect/fix). Run on your **own** machine only.

## What you are building
Two Docker containers on **one isolated network**, running on your WSL2 Ubuntu host:

- **`cf-kali`** — the **attacker** box (Kali Linux image). Your toolkit: Nmap, tcpdump, etc.
- **`cf-target`** — the **victim** box (Ubuntu image running an SSH service). This is a *separate* container, **not** your WSL Ubuntu host itself. Your host stays clean; the target is the thing you scan and attack.

They share a private network so they can reach each other and nothing else on your LAN can reach them.

### Naming convention (answers "what is cf-lab?")
Everything in this course is prefixed **`cf-` = cyber-forge** (the project name), so lab objects are easy to spot and clean up. In the original draft the network was `cf-lab`, which was ambiguous. We rename it to make the *type* obvious:

- **`cf-lab-net`** — the **network** (a Docker user-defined bridge).
- **`cf-kali`** — the attacker **container**.
- **`cf-target`** — the victim **container**.

So "cf" is the namespace, and the suffix tells you what it is (`-net` = network, names without `-net` = containers).

```
   LAB TOPOLOGY  (all inside your WSL2 Ubuntu host)
   ┌──────────────────────── WSL2 Ubuntu (your host) ────────────────────────┐
   │                                                                         │
   │     docker network  "cf-lab-net"  (user-defined bridge, 172.x.0.0/16)   │
   │     ┌───────────────────────────────────────────────────────────────┐  │
   │     │                                                               │  │
   │     │   ┌───────────────┐   scan / attack   ┌───────────────────┐   │  │
   │     │   │   cf-kali     │ ────────────────► │    cf-target      │   │  │
   │     │   │  (attacker)   │ ◄──────────────── │  (Ubuntu + sshd)  │   │  │
   │     │   │ nmap, tcpdump │   replies         │   port 22 open    │   │  │
   │     │   └───────────────┘                   └───────────────────┘   │  │
   │     │        name-based DNS: they reach each other as cf-kali /      │  │
   │     │        cf-target — no IPs to memorise                          │  │
   │     └───────────────────────────────────────────────────────────────┘  │
   │        ⇅ outbound internet works (for apt); NO inbound from your LAN    │
   └─────────────────────────────────────────────────────────────────────────┘
```

Every command below is followed by **what it means**, line by line.

---

## Part A — Basic (Tue): stand up the two boxes on an isolated network

```bash
# 1) Create the isolated lab network
docker network create --driver bridge cf-lab-net
```
- `docker network create` — make a new virtual network.
- `--driver bridge` — a software switch on the host (the default kind). Containers on it get private IPs and can reach each other by name; the network is **not** published to your home LAN.
- `cf-lab-net` — the name we give it.

```bash
# 2) Start the TARGET: an Ubuntu box that actually runs SSH on port 22
docker run -d --name cf-target --network cf-lab-net ubuntu:22.04 bash -c \
  "apt update && apt install -y openssh-server && mkdir -p /run/sshd && \
   echo 'root:labpass' | chpasswd && \
   sed -i 's/#\?PermitRootLogin.*/PermitRootLogin yes/' /etc/ssh/sshd_config && \
   /usr/sbin/sshd -D"
```
- `docker run -d` — run a container in the background (**d**etached).
- `--name cf-target` — name it so we can refer to it.
- `--network cf-lab-net` — attach it to our lab network.
- `ubuntu:22.04` — the image (Ubuntu 22.04). Debian-based, so `apt` works.
- `bash -c "…"` — the command the container runs. Here it: updates apt, installs `openssh-server`, sets root's password to `labpass`, allows root SSH login (lab only!), and starts `sshd -D` (SSH daemon, stay in the **F**oreground so the container keeps running).
- Result: a real service listening on **port 22** — something for the scanner to find. (First start takes ~30s while apt installs; check with `docker logs cf-target`.)

```bash
# 3) Start the ATTACKER: Kali, kept running so you can exec into it
docker run -dit --name cf-kali --network cf-lab-net kalilinux/kali-rolling bash
```
- `-dit` = `-d` (detached) + `-i` (keep **i**nput open) + `-t` (give it a **t**ty). Together they keep the container alive with an interactive shell you can enter later.
- `kalilinux/kali-rolling` — the official Kali image (rolling release).
- `bash` — the process it runs (a shell).

```bash
# 4) Install the tools you need inside Kali (first run only — the base image is minimal)
docker exec -it cf-kali bash -c "apt update && apt install -y nmap tcpdump iproute2 dnsutils tshark"
```
- `docker exec -it cf-kali` — run a command **inside** the already-running `cf-kali`, interactively.
- The tools: `nmap` (scanner), `tcpdump` (capture), `iproute2` (`ip` command), `dnsutils` (`dig`/`nslookup`), `tshark` (Wireshark's CLI, to read captures).

### Confirm the two boxes can see each other
```bash
docker exec -it cf-kali bash -c "ip -brief addr; ping -c2 cf-target"
```
- `ip -brief addr` — show this container's interfaces/IPs in one tidy line each.
- `ping -c2 cf-target` — send 2 pings to the target **by name** (Docker's built-in DNS resolves `cf-target` to its IP on the lab network). Two replies = they can reach each other. That is your attack network, working.

```bash
# See the network and who is on it, with their IPs
docker network inspect cf-lab-net --format '{{range .Containers}}{{.Name}} = {{.IPv4Address}}{{"\n"}}{{end}}'
```
- `docker network inspect` — dump details of the network.
- `--format '…'` — a Go template that prints just `name = IP` for each attached container, instead of the full JSON. Now you know each box's real IP.

---

## Part B — Intermediate (Wed): prove isolation, then capture your first scan

### Prove nothing is exposed to your LAN
```bash
docker port cf-target        # expect: no output
```
- `docker port` lists ports **published** from the container to your host/LAN. We published none, so it prints nothing. **Empty output = your LAN cannot reach the target.** Good.

> Note on isolation: a normal bridge still lets the *container* reach **out** to the internet (that's how apt worked). `docker port` being empty proves the reverse direction — the LAN can't reach **in**. For a fully offline target you'd create the network with `--internal` (see Part D), but then you must install tools *before* isolating.

### Take a "snapshot" of the configured target (the container way)
```bash
docker commit cf-target cf-target:clean
```
- `docker commit <container> <image:tag>` — freeze the target's current state into an image called `cf-target:clean`. If you break it later, you can throw the container away and re-run from this image — your snapshot. (VirtualBox's real snapshots arrive in Level 3.)

### Capture a scan
```bash
# Start a capture in the background, INSIDE Kali, writing to a file
docker exec -d cf-kali sh -c "tcpdump -i eth0 -w /tmp/scan.pcap host cf-target"
sleep 1   # give tcpdump a moment to start before we generate traffic
```
- `docker exec -d` — run **detached** so the capture keeps going while we do other things (more reliable than backgrounding with `&`).
- `tcpdump -i eth0` — capture on interface `eth0`.
- `-w /tmp/scan.pcap` — **w**rite raw packets to a file (so we can open it later).
- `host cf-target` — a capture *filter*: only packets to/from the target.
- `sleep 1` — avoid a race where the scan starts before the capture is ready.

```bash
# Now run a TCP connect scan of the first 1000 ports
docker exec -it cf-kali nmap -sT -p1-1000 cf-target
```
- `nmap -sT` — **connect** scan: nmap completes the full TCP 3-way handshake on each port (uses the OS connect() call — no special privileges needed).
- `-p1-1000` — scan ports 1–1000.
- You should see `22/tcp open ssh`. That is the sshd you started on the target.

```bash
# Stop the capture and read the first packets
docker exec -it cf-kali pkill tcpdump
docker exec -it cf-kali tshark -r /tmp/scan.pcap -c 20
```
- `pkill tcpdump` — stop the capture.
- `tshark -r /tmp/scan.pcap` — **r**ead the saved capture; `-c 20` = first 20 packets.
- What you're looking at: on an **open** port you'll see `SYN → SYN,ACK → ACK` (the handshake completes). On a **closed** port you'll see `SYN → RST`. You know TCP state machines cold — here you're watching a scanner drive them.

---

## Part C — Advanced (Thu): a stealthier scan, and read the difference

```bash
# Capture a SYN (half-open) scan this time
docker exec -d cf-kali sh -c "tcpdump -i eth0 -w /tmp/syn.pcap host cf-target"
sleep 1
docker exec -it cf-kali nmap -sS -p1-1000 cf-target
docker exec -it cf-kali pkill tcpdump
```
- `nmap -sS` — **SYN** scan (a.k.a. half-open): nmap sends SYN, and on an open port it gets SYN,ACK but replies with **RST** instead of completing the handshake. Faster and quieter. (Needs raw-socket privilege; the Kali container runs as root by default, so it works. If it ever silently behaves like `-sT`, that's the privilege dropping.)

```bash
# Compare the two captures
docker exec -it cf-kali sh -c "echo '--- connect (-sT) ---'; tshark -r /tmp/scan.pcap -c 8; \
  echo '--- syn (-sS) ---'; tshark -r /tmp/syn.pcap -c 8"
```
- Look at an **open** port in each: `-sT` shows the full 3-way handshake; `-sS` shows `SYN → SYN,ACK → RST` — the handshake is never finished. Write down, in `notes.md`, **why** the half-open version is stealthier and **what a defender would see differently** in each case. (Hint: a completed connection is more likely to reach an application's own logs.)

---

## Part D — Detect & fix (Fri)

### Detect the scan from the target's side
```bash
docker exec -it cf-target sh -c "apt install -y tcpdump >/dev/null 2>&1; \
  timeout 30 tcpdump -nn -i eth0 'tcp[tcpflags] & (tcp-syn|tcp-ack) == tcp-syn' \
  | sed -E 's/.* IP ([0-9.]+)\\.[0-9]+ >.*/\\1/' | sort | uniq -c | sort -rn | head"
```
Run this, then re-run a scan from Kali in another shell while it captures.
- `timeout 30` — capture for 30 seconds then stop on its own.
- `-nn` — don't resolve names/ports (faster, clearer).
- `'tcp[tcpflags] & (tcp-syn|tcp-ack) == tcp-syn'` — match packets where **only the SYN flag** is set (i.e. *initial* connection attempts) and **not** SYN,ACK replies. This is the fingerprint of a scan: many first-contact SYNs.
- `sed -E 's/… ([0-9.]+)\.[0-9]+ >…/\1/'` — pull just the **source IP** out of each tcpdump line (dropping the port), so we can count per host. (The original draft counted `IP.port`, so every packet looked unique — this fixes it.)
- `sort | uniq -c | sort -rn | head` — count and rank. **One source IP with a big count = a scanner.** That one IP is `cf-kali`.

### Fix / harden — reduce surface and rate-limit
```bash
docker exec -it cf-target sh -c "apt install -y nftables >/dev/null 2>&1; \
  echo 'Concept only in a container: default-deny inbound, allow established, rate-limit new SYNs'"
```
Containers don't own a full firewall the way a VM does, so treat this as a **design exercise**, not just commands. In `notes.md`, write the policy you *would* apply on a real host or management plane:
1. **Default-deny** inbound; allow only the ports the service needs (here, 22).
2. **Allow established/related** traffic back through.
3. **Rate-limit new SYNs** per source so a scan trips a threshold.
Then connect it to your world: how is this the same policy you'd design for a device's management plane, and where would the detection rule live?

### Fully-isolated variant (optional, ties back to theory)
```bash
docker network create --driver bridge --internal cf-lab-airgap
```
- `--internal` — same as `cf-lab-net` **but with no outbound internet** either. Move a target onto this once its tools are installed and it is genuinely air-gapped. This is the true "host-only, no internet" from the theory.

## Cleanup
```bash
docker rm -f cf-kali cf-target
docker network rm cf-lab-net
# keep the snapshot image (cf-target:clean) if you want to re-run the target instantly
```
- `docker rm -f` — force-remove the containers (stops and deletes them).
- `docker network rm` — delete the lab network.
- Rebuilding next time is seconds — that disposability *is* the point.

## What "done" looks like this week
- Two boxes up on `cf-lab-net`, pinging each other by name.
- `docker port cf-target` prints nothing (isolation proven).
- You captured a scan and can point to the handshake that says "port 22 is open".
- You can explain `-sT` vs `-sS` from a defender's view.
- You saved a snapshot with `docker commit` and know how to air-gap with `--internal`.
