# Level 2 — Lab setup (Kali + target VMs on a host-only network)

> Build this **once**. Every Level 2 week (12–25) attacks the VMs you stand up here. Budget ~1–2 hours, most of it unattended downloads. Do it while you read Week 12's theory.

![Level 2 isolated host-only lab](img/level2-lab-topology.svg)

---

## Contents

- [What you're building](#what-youre-building)
- [Rules of engagement — read first](#rules-of-engagement--read-first)
- [Prerequisites](#prerequisites)
- [Step 1 — VirtualBox + the host-only network](#step-1--virtualbox--the-host-only-network)
- [Step 2 — Kali Linux (the attacker)](#step-2--kali-linux-the-attacker)
- [Step 3 — Metasploitable 2 (the vulnerable target)](#step-3--metasploitable-2-the-vulnerable-target)
- [Step 4 — Ubuntu target (the modern target)](#step-4--ubuntu-target-the-modern-target)
- [Step 5 — Snapshot everything](#step-5--snapshot-everything)
- [Step 6 — Verify the lab works](#step-6--verify-the-lab-works)
- [How this fits your WSL + repo workflow](#how-this-fits-your-wsl--repo-workflow)
- [Which VM each Level 2 week uses](#which-vm-each-level-2-week-uses)
- [Troubleshooting](#troubleshooting)

---

## What you're building

Three virtual machines on **one isolated network** that only exists inside your laptop:

| VM | Role | Host-only IP | Internet? | Why it's here |
|---|---|---|---|---|
| **Kali Linux** | Attacker / toolbox | `192.168.56.10` | Yes (NAT, for updates) | Runs nmap, NSE, Wireshark, Burp, Zeek — your bench for all of Level 2 |
| **Metasploitable 2** | Deliberately-vulnerable target | `192.168.56.20` | **No — air-gapped** | A 2010-era Linux stuffed with old services (FTP, Telnet, SSH, HTTP, MySQL, Samba…) — ideal to enumerate and, in Level 3, exploit |
| **Ubuntu target** | Modern, you-configure-it target | `192.168.56.30` | Yes (NAT, for setup) | A current Ubuntu you harden and later run the vulnerable FastAPI app on — the realistic contrast to Metasploitable |

They talk to each other over a **VirtualBox host-only network** (`192.168.56.0/24`) that has **no gateway to the internet**. Kali and the Ubuntu target get a *second* adapter (NAT) purely so they can download updates; Metasploitable gets **only** the host-only adapter and never touches a real network.

**Why a networking engineer should like this shape:** the host-only network is your isolated *management/lab segment*; NAT is the *out-of-band* path for patching. It's the same separation you'd design between a device-management plane and its north-bound internet uplink — here enforced by which adapters each VM has.

---

## Rules of engagement — read first

1. **You attack only these three VMs.** Never your home network, your ISP, your employer, or any public IP. The host-only network makes that physically hard — keep it that way.
2. **Metasploitable 2 is a known-vulnerable box. It gets exactly one adapter: host-only.** If you ever attach NAT or bridged to it, you've put a trivially-exploitable machine on a routable network. Don't.
3. **Snapshot before you break things.** Every VM gets a clean snapshot (Step 5). Rollback is your undo.
4. This lab is the "machines you own / permission granted" clause of the plan's rules of engagement, made concrete.

---

## Prerequisites

- **VirtualBox 7.x** (free, Oracle). Windows host.
- **Disk:** ~25 GB free (Kali ~15 GB, Metasploitable ~2 GB, Ubuntu ~8 GB).
- **RAM:** 16 GB is fine for Level 2 — you'll usually run Kali + one target (≈2 GB each). You don't need all three on at once.
- Downloads: the Kali VirtualBox image, the Metasploitable 2 zip, and an Ubuntu Server ISO (links in each step).

> **Why VirtualBox and not WSL for the targets?** WSL shares one NAT'd network stack with Windows and has no real Layer-2 segment — you can't cleanly put *multiple* isolated hosts on a wire, which is exactly what scanning, traffic analysis and (later) ARP/DHCP attacks need. VirtualBox gives you real, separate VMs on a real (virtual) switch. Your WSL Ubuntu stays the home of the repo and your notes.

---

## Step 1 — VirtualBox + the host-only network

Install VirtualBox, then create the isolated network the VMs will share.

**GUI:** VirtualBox → **Tools → Network → Host-only Networks → Create**. You'll get an adapter (commonly `vboxnet0` / "VirtualBox Host-Only Ethernet Adapter") on `192.168.56.1`. Leave its DHCP server **disabled** (you'll set static IPs, so the IPs are predictable for scanning).

**Or CLI** (PowerShell on Windows; `VBoxManage` lives in `C:\Program Files\Oracle\VirtualBox\`):

```powershell
VBoxManage hostonlyif create
VBoxManage list hostonlyifs                          # note the Name (e.g. "VirtualBox Host-Only Ethernet Adapter")
VBoxManage hostonlyif ipconfig "VirtualBox Host-Only Ethernet Adapter" --ip 192.168.56.1 --netmask 255.255.255.0
VBoxManage dhcpserver modify --interface "VirtualBox Host-Only Ethernet Adapter" --disable
```

**Verify:** `VBoxManage list hostonlyifs` shows the adapter at `192.168.56.1`, DHCP off.

---

## Step 2 — Kali Linux (the attacker)

Use Kali's **prebuilt VirtualBox image** — no manual OS install.

1. Download from `kali.org/get-kali/` → **Virtual Machines → VirtualBox** (a `.7z` holding a `.vbox` + `.vdi`). Verify the SHA256 on the page.
2. Extract, then **File → Import / or just** double-click the `.vbox`, or `VBoxManage registervm`. Default creds are `kali` / `kali`.
3. **Two network adapters** (VM → Settings → Network):
   - **Adapter 1 = NAT** (internet, for `apt update`).
   - **Adapter 2 = Host-only**, attached to your `192.168.56.0/24` adapter.
4. Boot Kali, then give its host-only interface the static IP `192.168.56.10`. Find the interface name with `ip a` (the one with no address yet, often `eth1`):

```bash
# inside Kali — temporary (this session):
sudo ip addr add 192.168.56.10/24 dev eth1 && sudo ip link set eth1 up
ip a show eth1                                        # verify 192.168.56.10 is set
# persist it (NetworkManager):
sudo nmcli con add type ethernet ifname eth1 con-name lab ip4 192.168.56.10/24
sudo nmcli con up lab
```

5. Update the toolbox: `sudo apt update && sudo apt -y full-upgrade` (uses the NAT adapter).

**Verify:** `ip a` shows `192.168.56.10` on the host-only NIC, and `ping -c1 192.168.56.1` (your host) succeeds.

---

## Step 3 — Metasploitable 2 (the vulnerable target)

1. Download **Metasploitable 2** from `sourceforge.net/projects/metasploitable/` (a zip with a ready `.vmdk`). It's an appliance — no install.
2. Create a new VM, type **Linux / Other Linux (64-bit)**, 512 MB RAM, and **use the existing `Metasploitable.vmdk`** as its disk.
3. **One adapter only — Host-only** (`192.168.56.0/24`). **No NAT, ever.**
4. Boot it. Login is `msfadmin` / `msfadmin`. It ships on DHCP; since you disabled the host-only DHCP, give it the static IP `192.168.56.20`:

```bash
# inside Metasploitable (old Ubuntu 8.04 — uses ifconfig):
sudo ifconfig eth0 192.168.56.20 netmask 255.255.255.0 up
ifconfig eth0                                        # verify 192.168.56.20
# to persist, edit /etc/network/interfaces: set eth0 to static 192.168.56.20
```

**Verify (from Kali):** `ping -c1 192.168.56.20` succeeds. That's your first scan target.

> Metasploitable deliberately runs ancient, broken services. That's the point — it gives nmap and NSE a rich surface to fingerprint in Week 12, and real vulnerabilities to exploit in Level 3. Keeping it air-gapped is what makes running it safe.

---

## Step 4 — Ubuntu target (the modern target)

The realistic contrast: a current server you configure yourself, and later harden and host the vulnerable FastAPI app on.

1. Download **Ubuntu Server 24.04 LTS** ISO from `ubuntu.com/download/server`.
2. New VM, Linux / Ubuntu (64-bit), 2 GB RAM, 15 GB disk, attach the ISO, install (minimal, enable OpenSSH when asked).
3. **Two adapters:** Adapter 1 = NAT (for install + apt), Adapter 2 = Host-only. Set the host-only NIC static to `192.168.56.30` with **netplan**:

```bash
# inside Ubuntu target — find the host-only NIC with `ip a`, then edit netplan:
sudo tee /etc/netplan/60-lab.yaml >/dev/null <<'EOF'
network:
  version: 2
  ethernets:
    enp0s8:                 # <- your host-only NIC name from `ip a`
      addresses: [192.168.56.30/24]
EOF
sudo chmod 600 /etc/netplan/60-lab.yaml
sudo netplan apply
ip a show enp0s8                                      # verify 192.168.56.30
# give nmap something to find later:
sudo apt update && sudo apt install -y nginx
```

**Verify (from Kali):** `ping -c1 192.168.56.30` succeeds.

---

## Step 5 — Snapshot everything

With all three at a known-good state, take a clean snapshot of each — this is your rollback point before any destructive lab.

```powershell
VBoxManage snapshot "kali"            take "clean-base" --description "Level 2 start"
VBoxManage snapshot "metasploitable2" take "clean-base" --description "Level 2 start"
VBoxManage snapshot "ubuntu-target"   take "clean-base" --description "Level 2 start"
# roll one back later (VM powered off):
#   VBoxManage snapshot "metasploitable2" restore "clean-base"
```

(Or GUI: select the VM → **Snapshots → Take**.) Use the VM **name** exactly as `VBoxManage list vms` shows it.

---

## Step 6 — Verify the lab works

From **Kali**, confirm you can see both targets — this is the "lab is live" check and the on-ramp to Week 12:

```bash
ping -c1 192.168.56.20 && ping -c1 192.168.56.30      # both reachable
nmap -sn 192.168.56.0/24                              # host discovery: should list .1 .10 .20 .30
nmap -F 192.168.56.20                                 # fast scan of Metasploitable — expect MANY open ports
nmap -F 192.168.56.30                                 # fast scan of Ubuntu — expect few (22, 80)
```

If the `-sn` sweep lists `.20` and `.30`, your lab is ready. The contrast in the two `-F` scans — a wall of open ports vs a handful — is Week 12's whole lesson in one screen.

---

## How this fits your WSL + repo workflow

Nothing about your repo workflow changes. **Kali is the bench; WSL stays the book.**

- Run the week's commands **on Kali**, against `192.168.56.x`.
- Record what you saw in that week's `notes.md` **in WSL**, and commit as always (`bash sync-from-windows.sh` → `git add/commit/push`).
- The week's `demo/` Python scripts (nmap-output parsers, etc.) are host-agnostic — run them on Kali, or copy the saved nmap XML to WSL and parse there. Either works; they only read files.

So you keep the single-writer repo model: files live in Windows→WSL, Kali just produces the evidence you paste back.

---

## Which VM each Level 2 week uses

| Week | Topic | Primary target(s) |
|---|---|---|
| 12 | Network scanning & enumeration | Metasploitable `.20` + Ubuntu `.30` (the contrast) |
| 13 | Traffic analysis | capture Kali↔`.20` traffic on the host-only wire |
| 14 | Layer-2 & LAN attacks | all three on `192.168.56.0/24` (ARP/DHCP need the shared wire) |
| 15 | DNS & protocol security | Ubuntu `.30` as a resolver; Metasploitable services |
| 16 | Firewalls & segmentation | nftables on Ubuntu `.30`; verify from Kali |
| 17 | VPN (WireGuard) | tunnel between Kali `.10` and Ubuntu `.30` |
| 18–22 | Web & API security | **Ubuntu `.30`** hosts Juice Shop / crAPI / your FastAPI app; attack from Kali |
| 23 | Vulnerability management | scan `.20` and `.30` with OpenVAS/Nessus |

That's why the lab is worth building once: every week plugs into it.

---

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Targets don't show in `nmap -sn` | host-only DHCP left on, or wrong static IP | confirm each NIC's IP with `ip a`/`ifconfig`; ensure all are on the same `.56.0/24` |
| Kali has no internet | Adapter 1 isn't NAT, or host-only is the only NIC | add/enable the NAT adapter (Adapter 1) |
| Can ping host `.1` but not the other VMs | VMs on *different* host-only networks | all three must use the **same** host-only adapter in Settings → Network |
| "VT-x not available" on VM start | virtualization disabled in BIOS, or Hyper-V/WSL2 conflict | enable VT-x/AMD-V in BIOS; VirtualBox 7 coexists with WSL2 but update to the latest 7.x |
| Metasploitable IP resets on reboot | set at runtime only | persist it in `/etc/network/interfaces` (static) |
| Lab slow with all 3 on | RAM pressure | run Kali + one target at a time; you rarely need all three |

Once Step 6 passes, open Week 12 and start scanning.
