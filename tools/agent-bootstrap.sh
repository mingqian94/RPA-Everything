#!/bin/sh
set -eu

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

sh tools/setup.sh "$@"
PYTHON="$ROOT/.venv/bin/python"

echo "\n[check] Running safe doctor setup"
"$PYTHON" run.py harness/doctor --fix --required-only

echo "\n[demo] Running the no-key lifecycle preview"
"$PYTHON" run.py harness/demo

echo "\nBootstrap complete."
echo "A separate model key is optional when a desktop Agent drives MCP/CLI."
echo 'Next safe command: .venv/bin/python run.py harness/clarify -- --goal "<describe the user workflow>"'
