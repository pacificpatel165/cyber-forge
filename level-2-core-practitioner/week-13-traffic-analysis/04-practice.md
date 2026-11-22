# Week 13 · Traffic analysis — Practice session

> Time: ~30–45 min. One guided drill, one from-memory drill. Capture only your own lab or the provided pcap.

## Do this

- [ ] **Guided room — TryHackMe "Wireshark: The Basics" (free).** Room: `tryhackme.com/room/wiresharkthebasics`. It walks packet navigation, display filters, Follow TCP Stream, and finding credentials in a capture — against pcaps THM provides, so it's fully legal. Do the filtering and stream-following tasks. (Optional follow-on: the "Zeek" / "Brim" rooms for the flow view.)
- [ ] **From-memory drill on YOUR lab (no notes).** From Kali, reproduce the whole chain without looking at `02-lab.md`:
  1. `sudo tcpdump -i eth1 -w drill.pcap` in one shell; in another, `nmap -sT 192.168.56.20` then Ctrl-C the capture.
  2. In Wireshark/tshark, use a display filter to count the scan's SYN probes.
  3. Open an FTP or Telnet session to Metasploitable `.20`, capture it, and **Follow TCP Stream** to recover the `USER`/`PASS` in the clear.
  4. `zeek -r drill.pcap` (or use `demo/samples/conn.log`), then `python3 demo/flow_analyze.py conn.log`.
  5. Write the scan finding and the cleartext finding into `notes.md`, in your own words, with the fix for each.

## Success criteria

Unaided, you can: capture live, isolate the scan with a display filter, recover one cleartext credential by following a stream, produce `conn.log` with Zeek, and have `flow_analyze.py` flag the scan + cleartext flows. Bonus: capture an SSH or HTTPS session and confirm you **cannot** read its payload — then explain the difference to a teammate in two sentences.

## Optional — revisit later

- [ ] *Optional:* capture the three-way handshake alone (`tcp.flags.syn==1`) and annotate `SYN → SYN-ACK → ACK` on screen — reinforces Week 12.
- [ ] *Optional:* skim Zeek's other logs on your capture (`http.log`, `dns.log`, `ssl.log`) — you don't need them all now; just know they exist for Level 3's detection work.

## Blockers / notes

-
