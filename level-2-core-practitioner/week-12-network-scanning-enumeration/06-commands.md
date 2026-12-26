# Week 12 · Command sheet: 29 scans, decoded

> **Scan only your own lab** (`192.168.56.0/24`). Interactive version: open [`visual-lesson.html`](visual-lesson.html) in a browser.
>
> Every output below is real. It was recorded on a small two-machine practice network that uses the same addresses as your lab: Kali `.10` and one Linux target `.30` running FTP, SSH, two web servers and SNMP, with a firewall rule on port 3306. Your `.30` runs fewer services, and Metasploitable `.20` runs many more, so your lines will differ.

![Three knocks: an open door, a closed door and a firewall wall](img/knock-doors.gif)

| Colour | Reply to your knock | Port state |
|---|---|---|
| 🟩 | SYN-ACK | **open**: a program is listening |
| 🟥 | RST | **closed**: host is up, nobody is listening |
| 🟫 | silence | **filtered**: a firewall dropped it |

## Basic: find the doors

### 1 · List the addresses. Send nothing.

**Run on:** Kali `.10`

```bash
nmap -n -sL 192.168.56.28/30
```

| Part | What it does |
|---|---|
| `nmap` | Network Mapper, the scanner |
| `-n` | no name lookup (DNS, Domain Name System) |
| `-sL` | List scan: print targets only, no packets to them |
| `192.168.56.28/30` | CIDR range (Classless Inter-Domain Routing): /30 = 4 addresses |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.28
Nmap scan report for 192.168.56.29
Nmap scan report for 192.168.56.30
Nmap scan report for 192.168.56.31
Nmap done: 4 IP addresses (0 hosts up) scanned in 0.00 seconds
```

- `4 IP addresses (0 hosts up)`: 0 up because nobody was asked

</details>

💡 Run this before every real scan. It proves your range is correct and inside your own lab.

### 2 · Who is home? Hosts only, no ports.

**Run on:** Kali `.10`

```bash
sudo nmap -n -sn 192.168.56.0/24
```

| Part | What it does |
|---|---|
| `sudo` | root, so Nmap can send ARP itself |
| `-n` | no name lookup |
| `-sn` | host discovery only, no port scan |
| `192.168.56.0/24` | /24 = 256 addresses, .0 to .255 |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up (0.000028s latency).
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Nmap scan report for 192.168.56.10
Host is up.
Nmap done: 256 IP addresses (2 hosts up) scanned in 2.11 seconds
```

- `Host is up`: it answered an ARP question
- `MAC Address`: Media Access Control address: only visible on the same LAN (Local Area Network)

</details>

💡 On a LAN, -sn uses ARP (Address Resolution Protocol). A firewall that blocks ping does not block ARP, so hosts cannot hide this way.

### 3 · The default scan: 1,000 most common TCP ports.

**Run on:** Kali `.10`

```bash
sudo nmap -n 192.168.56.30
```

| Part | What it does |
|---|---|
| `sudo` | root turns the default into a SYN scan |
| `-n` | no name lookup |
| `192.168.56.30` | one target |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up (0.0000020s latency).
Not shown: 995 closed tcp ports (reset)
PORT     STATE    SERVICE
21/tcp   open     ftp
22/tcp   open     ssh
80/tcp   open     http
3306/tcp filtered mysql
8000/tcp open     http-alt
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Nmap done: 1 IP address (1 host up) scanned in 1.37 seconds
```

- `995 closed tcp ports (reset)`: 995 doors answered “nobody here”
- `open     ssh`: a program is listening
- `filtered mysql`: no answer at all: a firewall is dropping

</details>

💡 SERVICE here is only a guess from the port number. Nmap has not talked to the service yet; -sV does that.

### 4 · Same scan without -n. Watch the time.

**Run on:** Kali `.10`

```bash
sudo nmap 192.168.56.30
```

| Part | What it does |
|---|---|
| `sudo` | root |
| `192.168.56.30` | no -n, so Nmap also asks DNS for the host's name |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up (0.0000020s latency).
Not shown: 995 closed tcp ports (reset)
PORT     STATE    SERVICE
21/tcp   open     ftp
22/tcp   open     ssh
80/tcp   open     http
3306/tcp filtered mysql
8000/tcp open     http-alt
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Nmap done: 1 IP address (1 host up) scanned in 14.37 seconds
```

- `scanned in 14.37 seconds`: 1.37 s with -n. The extra 13 s is waiting for a DNS server that never answers

</details>

💡 Our isolated practice network has no DNS server, so this is the worst case. If a scan of your lab feels stuck, add -n first.

### 5 · Only the 10 most common ports.

**Run on:** Kali `.10`

```bash
sudo nmap -n --top-ports 10 192.168.56.30
```

| Part | What it does |
|---|---|
| `-n` | no name lookup |
| `--top-ports 10` | take the 10 most often open ports from Nmap's own statistics |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up (0.0000090s latency).
PORT     STATE  SERVICE
21/tcp   open   ftp
22/tcp   open   ssh
23/tcp   closed telnet
25/tcp   closed smtp
80/tcp   open   http
110/tcp  closed pop3
139/tcp  closed netbios-ssn
443/tcp  closed https
445/tcp  closed microsoft-ds
3389/tcp closed ms-wbt-server
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Nmap done: 1 IP address (1 host up) scanned in 0.16 seconds
```

- `closed telnet`: listed even though closed, because you asked for few ports

</details>

💡 Quick first look at many hosts. Never use it as proof that a host is clean.

### 6 · Choose the exact ports.

**Run on:** Kali `.10`

```bash
sudo nmap -n -p 21-23,80 192.168.56.30
```

| Part | What it does |
|---|---|
| `-n` | no name lookup |
| `-p 21-23,80` | a range (21 to 23) plus one more port (80) |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up (0.000023s latency).
PORT   STATE  SERVICE
21/tcp open   ftp
22/tcp open   ssh
23/tcp closed telnet
80/tcp open   http
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Nmap done: 1 IP address (1 host up) scanned in 0.15 seconds
```

- `23/tcp closed telnet`: the host is up, nothing listens on 23

</details>

💡 -p mixes ranges and commas. Add U: or T: to mix protocols, e.g. -p U:161,T:22 with -sU -sS.

### 7 · Every TCP port, 1 to 65,535.

**Run on:** Kali `.10`

```bash
sudo nmap -n -p- -T4 192.168.56.30
```

| Part | What it does |
|---|---|
| `-n` | no name lookup |
| `-p-` | all ports. The default scan skips 64,535 of them |
| `-T4` | timing: 0 slowest, 3 default, 5 fastest |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up (0.0000010s latency).
Not shown: 65530 closed tcp ports (reset)
PORT     STATE    SERVICE
21/tcp   open     ftp
22/tcp   open     ssh
80/tcp   open     http
3306/tcp filtered mysql
8000/tcp open     http-alt
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Nmap done: 1 IP address (1 host up) scanned in 1.68 seconds
```

- `65530 closed tcp ports`: checked, not assumed

</details>

💡 Admins like to “hide” services on high ports. Only -p- finds them.

### 8 · Hide everything that is not open.

**Run on:** Kali `.10`

```bash
sudo nmap -n --open 192.168.56.30
```

| Part | What it does |
|---|---|
| `-n` | no name lookup |
| `--open` | print only open (or possibly open) ports |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up (0.0000020s latency).
Not shown: 995 closed tcp ports (reset), 1 filtered tcp port (no-response)
Some closed ports may be reported as filtered due to --defeat-rst-ratelimit
PORT     STATE SERVICE
21/tcp   open  ftp
22/tcp   open  ssh
80/tcp   open  http
8000/tcp open  http-alt
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Nmap done: 1 IP address (1 host up) scanned in 1.37 seconds
```

- `1 filtered tcp port`: still counted here, but its row is gone

</details>

💡 Good for reports, risky for learning: it hides the filtered port, which is a firewall clue.

### 9 · Ask Nmap why it decided that.

**Run on:** Kali `.10`

```bash
sudo nmap -n --reason -p 22,23,3306 192.168.56.30
```

| Part | What it does |
|---|---|
| `-n` | no name lookup |
| `--reason` | show the packet that led to each verdict |
| `-p 22,23,3306` | one open, one closed, one filtered |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up, received arp-response (0.000035s latency).
PORT     STATE    SERVICE REASON
22/tcp   open     ssh     syn-ack ttl 64
23/tcp   closed   telnet  reset ttl 64
3306/tcp filtered mysql   no-response
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Nmap done: 1 IP address (1 host up) scanned in 1.34 seconds
```

- `syn-ack ttl 64`: reply SYN-ACK, so open. TTL (Time To Live) 64 is typical of Linux
- `reset ttl 64`: reply RST, so closed
- `no-response`: silence, so filtered

</details>

💡 The best learning flag in Nmap. Keep it on for your first weeks.

## Medium: ask who is behind them

### 10 · SYN scan: knock, hear the answer, walk away.

**Run on:** Kali `.10`

```bash
sudo nmap -n -sS -p 22 192.168.56.30
```

| Part | What it does |
|---|---|
| `sudo` | needs root: Nmap builds the raw packets itself |
| `-n` | no name lookup |
| `-sS` | SYN scan, also called half-open |
| `-p 22` | one port |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up (0.000034s latency).
PORT   STATE SERVICE
22/tcp open  ssh
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Nmap done: 1 IP address (1 host up) scanned in 0.15 seconds
```

- `open  ssh`: decided from the SYN-ACK alone

</details>

💡 Default when you are root. The connection never completes, so the SSH program is never told.

### 11 · Connect scan: a full, normal connection.

**Run on:** Kali `.10`

```bash
nmap -n -sT -p 22 192.168.56.30
```

| Part | What it does |
|---|---|
| `-n` | no name lookup |
| `-sT` | asks the operating system to connect(), like any program does |
| `-p 22` | one port |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up (0.000041s latency).
PORT   STATE SERVICE
22/tcp open  ssh
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Nmap done: 1 IP address (1 host up) scanned in 0.10 seconds
```

- `open  ssh`: same answer, one more packet (ACK)

</details>

💡 Default when you are not root. Same result, different packets: compare both in the simulator above.

### 12 · Knock on UDP doors.

**Run on:** Kali `.10`

```bash
sudo nmap -n -sU -p 53,161 --reason 192.168.56.30
```

| Part | What it does |
|---|---|
| `sudo` | needs root |
| `-n` | no name lookup |
| `-sU` | UDP scan (User Datagram Protocol): no handshake exists |
| `-p 53,161` | DNS and SNMP |
| `--reason` | show why |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up, received arp-response (0.000053s latency).
PORT    STATE  SERVICE REASON
53/udp  closed domain  port-unreach ttl 64
161/udp open   snmp    udp-response ttl 64
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Nmap done: 1 IP address (1 host up) scanned in 0.20 seconds
```

- `port-unreach`: the host sent an ICMP “port unreachable”, so closed
- `udp-response`: the service replied, so open

</details>

💡 If UDP stays silent Nmap prints open|filtered: it cannot tell. Scan few UDP ports; Linux limits how fast it says “unreachable”.

### 13 · Skip “are you home?” and knock anyway.

**Run on:** Kali `.10`

```bash
sudo nmap -n -Pn -p 80 192.168.56.30
```

| Part | What it does |
|---|---|
| `-n` | no name lookup |
| `-Pn` | treat the host as up, no discovery step |
| `-p 80` | one port |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up (0.000034s latency).
PORT   STATE SERVICE
80/tcp open  http
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Nmap done: 1 IP address (1 host up) scanned in 0.15 seconds
```


</details>

💡 Use it when Nmap says “Host seems down” but you know it is on. With /24 ranges it is slow: it scans empty addresses too.

### 14 · Ask each service: what are you, exactly?

**Run on:** Kali `.10`

```bash
sudo nmap -n -sV -p 21,22,80,8000 192.168.56.30
```

| Part | What it does |
|---|---|
| `-n` | no name lookup |
| `-sV` | version detection: connect, read the banner, send test questions |
| `-p 21,22,80,8000` | the open ports you already found |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up (0.000023s latency).
PORT     STATE SERVICE VERSION
21/tcp   open  ftp     vsftpd 3.0.5
22/tcp   open  ssh     OpenSSH 9.6p1 Ubuntu 3ubuntu13.20 (Ubuntu Linux; protocol 2.0)
80/tcp   open  http    nginx 1.24.0 (Ubuntu)
8000/tcp open  http    SimpleHTTPServer 0.6 (Python 3.13.18)
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Service Info: OSs: Unix, Linux; CPE: cpe:/o:linux:linux_kernel
Nmap done: 1 IP address (1 host up) scanned in 6.32 seconds
```

- `vsftpd 3.0.5`: product and version: search this for known flaws
- `nginx 1.24.0 (Ubuntu)`: from the HTTP Server header
- `CPE: cpe:/o`: Common Platform Enumeration: the machine-readable product name

</details>

💡 Find ports first, then -sV on only those. Much faster than -sV on everything.

### 15 · Read a banner by hand. This is what -sV automates.

**Run on:** Kali `.10`

```bash
nc -v 192.168.56.30 22
```

| Part | What it does |
|---|---|
| `nc` | netcat: a plain connection, your keyboard to their port |
| `-v` | say what is happening |
| `22` | the port. Press Ctrl-C to leave |

<details><summary>Real output, and how to read it</summary>

```text
Connection to 192.168.56.30 22 port [tcp/ssh] succeeded!
SSH-2.0-OpenSSH_9.6p1 Ubuntu-3ubuntu13.20
```

- `SSH-2.0-OpenSSH_9.6p1`: the server speaks first and names itself

</details>

💡 SSH must send this line; the protocol requires it. You can patch the version, not hide the greeting.

### 16 · Read a web server's headers by hand.

**Run on:** Kali `.10`

```bash
curl -sI http://192.168.56.30
```

| Part | What it does |
|---|---|
| `curl` | command-line web client |
| `-s` | silent, no progress bar |
| `I` | -I: ask for headers only (an HTTP HEAD request) |

<details><summary>Real output, and how to read it</summary>

```text
HTTP/1.1 200 OK
Server: nginx/1.24.0 (Ubuntu)
Date: Sat, 26 Dec 2026 16:24:09 GMT
Content-Type: text/html
Content-Length: 615
Last-Modified: Sat, 26 Dec 2026 16:14:36 GMT
Connection: keep-alive
ETag: "6b2fe7ec-267"
Accept-Ranges: bytes
```

- `Server: nginx/1.24.0 (Ubuntu)`: this one line is where -sV got its answer

</details>

💡 HTTP waits for the client to speak first. SSH does not. That is why nc on port 80 shows nothing.

### 17 · Run the default helper scripts.

**Run on:** Kali `.10`

```bash
sudo nmap -n -sC -p 21,22,80 192.168.56.30
```

| Part | What it does |
|---|---|
| `-n` | no name lookup |
| `-sC` | NSE (Nmap Scripting Engine), “default” group of scripts |
| `-p 21,22,80` | the open ports |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up (0.000026s latency).
PORT   STATE SERVICE
21/tcp open  ftp
| ftp-anon: Anonymous FTP login allowed (FTP code 230)
|_drwxr-xr-x    2 0        0            4096 Dec 26 16:14 pub
| ftp-syst:
|   STAT:
| FTP server status:
|      Connected to 192.168.56.10
|      Logged in as ftp
|      TYPE: ASCII
|      No session bandwidth limit
|      Session timeout in seconds is 300
|      Control connection is plain text
|      Data connections will be plain text
|      At session startup, client count was 1
|      vsFTPd 3.0.5 - secure, fast, stable
|_End of status
22/tcp open  ssh
| ssh-hostkey:
|   256 b2:b2:35:01:10:83:6d:2e:a9:b9:60:bc:e5:ec:5b:d8 (ECDSA)
|_  256 4b:b9:08:94:44:07:ad:f9:87:33:b8:51:a0:7d:3c:ed (ED25519)
80/tcp open  http
|_http-title: Welcome to nginx!
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Nmap done: 1 IP address (1 host up) scanned in 0.44 seconds
```

- `Anonymous FTP login allowed`: a real finding: anyone can log in
- `Control connection is plain text`: FTP passwords can be read on the wire (Week 13)
- `ssh-hostkey`: the server's identity fingerprints
- `http-title`: the page's HTML title

</details>

💡 -sC -sV together is the everyday pair. -A adds -O and traceroute to them.

### 18 · Run one script, by name.

**Run on:** Kali `.10`

```bash
sudo nmap -n --script ftp-anon -p 21 192.168.56.30
```

| Part | What it does |
|---|---|
| `-n` | no name lookup |
| `--script ftp-anon` | only this script |
| `-p 21` | FTP, File Transfer Protocol |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up (0.000036s latency).
PORT   STATE SERVICE
21/tcp open  ftp
| ftp-anon: Anonymous FTP login allowed (FTP code 230)
|_drwxr-xr-x    2 0        0            4096 Dec 26 16:14 pub
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Nmap done: 1 IP address (1 host up) scanned in 0.19 seconds
```

- `FTP code 230`: 230 = login successful
- `pub`: a folder anyone can list

</details>

💡 One script, one question. Easier to understand and quieter than a whole group.

### 19 · Three web questions at once.

**Run on:** Kali `.10`

```bash
sudo nmap -n --script http-title,http-server-header,http-methods -p 80,8000 192.168.56.30
```

| Part | What it does |
|---|---|
| `-n` | no name lookup |
| `--script http-title,http-server-header,http-methods` | several scripts, separated by commas |
| `-p 80,8000` | both web ports |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up (0.000030s latency).
PORT     STATE SERVICE
80/tcp   open  http
|_http-server-header: nginx/1.24.0 (Ubuntu)
| http-methods:
|_  Supported Methods: GET HEAD
|_http-title: Welcome to nginx!
8000/tcp open  http-alt
| http-methods:
|_  Supported Methods: GET HEAD
|_http-server-header: SimpleHTTP/0.6 Python/3.13.18
|_http-title: Directory listing for /
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Nmap done: 1 IP address (1 host up) scanned in 0.21 seconds
```

- `Directory listing for /`: port 8000 is showing its files to everyone
- `Supported Methods`: what a client may ask for
- `SimpleHTTP/0.6 Python`: someone left a test server running

</details>

💡 Port 8000 is the interesting one. Forgotten test servers are a classic finding.

### 20 · What does this script do? Is it safe?

**Run on:** Kali `.10`

```bash
nmap --script-help ftp-anon
```

| Part | What it does |
|---|---|
| `--script-help` | print the description. Sends nothing |
| `ftp-anon` | script name, a group, or a pattern such as "http-*" |

<details><summary>Real output, and how to read it</summary>

```text
ftp-anon
Categories: default auth safe
https://nmap.org/nsedoc/scripts/ftp-anon.html
  Checks if an FTP server allows anonymous logins.
  If anonymous is allowed, gets a directory listing of the root directory
  and highlights writeable files.
```

- `Categories: default auth safe`: look for “safe”. “intrusive” or “dos” can disturb the target

</details>

💡 Read the category before you run any script, even in your lab. It is a habit that keeps you employed.

## Advanced: firewall, evidence, defence

### 21 · Guess the operating system.

**Run on:** Kali `.10`

```bash
sudo nmap -n -O -p 21,22,23 192.168.56.30
```

| Part | What it does |
|---|---|
| `sudo` | needs root |
| `-n` | no name lookup |
| `-O` | compare TCP/IP habits with a fingerprint database |
| `-p 21,22,23` | it needs at least one open and one closed port |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up (0.000078s latency).
PORT   STATE  SERVICE
21/tcp open   ftp
22/tcp open   ssh
23/tcp closed telnet
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
No exact OS matches for host (If you know what OS is running on it, see https://nmap.org/submit/ ).
TCP/IP fingerprint:
OS:SCAN(V=7.94SVN%E=4%D=12/26%OT=21%CT=23%CU=42630%PV=Y%DS=1%DC=D%G=Y%M=080
OS:027%TM=6B2FEA36%P=x86_64-pc-linux-gnu)SEQ(SP=103%GCD=1%ISR=108%TI=Z%CI=Z
OS:%II=I%TS=21)SEQ(SP=104%GCD=1%ISR=108%TI=Z%CI=Z%II=I%TS=21)OPS(O1=M5B4ST1
OS:1NWA%O2=M5B4ST11NWA%O3=M5B4NNT11NWA%O4=M5B4ST11NWA%O5=M5B4ST11NWA%O6=M5B
OS:4ST11)WIN(W1=FE88%W2=FE88%W3=FE88%W4=FE88%W5=FE88%W6=FE88)ECN(R=Y%DF=Y%T
OS:=40%W=FAF0%O=M5B4NNSNWA%CC=Y%Q=)T1(R=Y%DF=Y%T=40%S=O%A=S+%F=AS%RD=0%Q=)T
OS:2(R=N)T3(R=N)T4(R=Y%DF=Y%T=40%W=0%S=A%A=Z%F=R%O=%RD=0%Q=)T5(R=Y%DF=Y%T=4
OS:0%W=0%S=Z%A=S+%F=AR%O=%RD=0%Q=)T6(R=Y%DF=Y%T=40%W=0%S=A%A=Z%F=R%O=%RD=0%
OS:Q=)T7(R=Y%DF=Y%T=40%W=0%S=Z%A=S+%F=AR%O=%RD=0%Q=)U1(R=Y%DF=N%T=40%IPL=16
OS:4%UN=0%RIPL=G%RID=G%RIPCK=G%RUCK=G%RUD=G)IE(R=Y%DFI=N%T=40%CD=S)
Network Distance: 1 hop
Nmap done: 1 IP address (1 host up) scanned in 11.42 seconds
```

- `No exact OS matches`: an honest answer. Our kernel is newer than this Nmap's database
- `Network Distance: 1 hop`: same network, no router between

</details>

💡 -O is a guess, never a fact. Confirm with banners: the SSH banner already said Ubuntu.

### 22 · Map the firewall, not the services.

**Run on:** Kali `.10`

```bash
sudo nmap -n -sA -p 80,3306 192.168.56.30
```

| Part | What it does |
|---|---|
| `sudo` | needs root |
| `-n` | no name lookup |
| `-sA` | ACK scan: send an ACK out of nowhere. A reachable port answers RST |
| `-p 80,3306` | one normal port, one behind a firewall rule |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up (0.000030s latency).
PORT     STATE      SERVICE
80/tcp   unfiltered http
3306/tcp filtered   mysql
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Nmap done: 1 IP address (1 host up) scanned in 1.36 seconds
```

- `unfiltered http`: the packet got through. It does NOT say open
- `filtered   mysql`: the firewall ate it

</details>

💡 Ask two questions: -sS “is it open?” and -sA “is a firewall in front?”. Together they draw the firewall rule.

### 23 · See every packet Nmap sends and receives.

**Run on:** Kali `.10`

```bash
sudo nmap -n -Pn --packet-trace -p 22 192.168.56.30
```

| Part | What it does |
|---|---|
| `-n -Pn` | no names, no extra probes: less noise |
| `--packet-trace` | print each packet |
| `-p 22` | one port, so you can follow it |

<details><summary>Real output, and how to read it</summary>

```text
SENT (0.0296s) ARP who-has 192.168.56.30 tell 192.168.56.10
RCVD (0.0297s) ARP reply 192.168.56.30 is-at 08:00:27:00:00:30
SENT (0.1139s) TCP 192.168.56.10:46673 > 192.168.56.30:22 S ttl=43 id=40432 iplen=44  seq=891118721 win=1024 <mss 1460>
RCVD (0.1139s) TCP 192.168.56.30:22 > 192.168.56.10:46673 SA ttl=64 id=0 iplen=44  seq=1922915112 win=64240 <mss 1460>
Nmap scan report for 192.168.56.30
Host is up (0.000035s latency).
PORT   STATE SERVICE
22/tcp open  ssh
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Nmap done: 1 IP address (1 host up) scanned in 0.16 seconds
```

- `ARP who-has`: first: whose MAC address is that?
- `S ttl`: S = SYN, the knock
- `SA ttl`: SA = SYN-ACK, the door opens

</details>

💡 Wireshark inside Nmap. Use one port, or the screen floods.

### 24 · Which encryption does SSH accept?

**Run on:** Kali `.10`

```bash
nmap -n --script ssh2-enum-algos -p 22 192.168.56.30
```

| Part | What it does |
|---|---|
| `-n` | no name lookup |
| `--script ssh2-enum-algos` | list key exchange, ciphers and MACs |
| `-p 22` | SSH, Secure Shell |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up (0.000036s latency).
PORT   STATE SERVICE
22/tcp open  ssh
| ssh2-enum-algos:
|   kex_algorithms: (12)
|       sntrup761x25519-sha512@openssh.com
|       curve25519-sha256
|       curve25519-sha256@libssh.org
|       ecdh-sha2-nistp256
|       ecdh-sha2-nistp384
|       ecdh-sha2-nistp521
|       diffie-hellman-group-exchange-sha256
|       diffie-hellman-group16-sha512
|       diffie-hellman-group18-sha512
|       diffie-hellman-group14-sha256
|       ext-info-s
|       kex-strict-s-v00@openssh.com
|   server_host_key_algorithms: (4)
|       rsa-sha2-512
|       rsa-sha2-256
|       ecdsa-sha2-nistp256
|       ssh-ed25519
|   encryption_algorithms: (6)
|       chacha20-poly1305@openssh.com
|       aes128-ctr
|       aes192-ctr
|       aes256-ctr
|       aes128-gcm@openssh.com
|       aes256-gcm@openssh.com
|   mac_algorithms: (10)
|       umac-64-etm@openssh.com
|       umac-128-etm@openssh.com
|       hmac-sha2-256-etm@openssh.com
|       hmac-sha2-512-etm@openssh.com
|       hmac-sha1-etm@openssh.com
|       umac-64@openssh.com
|       umac-128@openssh.com
|       hmac-sha2-256
|       hmac-sha2-512
|       hmac-sha1
|   compression_algorithms: (2)
|       none
|_      zlib@openssh.com
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Nmap done: 1 IP address (1 host up) scanned in 0.18 seconds
```

- `sntrup761x25519-sha512`: key exchange that also resists quantum computers
- `hmac-sha1`: old. A hardening review would remove it

</details>

💡 A real audit step: compare this list with your company's allowed list.

### 25 · Save the scan in three formats.

**Run on:** Kali `.10`

```bash
sudo nmap -n -sV -oA before 192.168.56.30
```

| Part | What it does |
|---|---|
| `-n` | no name lookup |
| `-sV` | versions too |
| `-oA before` | write before.nmap (people), before.gnmap (grep), before.xml (programs) |

<details><summary>Real output, and how to read it</summary>

```text
Nmap scan report for 192.168.56.30
Host is up (0.0000020s latency).
Not shown: 995 closed tcp ports (reset)
PORT     STATE    SERVICE VERSION
21/tcp   open     ftp     vsftpd 3.0.5
22/tcp   open     ssh     OpenSSH 9.6p1 Ubuntu 3ubuntu13.20 (Ubuntu Linux; protocol 2.0)
80/tcp   open     http    nginx 1.24.0 (Ubuntu)
3306/tcp filtered mysql
8000/tcp open     http    SimpleHTTPServer 0.6 (Python 3.13.18)
MAC Address: 08:00:27:00:00:30 (Oracle VirtualBox virtual NIC)
Service Info: OSs: Unix, Linux; CPE: cpe:/o:linux:linux_kernel
Nmap done: 1 IP address (1 host up) scanned in 7.51 seconds
```

- `8000/tcp open`: remember this one. We close it in the next part

</details>

💡 Always save. A scan you did not save cannot be compared later.

### 26 · Turn the XML into an inventory.

**Run on:** Kali `.10`

```bash
python3 demo/parse_nmap.py before.xml
```

| Part | What it does |
|---|---|
| `python3` | runs the script from this week's demo folder |
| `before.xml` | reads the saved file. Sends nothing |
| `--csv out.csv` | optional: also write a spreadsheet file |

<details><summary>Real output, and how to read it</summary>

```text
=== 192.168.56.30 — 4 open port(s) ===
       PORT  SERVICE      VERSION
     21/tcp  ftp          vsftpd 3.0.5
     22/tcp  ssh          OpenSSH 9.6p1 Ubuntu 3ubuntu13.20
     80/tcp  http         nginx 1.24.0
   8000/tcp  http         SimpleHTTPServer 0.6
  FINDINGS:
    - port 21: exact version exposed -> 'vsftpd 3.0.5' (map to CVEs; hide/patch)
    - port 22: exact version exposed -> 'OpenSSH 9.6p1 Ubuntu 3ubuntu13.20' (map to CVEs; hide/patch)
    - port 80: exact version exposed -> 'nginx 1.24.0' (map to CVEs; hide/patch)
    - port 80: web service -> follow up with http-enum / http-title / a browser
    - port 8000: exact version exposed -> 'SimpleHTTPServer 0.6' (map to CVEs; hide/patch)
    - port 8000: web service -> follow up with http-enum / http-title / a browser
summary: 1 host(s) up, 4 open port(s) total.
```

- `FINDINGS`: the to-do list, made by code

</details>

💡 One host or 200, the command is the same. This is where automation starts.

### 27 · The view from inside the target.

**Run on:** the target `.30`

```bash
sudo ss -tlnp
```

| Part | What it does |
|---|---|
| `ss` | socket statistics |
| `-t` | TCP |
| `l` | -l: listening only |
| `n` | -n: numbers, not names |
| `p` | -p: which program owns it |

<details><summary>Real output, and how to read it</summary>

```text
State  Recv-Q Send-Q Local Address:Port Peer Address:PortProcess
LISTEN 0      5            0.0.0.0:8000      0.0.0.0:*    users:(("python3",pid=21837,fd=3))
LISTEN 0      4096       127.0.0.1:199       0.0.0.0:*    users:(("snmpd",pid=21834,fd=7))
LISTEN 0      32           0.0.0.0:21        0.0.0.0:*    users:(("vsftpd",pid=21831,fd=3))
LISTEN 0      128          0.0.0.0:22        0.0.0.0:*    users:(("sshd",pid=21829,fd=3))
LISTEN 0      511          0.0.0.0:80        0.0.0.0:*    users:(("nginx",pid=21827,fd=5),("nginx",pid=21826,f
```

- `0.0.0.0:8000`: 0.0.0.0 = every network card. The scanner can reach it
- `127.0.0.1:199`: 127.0.0.1 = this machine only. The scan never saw it

</details>

💡 Nmap shows the outside, ss shows the inside. The difference between the two is your firewall and your bind addresses.

### 28 · Catch a scan while it happens.

**Run on:** the target `.30`

```bash
sudo timeout 10 tcpdump -lnni enp0s8 'tcp[tcpflags] == tcp-syn' | cut -d' ' -f3 | cut -d. -f1-4 | grep . | sort | uniq -c
```

| Part | What it does |
|---|---|
| `timeout 10` | stop after 10 seconds |
| `tcpdump -lnni enp0s8` | capture on the lab card. Check your card's name with ip a |
| `'tcp[tcpflags] == tcp-syn'` | only pure SYN packets: new knocks |
| `cut -d' ' -f3 \| cut -d. -f1-4` | keep only the source address |
| `sort \| uniq -c` | count the lines per address |

<details><summary>Real output, and how to read it</summary>

```text
      1 
   1001 192.168.56.10
```

- `1001 192.168.56.10`: about a thousand new connections from one address: a scan

</details>

💡 Start it on the target, then scan from Kali within 10 seconds. In Level 3 this becomes an alert rule.

### 29 · What changed between two scans?

**Run on:** Kali `.10`

```bash
ndiff before.xml after.xml
```

| Part | What it does |
|---|---|
| `ndiff` | compares two saved scans. If missing: sudo apt install ndiff |
| `before.xml` | the old scan |
| `after.xml` | the new scan, saved after the fixes |

<details><summary>Real output, and how to read it</summary>

```text
-Nmap 7.94SVN scan initiated Sat Dec 26 21:54:24 2026 as: nmap -n -sV -oA before 192.168.56.30
+Nmap 7.94SVN scan initiated Sat Dec 26 21:54:39 2026 as: nmap -n -sV -oA after 192.168.56.30
 192.168.56.30, 08:00:27:00:00:30:
-Not shown: 995 closed ports
+Not shown: 996 closed ports
 PORT     STATE    SERVICE VERSION
-21/tcp   open     ftp     vsftpd 3.0.5
+21/tcp   filtered ftp
-80/tcp   open     http    nginx 1.24.0 (Ubuntu)
+80/tcp   open     http    nginx
-8000/tcp open     http    SimpleHTTPServer 0.6 (Python 3.13.18)
```

- `-21/tcp   open`: minus = how it was
- `+21/tcp   filtered`: plus = how it is now

</details>

💡 Run it weekly on your own network. A new open port you did not plan is an early alarm.
