#!/usr/bin/env python3
"""
syslog_collector.py — a tiny central log collector, in ~30 lines of stdlib.

This stands in for the "collector" tier (rsyslog server / Elastic / Splunk) that a
fleet of devices forwards their logs to. It listens for syslog messages over the
network (UDP, the classic syslog transport) and appends every line to a file, so
you can watch logs from a "device" arrive on a separate "collector".

Run it (in one shell):
    python3 syslog_collector.py            # listens on 127.0.0.1:5514, writes ~/collected.log
Then from another shell, forward a log line to it:
    logger -n 127.0.0.1 -P 5514 -d --rfc5424 "user=alice action=login outcome=success"

Stop with Ctrl-C.
"""
import os, sys, socketserver, datetime

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5514
OUT = os.path.expanduser("~/collected.log")


class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        line = self.request[0].decode(errors="replace").rstrip("\n")
        stamp = datetime.datetime.now().strftime("%H:%M:%S")
        with open(OUT, "a") as f:
            f.write(line + "\n")
        print("[%s] collector <- %s" % (stamp, line), flush=True)


if __name__ == "__main__":
    print("collector listening on 127.0.0.1:%d (UDP), writing %s — Ctrl-C to stop" % (PORT, OUT))
    try:
        socketserver.UDPServer(("127.0.0.1", PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        print("\nstopped.")
