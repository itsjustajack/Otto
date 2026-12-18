#!/usr/bin/env python3
"""Astra PC daemon — the small local service that lets Astra's bots run
commands on your own PC (the "PC-as-the-computer" pattern, learned from
Grok Bot's local-exec-daemon idea, rebuilt here in original code).

What it is
----------
A tiny HTTP service, Python standard library only, no dependencies.
Astra (on the phone) talks to it at the address you put in
Plugins -> PC daemon. Every command you run is one you approved in
the app first (approval card), and the daemon only listens where you
tell it to.

Endpoints
---------
  GET  /health          -> {"ok": true}  (Astra's "Test connection" uses this)
  POST /exec            -> {"command": "...", "input": "..."} -> {"ok": bool,
                           "output": str, "code": int, "error": str}
                           The optional "input" (max 2000 chars) is piped to
                           the command's stdin — that is how taking over
                           works: the user types the password / 2FA code /
                           CAPTCHA answer in Astra and it reaches the
                           waiting command. Nothing is stored.
                           Runs the command in PowerShell (pwsh if present,
                           otherwise Windows PowerShell) on Windows, or
                           /bin/sh elsewhere. One fresh shell per command
                           (not a stateful shell — that is a later step).
                           Timeout 30 s, output capped at 64 KB, and the
                           whole process tree is killed on timeout.
  GET  /graph           -> the graphify graph.json for this PC (token-guarded).
                           Astra's Memory view -> Graphify loads it and draws
                           the real knowledge graph on its knowledge map.
                           The file is built by graphify itself (see
                           astra-graphify.py); the daemon only serves it.
  GET  /disk            -> {"ok": bool, "path": "C:\\", "total": N,
                           "used": N, "free": N}  (token-guarded)
                           Free space on the PC, for the Devices screen.
  GET  /graph/status    -> {"ok": bool, "nodes": N, "edges": N,
                           "source": "...", "built_at": "...", ...}
                           Token-guarded. Says plainly when no graph exists yet.

Security
--------
  * Binds to 127.0.0.1 by default — only this PC can reach it.
  * /exec needs a Bearer token. Set it with --token or the
    ASTRA_DAEMON_TOKEN environment variable. If you set neither, a
    random token is generated and printed — paste it into Astra.
  * To let the phone reach it, bind the PC's Tailscale (or LAN) address:
        python astra-pc-daemon.py --bind 100.x.x.x --token <your-token>
    and put http://100.x.x.x:8765 in Astra. Only do that on a network
    you trust, and keep the token secret — anyone with the address and
    the token can run commands as you.

Run it
------
  Windows:  python astra-pc-daemon.py
            (or: py -3 astra-pc-daemon.py)
  Options:  --bind HOST (default 127.0.0.1)
            --port PORT (default 8765)
            --token TOKEN (default: ASTRA_DAEMON_TOKEN, else random)

This is NOT installed or running anywhere yet — run it yourself on the
PC when you want Astra's bots to do PC work. Astra says plainly in the
app when the daemon is not set up.
"""
import argparse
import json
import os
import secrets
import shutil
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TIMEOUT_S = 30
OUTPUT_CAP = 64 * 1024
GRAPH_CAP_BYTES = 8 * 1024 * 1024  # never serve a graph.json bigger than 8 MB

TOKEN = None
GRAPH_PATH = None  # path to graphify-out/graph.json, set by --graph


def graph_status():
    """Read the graphify graph.json (if it exists) and summarise it.

    Returns (status_dict, graph_dict_or_None). The graph is read fresh
    on every call so a rebuild shows up without restarting the daemon.
    Only the counts and metadata are computed here; the app draws the
    graph itself from the JSON.
    """
    if not GRAPH_PATH or not os.path.isfile(GRAPH_PATH):
        return ({"ok": False, "has_graph": False,
                 "error": "No graphify graph found yet. Run "
                          "astra-graphify.py <folder> on this PC first, "
                          "or point the daemon at a graph.json with --graph.",
                 "graph_path": GRAPH_PATH or ""}, None)
    try:
        size = os.path.getsize(GRAPH_PATH)
        if size > GRAPH_CAP_BYTES:
            return ({"ok": False, "has_graph": False,
                     "error": "graph.json is %d bytes — over the 8 MB cap, "
                              "so it is not served." % size,
                     "graph_path": GRAPH_PATH}, None)
        with open(GRAPH_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        nodes = data.get("nodes") or []
        links = data.get("links") or data.get("edges") or []
        communities = {n.get("community", 0) for n in nodes}
        built = data.get("built_at") or data.get("generated_at") or ""
        mtime = os.path.getmtime(GRAPH_PATH)
        import datetime
        return ({"ok": True, "has_graph": True,
                 "nodes": len(nodes), "edges": len(links),
                 "communities": len(communities),
                 "graph_path": GRAPH_PATH, "bytes": size,
                 "built_at": built or datetime.datetime.fromtimestamp(
                     mtime).isoformat(timespec="seconds"),
                 "source": "graphify (Graphify-Labs/graphify, Apache-2.0), "
                           "run on this PC"}, data)
    except Exception as e:  # bad JSON, unreadable file — say so plainly
        return ({"ok": False, "has_graph": False,
                 "error": "graph.json could not be read: %s" % e,
                 "graph_path": GRAPH_PATH}, None)


def run_command(command, stdin_text=None):
    """Run one command, whole-tree kill on timeout, capped output.

    stdin_text (optional, max 2000 chars) is piped to the command's stdin —
    the take-over path: a password / 2FA code / CAPTCHA answer the user
    typed in Astra reaches the waiting command. Nothing is stored."""
    if os.name == "nt":
        # pwsh preferred (stateful-ish features, modern), 5.1 fallback.
        for exe in ("pwsh.exe", "powershell.exe"):
            try:
                proc = subprocess.Popen(
                    [exe, "-NoProfile", "-Command", command],
                    stdout=subprocess.PIPE, stdin=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
                )
                break
            except FileNotFoundError:
                continue
        else:
            return {"ok": False, "output": "", "code": -1,
                    "error": "No PowerShell found on this PC."}
    else:
        proc = subprocess.Popen(
            ["/bin/sh", "-c", command],
            stdout=subprocess.PIPE, stdin=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
    try:
        out, _ = proc.communicate(input=(stdin_text.encode("utf-8") if stdin_text else None), timeout=TIMEOUT_S)
        text = out.decode("utf-8", "replace")
        if len(text) > OUTPUT_CAP:
            text = text[:OUTPUT_CAP] + "\n…[output truncated at 64 KB]"
        return {"ok": proc.returncode == 0, "output": text,
                "code": proc.returncode, "error": ""}
    except subprocess.TimeoutExpired:
        kill_tree(proc.pid)
        try:
            proc.communicate(timeout=5)
        except Exception:
            pass
        return {"ok": False, "output": "",
                "code": -1,
                "error": "Command timed out after %d s — killed." % TIMEOUT_S}


def kill_tree(pid):
    """Kill a process and its children."""
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            os.killpg(pid, 9)
    except Exception:
        try:
            os.kill(pid, 9)
        except Exception:
            pass


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        sys.stderr.write("[astra-daemon] " + fmt % args + "\n")

    def _send(self, status, obj):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _check_token(self):
        auth = self.headers.get("Authorization", "")
        return (not TOKEN) or auth == "Bearer " + TOKEN

    def do_GET(self):
        path = self.path.rstrip("/")
        if path == "/health":
            self._send(200, {"ok": True, "service": "astra-pc-daemon"})
            return
        if path == "/disk":
            if not self._check_token():
                self._send(401, {"ok": False, "error": "bad or missing token"})
                return
            try:
                total, used, free = shutil.disk_usage("C:\\" if os.name == "nt" else "/")
                self._send(200, {"ok": True,
                                 "path": "C:\\" if os.name == "nt" else "/",
                                 "total": total, "used": used, "free": free})
            except Exception as e:
                self._send(200, {"ok": False, "error": "disk info unavailable: %s" % e})
            return
        if path in ("/graph", "/graph/status"):
            if not self._check_token():
                self._send(401, {"ok": False, "error": "bad or missing token"})
                return
            status, data = graph_status()
            if path == "/graph/status":
                self._send(200, status)
                return
            if not status.get("has_graph"):
                self._send(404, status)
                return
            self._send(200, data)  # the real graphify graph.json, as-is
            return
        self._send(404, {"ok": False, "error": "unknown path"})

    def do_POST(self):
        if self.path.rstrip("/") != "/exec":
            self._send(404, {"ok": False, "error": "unknown path"})
            return
        if not self._check_token():
            self._send(401, {"ok": False, "error": "bad or missing token"})
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            self._send(400, {"ok": False, "error": "bad JSON"})
            return
        command = (data.get("command") or "").strip()
        if not command:
            self._send(400, {"ok": False, "error": "no command given"})
            return
        if len(command) > 8000:
            self._send(400, {"ok": False, "error": "command too long"})
            return
        stdin_text = data.get("input") or ""
        if not isinstance(stdin_text, str) or len(stdin_text) > 2000:
            self._send(400, {"ok": False, "error": "input too long"})
            return
        sys.stderr.write("[astra-daemon] exec: %s\n" % command[:200])
        result = run_command(command, stdin_text or None)
        self._send(200, result)


def main():
    global TOKEN, GRAPH_PATH
    ap = argparse.ArgumentParser(description="Astra PC daemon")
    ap.add_argument("--bind", default="127.0.0.1",
                    help="address to listen on (default 127.0.0.1)")
    ap.add_argument("--port", type=int, default=8765,
                    help="port to listen on (default 8765)")
    ap.add_argument("--token", default=os.environ.get("ASTRA_DAEMON_TOKEN", ""),
                    help="Bearer token (default: $ASTRA_DAEMON_TOKEN, else random)")
    ap.add_argument("--graph", default=os.environ.get(
        "ASTRA_GRAPH_JSON", os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "graphify-out", "graph.json")),
                    help="path to graphify-out/graph.json to serve at "
                         "GET /graph (default: $ASTRA_GRAPH_JSON, else "
                         "graphify-out/graph.json next to this script)")
    args = ap.parse_args()
    TOKEN = args.token or secrets.token_urlsafe(24)
    GRAPH_PATH = args.graph
    if not args.token:
        print("No token set — generated one for this run:")
        print("  TOKEN: %s" % TOKEN)
        print("Paste it into Astra -> Plugins -> PC daemon (token field).")
        print("It changes every restart unless you set --token or")
        print("ASTRA_DAEMON_TOKEN, so set one if you want it to stick.")
    server = ThreadingHTTPServer((args.bind, args.port), Handler)
    print("Astra PC daemon listening on http://%s:%d" % (args.bind, args.port))
    print("Health: GET /health   Run: POST /exec {\"command\": \"...\", \"input\": \"...\"}")
    print("Graph:  GET /graph (token)   Status: GET /graph/status (token)   Disk: GET /disk (token)")
    print("Graph file: %s (%s)" % (GRAPH_PATH,
          "found" if os.path.isfile(GRAPH_PATH) else "not built yet — run astra-graphify.py"))
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
