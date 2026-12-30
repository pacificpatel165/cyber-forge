# Week 16 · Lab: build the guard

> [!CAUTION]
> Only machines you own. Your lab is the host-only network `192.168.56.0/24`. Keep a VM console open before changing firewall rules.


## Part A: practice network (15 min, safe)

> 🖥️ **Where:** WSL or Kali, inside this folder's `demo/`. It only creates network namespaces on that machine.

```bash
sudo apt install -y nftables iptables conntrack nmap curl
cd demo
sudo bash zones_lab.sh up
sudo bash check.sh                                    # everything is OPEN
sudo ip netns exec cf16-fw nft -f zones.nft
sudo bash check.sh                                    # users lose port 22
sudo ip netns exec cf16-fw nft list chain inet fw forward
sudo ip netns exec cf16-fw conntrack -L -p tcp
```

| You should see | Why |
|---|---|
| `user -> server OPEN blocked` | Only port 80 is named for users |
| `server -> user blocked (ping)` | No arrow from servers |
| Counters above 0 | Each rule counts its own matches |

## Part B: break it, then watch it

```bash
sudo ip netns exec cf16-fw nft -f shadowed.nft && sudo bash check.sh      # port 22 is OPEN again
sudo ip netns exec cf16-fw nft list chain inet fw forward                 # the drop rule shows 0 packets
sudo ip netns exec cf16-fw nft -f zones.nft
```

Trace one refused packet:

```bash
sudo ip netns exec cf16-fw nft add table inet tr
sudo ip netns exec cf16-fw nft 'add chain inet tr pre { type filter hook prerouting priority -301; }'
sudo ip netns exec cf16-fw nft add rule inet tr pre tcp dport 22 meta nftrace set 1
sudo ip netns exec cf16-fw nft monitor trace          # terminal 1, stop with Ctrl+C
sudo ip netns exec cf16-user curl -m 2 http://10.16.20.5:22/   # terminal 2
sudo bash zones_lab.sh down                           # when finished
```

> ℹ️ The `FW-DROP` log line may not appear in the kernel log for a namespace. The counters and the trace still work.

## Part C: protect the Ubuntu VM

> 🖥️ **Where:** Ubuntu `.30`, typed at its **console**. These steps were not run when the lab was written.
> `host.nft` starts with `flush ruleset`: it replaces every nftables rule on that machine, including ones from other tools. Do this on the lab VM only.

Copy the file to the VM first: `scp demo/host.nft <you>@192.168.56.30:`

```bash
# from Kali first, to see the "before" picture
nmap -Pn -p 22,80,443 192.168.56.30

# on .30: load for 2 minutes, then it removes itself
sudo nft -c -f host.nft                                # check the syntax only
sudo sh -c 'nft -f host.nft; sleep 120; nft flush ruleset' &
sudo nft list ruleset

# from Kali again, then try SSH from the Windows host (it should time out)
nmap -Pn -p 22,80,443 192.168.56.30
```

Happy with it? Run `sudo nft -f host.nft` to keep it until reboot. Remove it with `sudo nft flush ruleset`.
