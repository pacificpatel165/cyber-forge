# Week 15 · Command sheet: 15 commands, decoded

> Interactive version: [`visual-lesson.html`](visual-lesson.html). Lab use only.

## 🟩 Basic

### 1 · Ask for a name

**Run on the victim .30**

```bash
dig @192.168.56.1 bank.example.com
```

| Part | What it does |
|---|---|
| `dig` | DNS lookup tool |
| `@192.168.56.1` | which server to ask |
| `bank.example.com` | the name |

> [!NOTE]
> Needs something answering DNS at that address. A VirtualBox host-only .1 does not serve DNS by itself.

### 2 · Just the address

**Run on the victim .30**

```bash
dig @192.168.56.1 bank.example.com +short
```

| Part | What it does |
|---|---|
| `+short` | print only the answer |

<details><summary>Output</summary>

```text
before: 93.184.216.34
during: 192.168.56.10
```

</details>

### 3 · Read the sample race

**Run on any Linux box, in the week-15 folder**

```bash
tshark -r demo/samples/dns-spoof.pcap
```

| Part | What it does |
|---|---|
| `0x1337` | the transaction ID that answers must copy |

<details><summary>Output</summary>

```text
    1   0.000000 192.168.56.30 → 192.168.56.1 DNS 62 Standard query 0x1337 A bank.example.com
    2   0.001555 192.168.56.1 → 192.168.56.30 DNS 94 Standard query response 0x1337 A bank.example.com A 93.184.216.34
    3   0.000329 192.168.56.1 → 192.168.56.30 DNS 94 Standard query response 0x1337 A bank.example.com A 192.168.56.10
```

</details>

### 4 · Print a forged packet (sends nothing)

**Run on any Linux box, in the week-15 folder**

```bash
python3 demo/craft_dns.py | head -30
```

| Part | What it does |
|---|---|
| `craft_dns.py` | builds a query and a forged answer, only prints them |

<details><summary>Output</summary>

```text
====================================================================
DNS QUERY  (victim -> resolver, UDP/53, CLEARTEXT)
====================================================================
###[ IP ]###
  version   = 4
  ihl       = None
  tos       = 0x0
  len       = None
  id        = 1
  flags     = 
  frag      = 0
  ttl       = 64
  proto     = udp
  chksum    = None
  src       = 192.168.56.30
  dst       = 192.168.56.1
  \options   \
###[ UDP ]###
     sport     = 50000
     dport     = domain
     len       = None
     chksum    = None
###[ DNS ]###
        id        = 4919
        qr        = 0
        opcode    = QUERY
        aa        = 0
        tc        = 0
        rd        = 1
        ra        = 0
```

</details>

### 5 · Read an SNMP capture

**Run on any Linux box, in the week-15 folder**

```bash
tshark -r demo/samples/snmp-public.pcap
```

| Part | What it does |
|---|---|
| `get-request` | manager asks |
| `1.3.6.1.2.1.1.5.0` | the object ID for the system name |

<details><summary>Output</summary>

```text
    1   0.000000    127.0.0.1 → 127.0.0.1    SNMP 85 get-request 1.3.6.1.2.1.1.5.0
    2   0.000326    127.0.0.1 → 127.0.0.1    SNMP 87 get-response 1.3.6.1.2.1.1.5.0
    3   0.014739    127.0.0.1 → 127.0.0.1    SNMP 85 get-request 1.3.6.1.2.1.1.5.0
    4   0.014914    127.0.0.1 → 127.0.0.1    SNMP 87 get-response 1.3.6.1.2.1.1.5.0
```

</details>

## 🟦 Medium

### 6 · Pick answers apart

**Run on any Linux box, in the week-15 folder**

```bash
tshark -r demo/samples/dns-spoof.pcap -Y dns.flags.response==1 -T fields -e frame.time_relative -e dns.id -e dns.a
```

| Part | What it does |
|---|---|
| `-Y` | only replies |
| `frame.time_relative` | seconds since the first packet |
| `dns.id` | transaction ID |
| `dns.a` | address given |

<details><summary>Output</summary>

```text
0.001555000	0x1337	93.184.216.34
0.000329000	0x1337	192.168.56.10
```

</details>

### 7 · Detect the conflict

**Run on any Linux box, in the week-15 folder**

```bash
python3 demo/dns_monitor.py demo/samples/dns-spoof.pcap --resolver 192.168.56.1
```

| Part | What it does |
|---|---|
| `--resolver` | the server you trust |

<details><summary>Output</summary>

```text
=== 2 DNS answer(s) across 1 name(s) ===

FINDINGS:
  [SPOOF] bank.example.com resolved to CONFLICTING IPs ['192.168.56.10', '93.184.216.34'] -- a forged answer raced the real one (cache poisoning).

name -> IPs:
  bank.example.com         ['192.168.56.10', '93.184.216.34']
```

</details>

### 8 · Pull the community word

**Run on any Linux box, in the week-15 folder**

```bash
tshark -r demo/samples/snmp-public.pcap -Y snmp -T fields -e snmp.community | sort -u
```

| Part | What it does |
|---|---|
| `-e snmp.community` | the password field of v1 and v2c |
| `sort -u` | unique values |

<details><summary>Output</summary>

```text
public
```

</details>

### 9 · Walk the system branch

**Run on Kali .10, isolated lab only**

```bash
snmpwalk -v2c -c public 192.168.56.30 1.3.6.1.2.1.1
```

| Part | What it does |
|---|---|
| `-v2c` | protocol version 2c |
| `-c public` | community string |
| `1.3.6.1.2.1.1` | the system branch of the MIB (Management Information Base), by number |

<details><summary>Output</summary>

```text
iso.3.6.1.2.1.1.4.0 = STRING: "admin@netmind.local"
iso.3.6.1.2.1.1.5.0 = STRING: "vm"
iso.3.6.1.2.1.1.6.0 = STRING: "Server Room A"
```

</details>

> [!NOTE]
> Three lines of the reply. Numbers always work; names such as 'system' need MIB files installed.

## 🟪 Advanced

### 10 · Create the v3 user

**Run on the server .30**

```bash
echo 'createUser snmpadmin SHA "authP@ss123" AES "privP@ss123"' | sudo tee -a /var/lib/snmp/snmpd.conf
```

| Part | What it does |
|---|---|
| `createUser` | make a user (do this while snmpd is stopped) |
| `SHA` | proves identity |
| `AES` | encrypts |
| `tee -a` | append |

> [!NOTE]
> Lab example passwords. Choose your own on any real system.

### 11 · Allow only that user

**Run on the server .30**

```bash
echo 'rouser snmpadmin authPriv' | sudo tee /etc/snmp/snmpd.conf
```

| Part | What it does |
|---|---|
| `rouser` | read-only user |
| `authPriv` | must authenticate and encrypt |
| `tee (no -a)` | replaces the file, so the public community is gone |

### 12 · Read with v3

**Run on Kali .10, isolated lab only**

```bash
snmpget -v3 -l authPriv -u snmpadmin -a SHA -A 'authP@ss123' -x AES -X 'privP@ss123' 192.168.56.30 1.3.6.1.2.1.1.5.0
```

| Part | What it does |
|---|---|
| `-l authPriv` | security level |
| `-u` | user |
| `-a / -A` | proof algorithm and passphrase |
| `-x / -X` | privacy algorithm and passphrase |

<details><summary>Output</summary>

```text
iso.3.6.1.2.1.1.5.0 = STRING: "vm"
```

</details>

### 13 · Prove the old way is dead

**Run on Kali .10, isolated lab only**

```bash
snmpget -v2c -c public 192.168.56.30 1.3.6.1.2.1.1.5.0
```

| Part | What it does |
|---|---|
| `-v2c -c public` | the old request |

<details><summary>Output</summary>

```text
Timeout: No Response from 192.168.56.30.
```

</details>

### 14 · Turn on DNS over TLS

**Run on the victim .30**

```bash
resolvectl status | grep -i 'over TLS'
```

| Part | What it does |
|---|---|
| `resolvectl` | shows systemd-resolved settings |
| `+DNSOverTLS` | it is on |

> [!NOTE]
> Set DNSOverTLS=yes first (see the lab). Needs a resolver that offers port 853. Not run when this lesson was built.

### 15 · Check DNSSEC

**Run on the victim .30**

```bash
dig +dnssec cloudflare.com | grep -E 'flags:|RRSIG'
```

| Part | What it does |
|---|---|
| `+dnssec` | ask for signatures |
| `ad flag` | authenticated data: your resolver validated it |
| `RRSIG` | the signature record |

> [!NOTE]
> Needs internet access. Not run when this lesson was built.

---

DNS race and SNMP results come from the repo's sample files and from a practice network built from Linux network namespaces with the lab's addresses, not from your VMs. The practice spoof used dnsmasq as the resolver and dnsspoof. DNS over TLS and DNSSEC steps were not run.
