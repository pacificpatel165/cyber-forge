# Week 1: Build and isolate the lab — My notes & reference

> Two parts: **your own capture** (top — write in your own words) and a **maintained command / troubleshooting reference** (bottom — kept current by Claude from our sessions). When you add personal notes up top, send them over and they'll be merged, since this file is pushed from the Windows copy.

## My capture

### What I learned

### The three network modes (in my own words)
- NAT:
- Host-only:
- Bridged:

### What broke / gotchas

### Commands to remember

### My detection reasoning (the firewall policy I'd design)

### Follow-ups / questions for next week

---

# 🔧 Command & troubleshooting reference (Week 1)

Built from our working sessions. Everything runs on the WSL2 host unless it starts with `docker exec` (runs *inside* a container).

## 1. Lab lifecycle — start / stop / reset

```bash
# START — make the network if missing, then start (or recreate) both boxes
docker network inspect cf-lab-net >/dev/null 2>&1 || docker network create --driver bridge cf-lab-net
docker start cf-target cf-kali 2>/dev/null || {
  docker run -d  --name cf-target --network cf-lab-net --cap-add=NET_ADMIN cf-target:clean sh -c "mkdir -p /run/sshd && /usr/sbin/sshd && sleep infinity"
  docker run -dit --name cf-kali  --network cf-lab-net --cap-add=NET_ADMIN --cap-add=NET_RAW cf-kali:clean bash
}
docker ps

# STOP — keep the containers (start them again tomorrow)
docker stop cf-kali cf-target

# RESET — full teardown, clean slate
docker rm -f cf-kali cf-target && docker network rm cf-lab-net
```
- Containers go **Exited** (not gone) when Docker/WSL/PC restarts — `docker start` brings them back.
- `>/dev/null 2>&1` throws away all output; only the **exit code** is used by `||` ("if inspect fails → create"). `bridge` is the default driver, so `--driver bridge` is optional but kept for clarity.
- Recreate cf-target with `--cap-add=NET_ADMIN` (Part D firewall) and cf-kali from **`cf-kali:clean`** (tools intact), not the bare base image.
- **sshd is a stoppable service**, not PID 1: the box is held up by `sleep infinity`, sshd runs beside it. Stop/start it *without* recreating the container:
  - Ubuntu way: `docker exec cf-target service ssh stop` → 22 `closed`; `service ssh start` → `open`. (`service ssh status` to check.)
  - Always-works way: `docker exec cf-target pkill sshd` / `docker exec cf-target /usr/sbin/sshd`.
  - **`systemctl` does NOT work in a container** — no systemd as PID 1 (*"System has not been booted with systemd…"*). `service` works by falling back to `/etc/init.d/ssh`. Core "a container is not a VM / runs one process, no init" lesson.
  - **Why `sleep infinity` at all?** Not because sshd can't be stopped otherwise — `service ssh stop` can stop even `sshd -D`. It's about **PID 1**: a container lives exactly as long as its PID 1. If `sshd -D` is PID 1, stopping it (any method) kills PID 1 → the whole container exits → scan shows *host down*, not *closed*. `sleep infinity` is just a PID 1 that **isn't** the service, so sshd can come/go while the box stays up. Rule: *don't make the thing you want to stop be PID 1.* (If "stop SSH = stop the box" is acceptable, `sshd -D` as PID 1 is fine — the standard single-service pattern, often with `tini` — and you `docker stop/start` instead.)

## 2. First-time build (from scratch)

```bash
# network
docker network create --driver bridge cf-lab-net

# target: Ubuntu running sshd on :22 (iproute2 so `ss` works; NET_ADMIN so nftables works in Part D)
# sshd runs as a *service* beside `sleep infinity` (the PID-1 keep-alive) so it can be stopped/started.
docker run -d --name cf-target --network cf-lab-net --cap-add=NET_ADMIN ubuntu:22.04 bash -c \
  "apt update && apt install -y openssh-server iproute2 tcpdump nftables && mkdir -p /run/sshd && \
   echo 'root:labpass' | chpasswd && \
   sed -i 's/#\?PermitRootLogin.*/PermitRootLogin yes/' /etc/ssh/sshd_config && /usr/sbin/sshd && sleep infinity"

# attacker: Kali, kept alive
docker run -dit --name cf-kali --network cf-lab-net --cap-add=NET_ADMIN --cap-add=NET_RAW kalilinux/kali-rolling bash

# toolkit inside Kali (one line, covers every gotcha we hit)
docker exec -it cf-kali bash -c "apt update && DEBIAN_FRONTEND=noninteractive apt install -y adduser iputils-ping nmap tcpdump iproute2 dnsutils tshark curl procps"

# freeze BOTH configured boxes as snapshot images (so a teardown/recreate keeps their tools)
docker commit cf-target cf-target:clean
docker commit cf-kali  cf-kali:clean     # lifecycle START recreates cf-kali from this, NOT the bare base image
```
> The lifecycle START (§1) recreates cf-kali from `cf-kali:clean`. If you only ever recreate from `kalilinux/kali-rolling`, the box comes back with **no tools** (that's why `pkill`/`nmap` can vanish after a teardown). Re-run `docker commit cf-kali cf-kali:clean` whenever you add tools worth keeping.

## 3. run vs exec (memorise this)

- `docker run <image> …` = **create a NEW container** from an image (new random name unless you `--name`). Running it by mistake spawns a stray box.
- `docker exec -it <container> <cmd>` = run a command **inside an existing running** container. This is what you want for poking at cf-target / cf-kali.
- `docker run --rm -it <image> bash` = throwaway container that auto-deletes on exit (won't leave a stray).
- Detach from an attached container **without** stopping it: **Ctrl-P Ctrl-Q** (not Ctrl-C).
- Kill a stray: `docker rm -f <name|id>` · list stopped: `docker ps -a` · clean all stopped: `docker container prune`.

## 4. Inspect the network

```bash
# FULL picture — subnet, gateway, and every container's IP + MAC in one JSON dump.
# This is the source of truth for "which IP is cf-kali vs cf-target THIS session".
docker network inspect cf-lab-net
#   look at .IPAM.Config[].Subnet / .Gateway  and  .Containers{}.Name / .IPv4Address / .MacAddress

# same info, trimmed to just the lines you want:
docker network inspect cf-lab-net --format '{{range .Containers}}{{.Name}} = {{.IPv4Address}}{{"\n"}}{{end}}'
docker network inspect cf-lab-net --format '{{range .IPAM.Config}}{{.Subnet}} gw={{.Gateway}}{{end}}'
# a container's own routing table / DNS
docker exec -it cf-kali ip route                 # default via 172.18.0.1 dev eth0
docker exec -it cf-target cat /etc/resolv.conf   # nameserver 127.0.0.11 (Docker embedded DNS)
```
- **IPs are pool-assigned at creation and SWAP between sessions** (one run cf-kali=`.2`/cf-target=`.3`, the next reversed). Never hard-code `.2`/`.3` — read them from `docker network inspect` each session. The gateway (`.1`) is stable = the bridge = every container's default route.
- Same-subnet traffic (cf-kali ↔ cf-target) is **switched** directly across the bridge, not routed via the gateway. Tell: `ttl=64` in ping replies = **0 router hops**. Off-subnet (internet) goes via `172.18.0.1`, which NATs it out.

## 5. See open / listening ports — three different views

```bash
# 1) PUBLISHED host<->container mappings (from -p). We used none, so empty. NOT a scanner.
docker port cf-target

# 2) LISTENING sockets INSIDE a box (the real "open ports"):
docker exec -it cf-target ss -tlnp   # LISTEN 0.0.0.0:22 (sshd) + [::]:22  = port 22 open
docker exec -it cf-kali   ss -tlnp   # only 127.0.0.11:xxxxx (Docker DNS) = no reachable service

# 3) REACHABLE across the network (attacker's view):
docker exec -it cf-kali nmap -sT -p1-1000 cf-target   # 22/tcp open
```
- `ss` flags: `-t` TCP, `-l` listening, `-n` numeric, `-p` process.
- On a LISTEN row: **Recv-Q** = connections waiting to be `accept()`ed; **Send-Q** = the `listen()` backlog size (not bytes).
- `0.0.0.0:22` = all IPv4, `[::]:22` = all IPv6 (sshd opens both — two sockets, fd 3 and fd 4, same pid). Bound to `0.0.0.0`/`[::]` = network-reachable = attack surface; bound to `127.x`/`::1` = local-only.

## 6. Capture & read packets

```bash
# capture inside Kali (detached), then scan, then stop
docker exec -d  cf-kali sh -c "tcpdump -i eth0 -w /tmp/scan.pcap host cf-target"; sleep 1
docker exec -it cf-kali nmap -sT -p1-1000 cf-target
docker exec -it cf-kali pkill tcpdump

# read it (tshark + the pcap live INSIDE cf-kali — must use docker exec)
docker exec -it cf-kali tshark -r /tmp/scan.pcap                # all packets
docker exec -it cf-kali sh -c "tshark -r /tmp/scan.pcap | wc -l"   # total count
docker exec -it cf-kali tshark -r /tmp/scan.pcap -Y "tcp.flags.syn==1 && tcp.flags.ack==1" -T fields -e tcp.srcport  # open ports
docker exec -it cf-kali tshark -r /tmp/scan.pcap -Y "tcp.port==22"           # the SSH conversation
docker exec -it cf-kali tshark -r /tmp/scan.pcap -Y "tcp.flags.reset==1"     # closed ports (RST)
```
- **`-s` = scan type**; the letter picks the technique. `-sT` = **T**CP connect (uses OS `connect()`, no root, noisier); `-sS` = **S**YN/half-open (raw packets, needs root/CAP_NET_RAW, stealthier, nmap's default as root). Others: `-sU` UDP, `-sn` host-discovery only (ping sweep), `-sA` ACK (firewall mapping), `-sN/-sF/-sX` null/FIN/Xmas.
- **Open** port, `-sT`: `SYN → SYN,ACK → ACK` … then `RST,ACK` from the attacker (nmap abruptly closes the connection it just made — faster, skips TIME_WAIT).
- **Open** port, `-sS`: `SYN → SYN,ACK → RST` — nmap sends `RST` *in place of* the final ACK, so it never establishes = stealthier.
- **Closed** port: `SYN → RST,ACK`.  **Filtered**: no reply at all.
- **Tell which scan ran** from nmap's summary: `-sT` prints `Not shown: 999 closed tcp ports (conn-refused)` (OS `connect()` said refused); `-sS` prints `(reset)` (nmap read the raw RST). Same "22 open" verdict, different mechanism.
- `ttl=64` undecremented = same L2 segment (no router hop).
- **Container MAC & IP are dynamic:** Docker assigns a random MAC + a pool IP at *creation* (`docker run`) — recreate a box and it gets a new MAC and maybe a new IP (whichever starts first tends to grab `.2`). `docker start` on a stopped box keeps them. So MAC/IP are ephemeral, not identities — key detection on **behaviour** (SYN burst), not address. Pin them if needed: `docker run --ip 172.18.0.10 --mac-address 02:42:...`.
- `tshark: … cut short in the middle of a packet` = harmless; tcpdump was killed mid-write. Stop it cleanly (`timeout`/`kill -INT`) to avoid.

### Detect a scan from the TARGET's side (defender view)
The detector runs on cf-target and captures for 30s, so the scan must happen in that window → **two shells**.
```bash
# Shell 1 — cf-target: capture SYNs for 30s, count by source IP
docker exec -it cf-target sh -c "timeout 30 tcpdump -nn -i eth0 'tcp[tcpflags] & (tcp-syn|tcp-ack) == tcp-syn' \
  | sed -E 's/.* IP ([0-9.]+)\\.[0-9]+ >.*/\\1/' | sort | uniq -c | sort -rn | head"
# Shell 2 — cf-kali (within the 30s): make the noise
docker exec -it cf-kali nmap -sT -p1-1000 cf-target
```
Validate: output is ~one line like `1000 172.18.0.2` → **source IP = the attacker cf-kali**, never cf-target (the detector logs SYNs *arriving from* the scanner). **IPs swap per session** — this run cf-kali=`.2`/cf-target=`.3`, a prior run reversed — so read them, don't assume: `docker network inspect cf-lab-net` (both at once) or `docker exec -it cf-kali hostname -I`. **Count ≈ ports scanned** (`-p1-1000` → ~1000 SYNs). That one high-count source IP *is* the detection (normal = 1 SYN per SSH login; ping is ICMP, no SYN). No output = no scan ran in the window. One-shell alt: capture to `-w /tmp/detect.pcap` detached, scan, then read the file (see 02-lab.md Part D).

### Harden the target + validate the defence (needs `--cap-add=NET_ADMIN` on cf-target)
Two rules for two purposes. Use the **plain drop** to prove enforcement (clean `open → filtered`); use the **rate-limit** to model the realistic control.
```bash
# STEP 1 — plain drop on 22 (clean demo: one probe -> filtered, every time)
docker exec -it cf-target sh -c "nft flush ruleset; \
  nft add table inet filter; \
  nft add chain inet filter input '{ type filter hook input priority 0; policy accept; }'; \
  nft add rule inet filter input tcp dport 22 drop"
docker exec -it cf-kali nmap -sS -Pn -p22 cf-target      # -> 22/tcp filtered

# STEP 2 — realistic rate-limit (keep SSH open, throttle floods) + counter to watch it
docker exec -it cf-target sh -c "nft flush ruleset; \
  nft add table inet filter; \
  nft add chain inet filter input '{ type filter hook input priority 0; policy accept; }'; \
  nft add rule inet filter input ct state established,related accept; \
  nft add rule inet filter input tcp dport 22 ct state new limit rate 3/minute accept; \
  nft add rule inet filter input tcp dport 22 ct state new counter drop"
for i in $(seq 12); do docker exec cf-kali nmap -sS -Pn -p22 cf-target >/dev/null; done
docker exec -it cf-target nft list ruleset               # drop counter > 0 = throttle engaged
docker exec -it cf-target nft flush ruleset              # undo
```
**Validate = re-attack and compare (blue-team method).** Never trust a control until you've tested it:
- **Step 1 (plain drop):** `nmap -sS -Pn -p22 cf-target` **before** → `22/tcp open`; **after** → `22/tcp filtered` (no reply = SYN dropped). The `open → filtered` change proves the drop works. `flush ruleset` → back to `open` = clean experiment.
- **Step 2 (rate-limit):** a single `-p22` scan can still show `open` — that's **expected, not a failure**. `limit rate 3/minute` has an implicit **burst of 5**, so the first ~5 new connections pass before throttling starts. Prove it with *volume*: hammer 12 connections, then a non-zero **drop `counter`** is the proof (more reliable than the open/filtered label, which depends where in the burst your probe landed).
- This is the loop's last two beats: **fix it** (nftables) then **prove the fix** (re-attack + counter).

## 7. Gotchas we hit (symptom → fix)

| Symptom | Cause | Fix |
| --- | --- | --- |
| `tshark` install fails: `addgroup: not found` | minimal Kali lacks `adduser` | add `adduser` to the install line, then `dpkg --configure -a` |
| `Unable to locate package ping` | `ping` is a virtual package | install `iputils-ping` |
| `nmap: exec: /usr/lib/nmap/nmap: Operation not permitted` | file caps can't apply in default container | `docker exec -it cf-kali setcap -r /usr/lib/nmap/nmap`  **or** recreate cf-kali with `--cap-add=NET_ADMIN --cap-add=NET_RAW` |
| `pkill: not found` | `procps` missing (container predates the install, or was recreated from the bare Kali image) | `docker exec -it cf-kali apt install -y procps`; then `docker commit cf-kali cf-kali:clean` so a recreate keeps it |
| Kali tools gone after teardown/recreate | lifecycle recreated cf-kali from bare `kalilinux/kali-rolling` (no tools) | recreate from `cf-kali:clean` instead — commit it in Part A and re-commit after adding tools |
| `ss: not found` (on cf-target) | minimal Ubuntu lacks `iproute2` | `docker exec -it cf-target apt install -y iproute2` (then `docker commit cf-target cf-target:clean` to persist) |
| `tshark: command not found` (on host) | tshark + pcap live *inside* cf-kali | prefix with `docker exec -it cf-kali …` |
| Containers gone after reboot | Docker restarted; no restart policy | `docker start …` or the START block in §1 |
| Stray container after `docker run` by mistake | `run` makes a new container | `docker rm -f <name>`; use `exec` next time |
| `rm /etc/ssh/sshd_config` didn't break SSH — port 22 still `open` | the *running* sshd read its config into memory at startup; deleting the file on disk doesn't touch the live daemon | stop the **service/process**, not the file: `service ssh stop` (or `pkill sshd`) → 22 `closed`; `service ssh start` → `open`. Requires sshd as a service (`sleep infinity` = PID 1), not `sshd -D` |
| `systemctl stop ssh` → *"System has not been booted with systemd… Can't operate"* | containers have **no systemd as PID 1** (PID 1 = your `sleep infinity`); `systemctl` needs the systemd D-Bus | use `service ssh stop/start/status` (falls back to `/etc/init.d/ssh`) or `pkill sshd` + `/usr/sbin/sshd`. "A container is not a VM." |
| Rate-limit rule applied but `nmap -sS -p22` still shows `22/tcp open` | `limit rate 3/minute` has an implicit **burst of 5** — first ~5 single-port scans pass before throttling; the rule is working, just not tripped | for a clean `filtered`, use a **plain `tcp dport 22 drop`** rule; to see the rate-limit engage, send *volume* (`for i in $(seq 12)…`) and check a `counter` on the drop rule |

## 8. Getting Claude's edits into the WSL repo + git (line endings)

Two copies of the repo, synced **one direction only:**
- **Windows** `C:\MyWorkSpace\AI-Projects\Cyber-Forge` (hyphen `AI-Projects`) — the folder Claude connects to and **writes edited files directly into**. This is the fresh source.
- **WSL** `~/MyWorkSpace/AI_Projects/Cyber-Forge` (underscore `AI_Projects`, capital **C** — case-sensitive, must match exactly) — where git + Docker live. Downstream.

**Pipeline (no tarball):** Claude writes files straight into the Windows tree via the desktop bridge and verifies each write stuck. You then pull Windows→WSL and push:
```bash
cd ~/MyWorkSpace/AI_Projects/Cyber-Forge
./sync-from-windows.sh                 # rsync -avc --exclude '.git/'  Windows -> WSL
git add -A && git commit -m "..." && git push
```
`sync-from-windows.sh`:
```bash
#!/usr/bin/env bash
set -euo pipefail
rsync -rltvc --no-perms --chmod=D755,F644 \
  --exclude '.git/' --exclude 'Claude outputs/' \
  /mnt/c/MyWorkSpace/AI-Projects/Cyber-Forge/ \
  "$HOME/MyWorkSpace/AI_Projects/Cyber-Forge/"
# re-arm EVERY shell script in the tree (root AND subfolders) after the sync
find "$HOME/MyWorkSpace/AI_Projects/Cyber-Forge" -type f -name '*.sh' -not -path '*/.git/*' -exec chmod +x {} +
```

- **One direction: Windows → WSL only.** Claude keeps the Windows side fresh, so the pull is always safe. Don't hand-edit lab files in the WSL copy — they'd be overwritten on the next sync. Edit in Windows, or ask Claude.
- Use `--checksum` (`-c`), not `--update`: NTFS↔ext4 mtimes are unreliable across `/mnt/c`, so `--update` silently skips changed files.
- **Permissions:** `/mnt/c` (DrvFs) reports every file as `0777`, and `rsync -a` (`-p`) would copy that, making git mark everything executable. Dropped `-a` for `-rltvc --no-perms --chmod=D755,F644` (dirs 755, files 644); the trailing `find ... -name '*.sh' -exec chmod +x` re-arms **every** script in the tree (root *and* subfolders) so `./script.sh` works after a sync. Either way, **`bash script.sh` always works and needs no exec bit** — prefer it. If a repo already has bogus exec bits committed, `git config core.fileMode false` tells git to ignore mode changes.
- Exclude `Claude outputs/` — it's the desktop app's delivery dropbox on the Windows side; it should never sync into the repo.
- **Path casing bites:** WSL is case-sensitive. `cyber-forge` ≠ `Cyber-Forge`. The earlier "didn't see changes" bug was partly a lowercase target that didn't exist, so writes vanished. Always the exact path above.
- **Flaky reverter seen once:** a direct write to the Windows repo got restored to old content within ~2s (likely VS Code Remote-WSL stale buffer, or a background copy). Claude re-verifies writes and re-writes if clobbered; don't keep lab files open in an editor that mirrors to Windows.
- Line endings: `.gitattributes` (`* text=auto eol=lf`) + `git config core.autocrlf input` keep the repo LF. Many "modified" files with no visible change → `git add --renormalize .` once, then commit.
- Delete `:Zone.Identifier` files copied from NTFS: `find . -name '*:Zone.Identifier' -type f -delete` (already in `.gitignore`).
