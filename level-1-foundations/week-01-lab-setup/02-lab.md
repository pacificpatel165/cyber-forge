# Week 1: Build and isolate the lab — Lab

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> [!IMPORTANT]
> **Start clean, even if you jumped straight to this week.**
> **You need:** Docker (WSL integration on). Nothing from earlier weeks.
> From the repo folder, list leftovers from any week, then remove them:
> ```bash
> bash tools/lab-reset.sh          # lists only
> bash tools/lab-reset.sh --yes    # removes what was listed
> ```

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

## Running the lab day-to-day (start / stop / reset)
Part A **builds** the lab from scratch (first run). On later days you don't rebuild — you just start what's already there. Docker stops every container when Docker Desktop / WSL / the PC restarts, so after a reboot your boxes show as **Exited**, not gone — `docker start` brings them back. These are the only commands you need between sessions:

```bash
# START — create the network if it's missing, then start the two containers.
#         The `|| { ... }` block only runs if `docker start` fails (i.e. the
#         containers were removed), recreating them from your images.
docker network inspect cf-lab-net >/dev/null 2>&1 || docker network create --driver bridge cf-lab-net
docker start cf-target cf-kali 2>/dev/null || {
  docker run -d  --name cf-target --label com.docker.compose.project=cyber-forge --label com.docker.compose.service=week-01-lab-setup --network cf-lab-net --cap-add=NET_ADMIN cf-target:clean sh -c "mkdir -p /run/sshd && /usr/sbin/sshd && sleep infinity"
  docker run -dit --name cf-kali --label com.docker.compose.project=cyber-forge --label com.docker.compose.service=week-01-lab-setup --network cf-lab-net --cap-add=NET_ADMIN --cap-add=NET_RAW cf-kali:clean bash
}
docker ps

# STOP — stop but KEEP the containers, so next time `docker start` just works.
docker stop cf-kali cf-target

# RESET — full teardown for a clean slate (Part A then rebuilds it from nothing).
docker rm -f cf-kali cf-target && docker network rm cf-lab-net
```
- `cf-target:clean` and `cf-kali:clean` are the images you froze with `docker commit` (Part A), so recreating both boxes is instant **with their tools intact**. If you skipped the `cf-kali:clean` commit, recreate will pull the bare `kalilinux/kali-rolling` and you'll have lost nmap/tcpdump/etc — so commit it once and re-commit after adding tools.
- `--cap-add=NET_ADMIN --cap-add=NET_RAW` on cf-kali give nmap its raw-socket privileges up front, so you never need `setcap` again.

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
docker run -d --name cf-target --label com.docker.compose.project=cyber-forge --label com.docker.compose.service=week-01-lab-setup --network cf-lab-net --cap-add=NET_ADMIN ubuntu:22.04 bash -c \
  "apt update && apt install -y openssh-server iproute2 tcpdump nftables && mkdir -p /run/sshd && \
   echo 'root:labpass' | chpasswd && \
   sed -i 's/#\?PermitRootLogin.*/PermitRootLogin yes/' /etc/ssh/sshd_config && \
   /usr/sbin/sshd && sleep infinity"
```
- `docker run -d` — run a container in the background (**d**etached).
- `--name cf-target` — name it so we can refer to it.
- `--network cf-lab-net` — attach it to our lab network.
- `ubuntu:22.04` — the image (Ubuntu 22.04). Debian-based, so `apt` works.
- `bash -c "…"` — the command the container runs. It installs **everything cf-target needs for the whole week, up front** — `openssh-server` (the service), `iproute2` (`ss`), `tcpdump` (Part D capture), `nftables` (Part D firewall) — then sets root's password to `labpass`, allows root SSH login (lab only!), and starts **`sshd` as a background service** followed by **`sleep infinity`** as the container's foreground process. No mid-lab `apt install` later.
- **Why `sshd && sleep infinity` and not `sshd -D`?** Not about stoppability (`service ssh stop` can stop `sshd -D` too) — it's about **PID 1**. A container lives exactly as long as its PID 1, so if `sshd -D` *is* PID 1, stopping SSH by any means kills PID 1 → the whole box exits → scan shows *host down*, not *closed*. `sleep infinity` is a PID 1 that **isn't** the service, so sshd runs beside it and can be stopped/started while the box stays up — which is what makes the "stop the service → port goes `closed`" demo (practice Drill 3) work. (If "stop SSH = stop the box" is acceptable, `sshd -D` as PID 1 is the fine, standard single-service pattern; you'd `docker stop/start` instead.)
- **Managing the service:** use the normal Ubuntu command — `docker exec cf-target service ssh stop` / `service ssh start` / `service ssh status`. Note **`systemctl` does NOT work in a container** (no systemd running as PID 1 → *"System has not been booted with systemd…"*); `service` works because it falls back to the SysV script `/etc/init.d/ssh`. Process-level alternative that always works: `pkill sshd` / `/usr/sbin/sshd`.
- `--cap-add=NET_ADMIN` — lets the target run a real firewall (nftables) in Part D's harden step. Without it, `nft` can't modify the kernel's netfilter and the defence can't be applied.
- Result: a real service listening on **port 22** — something for the scanner to find. (First start takes ~30s while apt installs; check with `docker logs cf-target`.)

> **Already have an older cf-target?** If it was built before this line, add the two new tools once and re-freeze the image so a recreate keeps them:
> `docker exec -it cf-target apt install -y tcpdump nftables && docker commit cf-target cf-target:clean`

```bash
# 3) Start the ATTACKER: Kali, kept running so you can exec into it
docker run -dit --name cf-kali --label com.docker.compose.project=cyber-forge --label com.docker.compose.service=week-01-lab-setup --network cf-lab-net kalilinux/kali-rolling bash
```
- `-dit` = `-d` (detached) + `-i` (keep **i**nput open) + `-t` (give it a **t**ty). Together they keep the container alive with an interactive shell you can enter later.
- `kalilinux/kali-rolling` — the official Kali image (rolling release).
- `bash` — the process it runs (a shell).

```bash
# 4) Install the tools you need inside Kali (first run only — the base image is minimal)
docker exec -it cf-kali bash -c "apt update && DEBIAN_FRONTEND=noninteractive apt install -y adduser iputils-ping nmap tcpdump iproute2 dnsutils tshark curl procps"

# 5) Freeze Kali-with-tools as an image, so a teardown/recreate keeps the toolkit
docker commit cf-kali cf-kali:clean
```
- `docker exec -it cf-kali` — run a command **inside** the already-running `cf-kali`.
- `DEBIAN_FRONTEND=noninteractive` — tells apt no human will answer prompts (silences the `debconf: unable to initialize frontend: Dialog` warnings).
- The tools: `adduser` (provides `addgroup`, without which `tshark`/`wireshark-common` fails to configure), `iputils-ping` (the `ping` command — plain `ping` is a virtual package apt won't auto-pick), `nmap` (scanner), `tcpdump` (capture), `iproute2` (`ip` command), `dnsutils` (`dig`/`nslookup`; installs as `bind9-dnsutils`), `tshark` (Wireshark's CLI, to read captures), `curl` (for web labs later), `procps` (provides `pkill`/`ps`, used to stop the capture).
- `docker commit cf-kali cf-kali:clean` — **important:** the lifecycle START block recreates cf-kali from an image. The base `kalilinux/kali-rolling` image has **no tools**, so if you tear down and recreate without this, `nmap`/`tcpdump`/`pkill` are gone again. Freezing `cf-kali:clean` (just like `cf-target:clean`) means a recreate brings the toolkit back. Re-run this commit whenever you add tools you want to keep.

> **If `nmap` prints `exec: /usr/lib/nmap/nmap: Operation not permitted`:** the Kali nmap binary carries file capabilities a default Docker container can't apply. Strip them once (you're root in the container, so nmap keeps the privileges it needs):
> ```bash
> docker exec -it cf-kali setcap -r /usr/lib/nmap/nmap
> ```
> Alternatively, recreate cf-kali with `--cap-add=NET_ADMIN --cap-add=NET_RAW` on its `docker run` line.

### Confirm the two boxes can see each other
```bash
docker exec -it cf-kali bash -c "ip -brief addr; ping -c2 cf-target"
```
- `ip -brief addr` — show this container's interfaces/IPs in one tidy line each.
- `ping -c2 cf-target` — send 2 pings to the target **by name** (Docker's built-in DNS resolves `cf-target` to its IP on the lab network). Two replies = they can reach each other. That is your attack network, working.

```bash
# See the network and who is on it, with their IPs
docker network inspect cf-lab-net --format '{{range .Containers}}{{.Name}} = {{.IPv4Address}}{{"\n"}}{{end}}'

# See the subnet and gateway (the bridge IP = every container's default gateway)
docker network inspect cf-lab-net --format '{{range .IPAM.Config}}{{.Subnet}} gw={{.Gateway}}{{end}}'
```
- `docker network inspect` — dump details of the network.
- `--format '…'` — a Go template that prints only the fields you ask for instead of the full JSON. The first prints `name = IP` per container; the second prints the subnet and `gw=<gateway>` — the bridge's own address (`172.18.0.1`, the `.1` of the subnet), which is the default gateway for both boxes.

---

## Part B — Intermediate (Wed): prove isolation, then capture your first scan

### Prove nothing is exposed to your LAN
```bash
docker port cf-target        # expect: no output
```
- `docker port` lists ports **published** from the container to your host/LAN. We published none, so it prints nothing. **Empty output = your LAN cannot reach the target.** Good.

> Note on isolation: a normal bridge still lets the *container* reach **out** to the internet (that's how apt worked). `docker port` being empty proves the reverse direction — the LAN can't reach **in**. For a fully offline target you'd create the network with `--internal` (see Part D), but then you must install tools *before* isolating.

### Three different "ports" views — don't confuse them
`docker port` is **not** a scanner and **not** a "what's listening" command — that's why it showed nothing for a target that clearly has sshd running. There are three distinct vantage points, and you need the right one:

```bash
# 1) PUBLISHED mappings (container port -> host/LAN, from `-p`). We used none, so it's empty.
docker port cf-target

# 2) LISTENING sockets INSIDE a box (what's actually open on that host). Run ss in the container:
docker exec -it cf-target ss -tlnp     # -> LISTEN 0.0.0.0:22 (sshd)  = port 22 open, as you expected
docker exec -it cf-kali   ss -tlnp     # -> only 127.0.0.11:xxxxx (Docker's DNS) = no reachable service

# 3) REACHABLE over the network (what the attacker can see). Scan from Kali:
docker exec -it cf-kali nmap -sT -p1-1000 cf-target   # -> 22/tcp open
```
- `docker port` = the host-publishing layer only. Empty = not exposed to your LAN. It never reflects services *inside* the container.
- `ss -tlnp` (inside a container) = the truth about what that host is listening on. `-t` TCP, `-l` listening, `-n` numeric, `-p` process. This is where you *see* port 22 open on cf-target.
- **`ss: not found`?** `ss` ships in the `iproute2` package, which the minimal Ubuntu target didn't have until we added it above. If your target predates that change, install it once: `docker exec -it cf-target apt install -y iproute2` (then re-run `ss -tlnp`). To make it permanent, re-freeze the image: `docker commit cf-target cf-target:clean`.
- On cf-kali, `ss` shows only `127.0.0.11:xxxxx` — that's **Docker's embedded DNS resolver**, bound to loopback inside the container. It's not reachable from other containers, so cf-kali still has **no open ports** from the network's point of view (which is why scanning the attacker finds nothing).
- `nmap` (from Kali) = what's reachable across the wire — the attacker's view, which agrees with cf-target's `ss`.

So your instinct was right: 22 **is** open and listening on cf-target. You just have to look with `ss` (or `nmap`), not `docker port`.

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
- `nmap -sT` — the `-s` flag picks the **s**can type; `T` = **T**CP **connect** scan. nmap asks the OS to fully `connect()` to each port, completing the whole 3-way handshake (`SYN → SYN,ACK → ACK`), then closes it. No special privileges needed (ordinary sockets), but because it *completes* the connection it's noisier — the target's application/OS is more likely to log it. In nmap's summary, closed ports read `(conn-refused)` here, because the OS `connect()` returned "connection refused."
- `-p1-1000` — scan ports 1–1000.
- You should see `22/tcp open ssh`. That is the sshd you started on the target.

```bash
# Stop the capture and read the first packets
docker exec -it cf-kali pkill tcpdump
docker exec -it cf-kali tshark -r /tmp/scan.pcap -c 20
```
- `pkill tcpdump` — stop the capture. (Needs `procps`; if you see `pkill: not found`, install it or stop tcpdump another way — the capture file is already written, so a missed `pkill` is harmless.)
- `tshark -r /tmp/scan.pcap` — **r**ead the saved capture; `-c 20` = show only the **first 20 packets**. Drop `-c 20` to see them all (a 1000-port scan is ~2000 packets). `-c` limits the *display*, not the scan.
- What you're looking at: on an **open** port you'll see `SYN → SYN,ACK → ACK` (the handshake completes). On a **closed** port you'll see `SYN → RST,ACK`. You know TCP state machines cold — here you're watching a scanner drive them.
- **The tear-down (`RST,ACK` from the *attacker*).** A few packets after the port-22 handshake you'll see the scanner send `44012 → 22 [RST, ACK]`. That's nmap **abruptly closing** the connection it just opened: a `-sT` (connect) scan finishes the full 3-way handshake to confirm "open," then has nothing to say, so it resets the socket instead of a polite `FIN` close (faster, and it skips `TIME_WAIT`). So for `-sT`, an open port looks like `SYN → SYN,ACK → ACK → … → RST,ACK`. This is the key difference from `-sS` (Part C), where nmap sends the `RST` *instead of* the final `ACK` — it never establishes the connection at all, which is why SYN scan is stealthier.
- **`tshark … appears to have been cut short in the middle of a packet`** is a harmless warning: tcpdump was killed while writing the last record, so the final packet is incomplete. tshark still reads every complete packet before it. To avoid it, stop tcpdump with a clean signal (`kill -INT`/`timeout` rather than `kill -9`), or just ignore it.

### Post-mortem: read the capture like a defender
The whole point of a `.pcap` is that you can answer questions from it *after the fact* — exactly what a blue team does with an incident capture. Useful filters (`-Y` is a display filter):

```bash
# Every port that answered OPEN (its SYN,ACK reply) — the source port of each line IS the open port
docker exec -it cf-kali tshark -r /tmp/scan.pcap -Y "tcp.flags.syn==1 && tcp.flags.ack==1" -T fields -e tcp.srcport
# Only the port-22 conversation (the SSH handshake), start to finish
docker exec -it cf-kali tshark -r /tmp/scan.pcap -Y "tcp.port==22"
# Every CLOSED port (a RST reply)
docker exec -it cf-kali tshark -r /tmp/scan.pcap -Y "tcp.flags.reset==1"
# How many packets total (proves the scan hit far more than the 20 you displayed)
docker exec -it cf-kali sh -c "tshark -r /tmp/scan.pcap | wc -l"
```
- **Open = SYN,ACK.** The single most useful filter above is the first one: it lists every port whose reply had *both* SYN and ACK set — that reply only comes from a service that is listening. On this target that's just `22`.
- **Closed = RST,ACK.** A reset means "nothing here." **No reply at all** would mean *filtered* (a firewall silently dropping) — a third outcome worth knowing.
- **Scan order is randomised.** nmap probes ports in parallel and shuffles the order, which is why you'll see 23, 443, 135, 995, 53, 445, 22, 110… rather than 1, 2, 3. That shuffling is itself a scan fingerprint a defender learns to spot.

---

## Part C — Advanced (Thu): a stealthier scan, and read the difference

```bash
# Capture a SYN (half-open) scan this time
docker exec -d cf-kali sh -c "tcpdump -i eth0 -w /tmp/syn.pcap host cf-target"
sleep 1
docker exec -it cf-kali nmap -sS -p1-1000 cf-target
docker exec -it cf-kali pkill tcpdump
```
- `nmap -sS` — `S` = **S**YN scan (a.k.a. half-open / "stealth"), and it's nmap's default when run with privileges. Instead of the OS `connect()`, nmap crafts **raw packets**: it sends a `SYN`; if it gets `SYN,ACK` the port is **open**, and nmap replies with `RST` *instead of* the final `ACK` — so the handshake never completes. A `RST` back means **closed**. Faster and quieter (an app that only logs *completed* connections may never see it). Needs raw-socket privilege — the Kali container runs as root (and we added `--cap-add=NET_RAW`), so it works; if it ever silently falls back to `-sT`, that privilege was lost. In nmap's summary, closed ports read `(reset)` here, because nmap read the raw `RST` directly (vs `-sT`'s `conn-refused`).

> **`-sT` vs `-sS` — the real Part B → Part C difference:**
> - `-sT` (connect): `SYN → SYN,ACK → ACK` … then `RST` to tear down. Fully connects → louder, no root needed. Closed = `conn-refused`.
> - `-sS` (SYN/half-open): `SYN → SYN,ACK → RST` (never sends the ACK). Never connects → quieter, needs root/CAP_NET_RAW. Closed = `reset`.
> Same verdict ("22 open"), different mechanism — and you can tell which ran just from nmap's `Not shown: 999 closed tcp ports (...)` label. Other scan types you'll meet: `-sU` (UDP), `-sn` (host-discovery only, no port scan — the ping sweep), `-sA` (ACK, for firewall rule mapping), `-sN/-sF/-sX` (null/FIN/Xmas stealth variants).

```bash
# Compare the two captures
docker exec -it cf-kali sh -c "echo '--- connect (-sT) ---'; tshark -r /tmp/scan.pcap -c 8; \
  echo '--- syn (-sS) ---'; tshark -r /tmp/syn.pcap -c 8"
```
- Look at an **open** port in each: `-sT` shows the full 3-way handshake; `-sS` shows `SYN → SYN,ACK → RST` — the handshake is never finished. Write down, in `notes.md`, **why** the half-open version is stealthier and **what a defender would see differently** in each case. (Hint: a completed connection is more likely to reach an application's own logs.)

---

## Part D — Detect & fix, like a defender (Fri)

### Detect the scan from the target's side
```bash
docker exec -it cf-target sh -c "\
  timeout 30 tcpdump -nn -i eth0 'tcp[tcpflags] & (tcp-syn|tcp-ack) == tcp-syn' \
  | sed -E 's/.* IP ([0-9.]+)\\.[0-9]+ >.*/\\1/' | sort | uniq -c | sort -rn | head"
```
This runs on **cf-target** (the defender's side) and **blocks for 30 seconds** while it captures. You have to make the scan happen *during* that window, so you need **two shells**:

- **Shell 1 — cf-target (the detector):** run the command above. It sits capturing for 30s.
- **Shell 2 — cf-kali (the attacker):** within those 30s, fire the scan that Shell 1 is meant to catch:
  ```bash
  docker exec -it cf-kali nmap -sT -p1-1000 cf-target      # or -sS
  ```
When the 30s elapse, Shell 1 prints its result.

What the command does, flag by flag:
- `timeout 30` — capture for 30 seconds, then stop on its own.
- `-nn` — don't resolve names/ports (faster, clearer).
- `'tcp[tcpflags] & (tcp-syn|tcp-ack) == tcp-syn'` — match packets where **only the SYN flag** is set (i.e. *initial* connection attempts) and **not** SYN,ACK replies. This is the fingerprint of a scan: many first-contact SYNs.
- `sed -E 's/… ([0-9.]+)\.[0-9]+ >…/\1/'` — pull just the **source IP** out of each tcpdump line (dropping the port), so we can count per host. (The original draft counted `IP.port`, so every packet looked unique — this fixes it.)
- `sort | uniq -c | sort -rn | head` — count and rank.

**How to validate the output.** You should see essentially one dominant line, e.g. (from a real run this session):
```
   1000 172.18.0.2      <- the attacker's IP (cf-kali). YOURS MAY DIFFER — see note below.
      1
```
- The **source IP is the attacker's — cf-kali**, and **never cf-target's own IP** — the detector runs *on* cf-target and logs the scan SYNs *arriving from* the scanner, so the IP you see is whoever is knocking.
- **Don't memorise `.2` or `.3`.** Container IPs are pool-assigned at creation and **swap between sessions**: this run cf-kali got `172.18.0.2` and cf-target `172.18.0.3`; a previous run was the reverse. Always look them up rather than assume:
  - `docker network inspect cf-lab-net` — lists every container with its IP (see both at once), or
  - `docker exec -it cf-kali hostname -I` — just cf-kali's.
  Whatever cf-kali's IP is right now, *that's* the number the detector prints.
- The **count (~1000)** ≈ the number of ports the scan touched — a burst of first-contact SYNs in seconds. (A `-p1-1000` scan → ~1000 SYNs; the stray `1` is a lone unrelated packet.)
- **That single high-count line from one source IP *is* the detection.** Normal traffic looks nothing like it: one SSH login = 1 SYN; a `ping` is ICMP (no SYN at all, so it never appears). Hundreds of SYNs from one host in a short window = a port scan.
- **No output at all?** No scan ran inside the 30s window — restart Shell 1 and fire Shell 2 faster.

**One-shell variant** (capture to a file, scan, then read — no two-terminal timing race):
```bash
docker exec -d  cf-target sh -c "timeout 15 tcpdump -nn -i eth0 -w /tmp/detect.pcap 'tcp[tcpflags] & (tcp-syn|tcp-ack) == tcp-syn'"
sleep 1
docker exec -it cf-kali nmap -sT -p1-1000 cf-target
sleep 2
docker exec -it cf-target sh -c "tcpdump -nn -r /tmp/detect.pcap 2>/dev/null | sed -E 's/.* IP ([0-9.]+)\\.[0-9]+ >.*/\\1/' | sort | uniq -c | sort -rn | head"
```

### Fix / harden — apply a control, then immediately test it
A container **can** run a real firewall if it has the `NET_ADMIN` capability (we gave cf-target `--cap-add=NET_ADMIN` for exactly this). We do it in two steps, and **each step is apply-then-validate in one place** — you never trust a control until you've re-attacked and seen the result change. Step 1 gives a clean on/off you can see with a single probe; Step 2 is the realistic production control.

#### Step 1 — plain drop on 22 (the clean demo)
This drops *every* new SYN to port 22, no exceptions.

**Apply it:**
```bash
docker exec -it cf-target sh -c "\
  nft flush ruleset; \
  nft add table inet filter; \
  nft add chain inet filter input '{ type filter hook input priority 0; policy accept; }'; \
  nft add rule inet filter input tcp dport 22 drop; \
  nft list ruleset"
```
- **`policy accept`** — everything is allowed by default; we only add one *deny*.
- **`tcp dport 22 drop`** — any packet to port 22 is silently dropped (no reply). sshd never gets a chance to answer.

**Try it / validate — a clean `open → filtered`:**
```bash
# BEFORE (baseline): 22 answers, closed ports RST
docker exec -it cf-kali nmap -sT -p1-1000 cf-target
#   22/tcp open ssh   ·   Not shown: 999 closed tcp ports (conn-refused)

# ...apply the drop rule above, then RE-ATTACK the same way:
docker exec -it cf-kali nmap -sT -p1-1000 cf-target      # (or -sS)
#   22/tcp filtered ssh   <- no reply = the SYN was dropped
```
- **Port 22 flips `open` → `filtered`** — `filtered` means nmap got **no reply**; the firewall dropped the SYN instead of sshd answering `SYN,ACK`. That change *is* the proof. (Add `-Pn` if nmap otherwise calls the host down once inbound is filtered.)
- **Undo → baseline returns:** `docker exec -it cf-target nft flush ruleset`, scan again → 22 is **`open`** once more. Getting the original behaviour back proves the *only* thing that changed was your control — a clean experiment.

#### Step 2 — the realistic control: rate-limit new SSH
In production you don't hard-block SSH — you *keep it open for real logins* but throttle a flood.

**Apply it:**
```bash
docker exec -it cf-target sh -c "\
  nft flush ruleset; \
  nft add table inet filter; \
  nft add chain inet filter input '{ type filter hook input priority 0; policy accept; }'; \
  nft add rule inet filter input ct state established,related accept; \
  nft add rule inet filter input tcp dport 22 ct state new limit rate 3/minute accept; \
  nft add rule inet filter input tcp dport 22 ct state new counter drop; \
  nft list ruleset"
```
- **allow established/related** — replies to connections *you* started still come back.
- **rate-limit new SSH** — at most 3 new connections/minute are accepted...
- **...but with an implicit *burst of 5*.** The gotcha: `limit rate 3/minute` lets the **first 5** new connections through before throttling. A `-p22` scan sends only **one** SYN per run, so your first handful of single-port probes all land inside the burst and show **`open`** — the rule is working, you just haven't given it enough traffic to trip.

**Try it / validate — generate *volume*, then watch the counter:**
```bash
# hammer port 22 with many new connections:
for i in $(seq 12); do docker exec cf-kali nmap -sS -Pn -p22 cf-target >/dev/null; done
docker exec -it cf-target nft list ruleset      # the 'counter' on the drop rule is now > 0
#   ... tcp dport 22 ct state new counter packets 14 bytes 616 drop
```
- A single `-p22` scan showing `open` is **expected, not a failure** — that's the burst. Volume is what trips it.
- The **first ~5** connections are accepted (burst); after that the drop **counter** climbs and further probes come back `filtered`. **A non-zero drop counter is the proof** the rate-limit is in force — more reliable than the `open`/`filtered` label, which depends on where in the burst your probe landed.
- **Why not use the rate-limit for the clean demo?** Its whole point is to *allow some traffic*, so it can't give a crisp on/off for one probe. Plain drop proves enforcement; the counter proves throttling.

That's the learning loop's last two beats made real: you **broke** it (scanned), **detected** it (the SYN-count rule), **fixed** it (nftables), and **proved the fix** — Step 1 shows `open → filtered`, Step 2 shows a climbing drop counter. "Prove the fix" is the step most people skip — an untested defence is a hope, not a control.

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
