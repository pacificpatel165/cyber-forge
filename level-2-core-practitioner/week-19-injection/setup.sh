#!/usr/bin/env bash
# setup.sh: run INSIDE the disposable container (see start-lab.sh).
set -e
echo "== installing the web lab =="
apt-get update -qq && apt-get install -y -qq curl >/dev/null
pip install -q -r /lab/demo/requirements.txt
cp -r /lab/demo /root/demo
echo
echo "Ready. Try:"
echo "  cd /root/demo && python3 -B test_app.py"
echo "  uvicorn app:app --host 127.0.0.1 --port 8019 &"
