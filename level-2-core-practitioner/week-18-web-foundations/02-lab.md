# Week 18 · Lab: HTTP, cookies and sessions

> [!IMPORTANT]
> **Start clean, even if you jumped straight to this week.**
> **You need:** Python 3 and the virtual environment below. Port 8018 free. No VM needed.
> From the repo folder, list leftovers from any week, then remove them:
> ```bash
> bash tools/lab-reset.sh          # lists only
> bash tools/lab-reset.sh --yes    # removes what was listed
> ```

> [!CAUTION]
> **Critical: this app is deliberately vulnerable.** Keep it on `127.0.0.1`. Never use `--host 0.0.0.0`, never put it on a shared or internet-facing machine, and stop it (Ctrl+C) when you finish. Test only systems you own or are allowed to test.

## Set up once (WSL or Kali)

```bash
sudo apt install -y python3-venv curl
python3 -m venv ~/venv-weblab            # outside the repo
source ~/venv-weblab/bin/activate        # repeat this line in every new terminal
pip install -r demo/requirements.txt
```

## Part A: run the app and break it

Terminal 1:
```bash
cd demo
uvicorn app:app --host 127.0.0.1 --port 8018
```
Terminal 2: work through [`06-commands.md`](06-commands.md) from top to bottom. Each command shows the output to expect.

## Part B: prove the fixes

```bash
cd demo && python3 -B test_app.py        # every line should say PASS
```
Then open `app.py` and read each `/vuln/` route next to its `/safe/` twin. Change one fix on purpose, run the test again, watch it FAIL, and put it back.

## Part C: Juice Shop and Burp Suite

> [!CAUTION]
> Juice Shop is deliberately vulnerable. Publish it on `127.0.0.1` only. Not run when the lab was written.

```bash
docker run --rm -p 127.0.0.1:3000:3000 bkimminich/juice-shop
```
Install Burp Suite Community Edition, use **Proxy → Open browser**, visit `http://127.0.0.1:3000`, and read your login request in **HTTP history**.

## Optional: attack it from Kali

> [!WARNING]
> Only on the host-only lab. This makes the weak app reachable by every machine on `192.168.56.0/24`. Stop it afterwards. If Week 16's `host.nft` is loaded on `.30`, port 8018 is blocked. Not run when the lab was written.

On Ubuntu `.30`, in `demo/`:
```bash
LAB_HOST=192.168.56.30 uvicorn app:app --host 192.168.56.30 --port 8018
```
From Kali, replace `127.0.0.1` with `192.168.56.30` in the commands.
