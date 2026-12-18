#!/usr/bin/env python3
"""Astra Graphify runner — build the knowledge graph on your PC with
real graphify (Graphify-Labs/graphify, Apache-2.0), exactly as it is.

What it does
------------
Runs `graphify <folder>` on a folder of your stuff (notes, docs, code)
and writes graphify-out/graph.json next to it. The Astra PC daemon
serves that file at GET /graph, and Astra's Memory view draws it on
its knowledge map. Nothing is faked: the graph is graphify's own
output, and the app shows it as-is.

Code alone needs no model and no key
------------------------------------
`graphify <folder> --code-only` maps code with tree-sitter AST only —
fully local, free, no API key, nothing leaves the PC.

Docs, notes and PDFs need a model for the semantic pass. On this PC
you already have one: llama.cpp serving Qwen3-1.7B. This script points
graphify at it as an OpenAI-compatible server, so the semantic pass is
free and local too:

    OPENAI_BASE_URL=http://127.0.0.1:18881/v1
    OPENAI_MODEL=Qwen3-1.7B-Instruct-Q4_K_M

(Those are the defaults this script uses when --full is given; change
them with --model-url / --model. If your llama-server runs on a
different port, pass --model-url http://127.0.0.1:PORT/v1.)

Install graphify first (once)
------------------------------
    pipx install graphifyy
    # or: uv tool install graphifyy
    # or: pip install graphifyy

Usage
-----
    python astra-graphify.py <folder>            # code only (free, no key)
    python astra-graphify.py <folder> --full     # code + docs, via local llama.cpp
    python astra-graphify.py <folder> --full --model-url http://127.0.0.1:18881/v1 --model Qwen3-1.7B-Instruct-Q4_K_M
    python astra-graphify.py <folder> --update   # rebuild only what changed

After it runs, start the Astra PC daemon in the same folder (or point
it at the graph with --graph <folder>/graphify-out/graph.json) and open
Astra -> Memory -> Graphify -> "Load from PC".
"""
import argparse
import os
import shutil
import subprocess
import sys

DEFAULT_MODEL_URL = "http://127.0.0.1:18881/v1"
DEFAULT_MODEL = "Qwen3-1.7B-Instruct-Q4_K_M"


def main():
    ap = argparse.ArgumentParser(description="Build Astra's knowledge graph with graphify")
    ap.add_argument("folder", help="folder of notes/docs/code to map")
    ap.add_argument("--full", action="store_true",
                    help="also map docs/notes (semantic pass) via the local model")
    ap.add_argument("--model-url", default=DEFAULT_MODEL_URL,
                    help="OpenAI-compatible base URL of the local model "
                         "(default: %(default)s)")
    ap.add_argument("--model", default=DEFAULT_MODEL,
                    help="model name the local server serves (default: %(default)s)")
    ap.add_argument("--update", action="store_true",
                    help="incremental rebuild: only what changed")
    args = ap.parse_args()

    folder = os.path.abspath(args.folder)
    if not os.path.isdir(folder):
        print("No such folder: %s" % folder)
        return 2
    exe = shutil.which("graphify")
    if not exe:
        print("graphify is not installed. Install it first (once):")
        print("    pipx install graphifyy")
        print("    # or: uv tool install graphifyy")
        return 2

    cmd = [exe, folder, "--no-viz"]
    env = dict(os.environ)
    if args.full:
        cmd += ["--backend", "openai"]
        env["OPENAI_BASE_URL"] = args.model_url
        env["OPENAI_MODEL"] = args.model
        print("Full run: docs + code, semantic pass via local model")
        print("  %s  (%s)" % (args.model_url, args.model))
        print("  (Make sure llama.cpp is running on this PC first.)")
    else:
        cmd += ["--code-only"]
        print("Code-only run: local AST, no key, nothing leaves the PC.")
        print("  (Use --full to also map docs/notes via the local model.)")
    if args.update:
        cmd += ["--update"]
    print("Running: %s" % " ".join(cmd))
    rc = subprocess.run(cmd, env=env).returncode
    if rc != 0:
        print("graphify exited with code %d" % rc)
        return rc
    out = os.path.join(folder, "graphify-out", "graph.json")
    if os.path.isfile(out):
        print("Graph built: %s (%d bytes)" % (out, os.path.getsize(out)))
        print("Start the Astra PC daemon and open Astra -> Memory -> "
              "Graphify -> 'Load from PC'.")
    else:
        print("graphify finished but no graph.json was written at %s" % out)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
