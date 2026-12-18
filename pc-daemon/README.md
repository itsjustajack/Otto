# Astra PC daemon — setup

The PC daemon is the small local service that lets Astra's bots run
commands on your own PC. It is **not installed or running anywhere yet**
— these are the steps to set it up when you want it.

## What you need

- A PC (Windows) with Python 3 installed. No other software.
- This file: `astra-pc-daemon.py` (Python standard library only).

## Run it (on the PC)

```powershell
cd <the folder you saved astra-pc-daemon.py in>
python astra-pc-daemon.py
```

It prints the address it is listening on (default
`http://127.0.0.1:8765`) and a token it generated for this run.
Keep that window open while you want Astra to reach the PC.

## Connect Astra to it (on the phone)

1. In Astra, open **Plugins**.
2. Under **PC daemon**, put the address in (for example
   `http://127.0.0.1:8765` if Astra is on the same PC, or the PC's
   Tailscale address, for example `http://100.66.251.112:8765`).
3. Paste the token the daemon printed.
4. Tap **Save**, then **Test connection** — it should say "Connected".

## Letting the phone reach it

By default the daemon only listens on `127.0.0.1`, so only that PC
can reach it. For the phone to reach it, start it bound to the PC's
Tailscale address instead:

```powershell
python astra-pc-daemon.py --bind 100.66.251.112 --token <pick-a-secret-token>
```

(Use your PC's own Tailscale address, not the one above — that one is
an example.) Only do this on a network you trust, and keep the token
secret: anyone with the address and the token can run commands as you.

To make the token stick between restarts, set it once and reuse it:

```powershell
$env:ASTRA_DAEMON_TOKEN = "<pick-a-secret-token>"
python astra-pc-daemon.py --bind 100.66.251.112
```

## What the bots can and cannot do with it

- A bot only runs a command after you approve it in the app
  (approval card — Allow once / Always allow / Deny).
- Each command runs in a fresh PowerShell, times out after 30 seconds,
  and its output is capped at 64 KB. If it times out, the whole
  process tree is killed.
- It cannot see your screen, move your mouse, or open apps for you —
  it runs commands and returns their text output. That is the honest
  scope of this first version.
