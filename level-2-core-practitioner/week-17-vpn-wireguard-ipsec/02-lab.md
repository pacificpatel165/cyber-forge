# Week 17 · Lab: build the tube

> [!IMPORTANT]
> **Start clean, even if you jumped straight to this week.**
> **You need:** WSL or Kali with sudo for Part A. Part B needs Kali and Ubuntu .30 from the clean snapshot (no Week 16 rules loaded).
> From the repo folder, list leftovers from any week, then remove them:
> ```bash
> bash tools/lab-reset.sh          # lists only
> bash tools/lab-reset.sh --yes    # removes what was listed
> ```
> **VMs:** in VirtualBox, restore each VM's clean snapshot (this discards changes made since the snapshot).

> [!CAUTION]
> Only machines you own. Your lab is the host-only network `192.168.56.0/24`. Never commit a private key.


## Part A: two sites on one machine (20 min)

> 🖥️ **Where:** WSL or Kali, inside this folder's `demo/`.

```bash
sudo apt install -y wireguard-tools tcpdump tshark curl
cd demo
sudo bash vpn_lab.sh up
sudo ip netns exec cf17-a curl -s http://203.0.113.2:8000/          # readable on the road
sudo bash vpn_lab.sh wireguard
sudo ip netns exec cf17-b tcpdump -U -i wan0 -w /tmp/wg.pcap        # terminal 2, Ctrl+C after the next line
sudo ip netns exec cf17-a curl -s http://10.17.0.2:8000/            # terminal 1
grep -ac secret /tmp/wg.pcap                                        # 0
sudo ip netns exec cf17-a wg show
```

| You should see | Why |
|---|---|
| Handshake, then Transport Data | Keys first, data after |
| Count `0` | The page travels encrypted |
| `private key: (hidden)` | `wg show` does not print it |

If adding the interface fails, install `wireguard-go`. The script then uses it.

## Part B: tunnel between your VMs

> 🖥️ **Where:** as labelled. Not run when the lab was written.

> [!CAUTION]
> **Critical: never commit or share `private.key` or `wg0.conf`.** Create them outside the repo folder.

**Both VMs**

```bash
sudo apt install -y wireguard-tools
umask 077; wg genkey | tee private.key | wg pubkey > public.key
cat public.key                      # copy this to the other side
```

**Kali `/etc/wireguard/wg0.conf`** (on Ubuntu `.30` swap the addresses: `10.17.0.2/24`, peer `10.17.0.1/32`, endpoint `192.168.56.10:51820`)

```ini
[Interface]
Address = 10.17.0.1/24
PrivateKey = <content of this machine's private.key>
ListenPort = 51820

[Peer]
PublicKey = <the other machine's public.key>
AllowedIPs = 10.17.0.2/32
Endpoint = 192.168.56.30:51820
```

```bash
sudo chmod 600 /etc/wireguard/wg0.conf
sudo wg-quick up wg0
ping -c2 10.17.0.2                  # from Kali
sudo wg show
sudo tcpdump -nn -i eth1 udp port 51820   # outside
sudo tcpdump -nn -i wg0                   # inside
sudo wg-quick down wg0
```

> [!WARNING]
> **If Week 16's host firewall is loaded on `.30`, the WireGuard handshake is silently dropped.** Allow it first:

```bash
sudo nft add rule inet host input udp dport 51820 accept
sudo nft add rule inet host input iifname "wg0" tcp dport 22 accept
```

## Part C: see IPsec

> 🖥️ **Where:** WSL or Kali. **Not run when the lab was written**: the build machine's kernel had no IPsec support. Hand-set keys are for looking only.

```bash
cd demo
sudo bash vpn_lab.sh up && sudo bash vpn_lab.sh ipsec
sudo ip netns exec cf17-b tcpdump -nn -i wan0 esp       # terminal 2
sudo ip netns exec cf17-a curl -s http://203.0.113.2:8000/
sudo ip -n cf17-a xfrm state
sudo ip -n cf17-a xfrm policy
sudo bash vpn_lab.sh down
```

Real deployments use IKE, for example with strongSwan, so that keys are negotiated, proved and renewed automatically.
