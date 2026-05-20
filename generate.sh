#!/bin/bash
# DevVPN — Generate all configs + QR codes
set -e

cd "$(dirname "$0")"

if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
else
    source .venv/bin/activate
fi

python tools/generate_configs.py "$@"
