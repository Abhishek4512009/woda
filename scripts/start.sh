#!/usr/bin/env bash
# Start WODA: create venv if needed, install package, launch realtime viewer.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

PYTHON="${PYTHON:-python3}"
VENV="$ROOT/.venv"

if [[ ! -d "$VENV" ]]; then
  echo "Creating virtualenv at .venv …"
  "$PYTHON" -m venv "$VENV"
fi

# shellcheck disable=SC1091
source "$VENV/bin/activate"

echo "Installing / updating WODA (editable + viz) …"
python -m pip install -q -U pip setuptools wheel
python -m pip install -q -e ".[viz]"

WORLD="configs/worlds/spring_tide.yaml"
if [[ $# -gt 0 && ! "$1" =~ ^- ]]; then
  WORLD="$1"
  shift
fi

echo "Launching realtime viewer ($WORLD) …"
echo "  Keys: p/space = pause, r = restart, q = quit"
exec python scripts/run_realtime.py --world "$WORLD" "$@"
