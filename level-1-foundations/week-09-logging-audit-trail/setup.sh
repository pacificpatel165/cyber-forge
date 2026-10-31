#!/usr/bin/env bash
# Week 9 one-time setup, run INSIDE the throwaway Ubuntu container.
set -e
apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
  rsyslog python3 jq >/dev/null
echo "Logging tools ready:"
echo "  local   : rsyslog + logger   (write and read /var/log)"
echo "  forward : logger -n          (send syslog over the network) + demo/syslog_collector.py"
echo "  audit   : python3            (audit_log.py emits JSONL events; log_analyze.py finds issues)"
echo "  samples : demo/samples/      real auth.log / auditd / journald excerpts to parse"
echo
echo "NOTE: journald and auditd do NOT run in this container (no systemd, no kernel audit)."
echo "      Part E of the lab has the REAL journald/auditd commands for your Ubuntu host."
echo
echo "Copy the demo helpers somewhere writable, then start local logging + a collector:"
echo "    cp -r /lab/demo ~/demo && cd ~/demo"
echo "    rsyslogd                               # local syslog daemon (no systemd needed)"
echo "    python3 syslog_collector.py &          # a central collector on 127.0.0.1:5514"
