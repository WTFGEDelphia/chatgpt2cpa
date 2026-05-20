#!/usr/bin/env bash

set -euo pipefail

CUR_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$CUR_DIR"

HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8000}"
VENV_DIR="${VENV_DIR:-.venv}"
WHEEL_FILE="${WHEEL_FILE:-./chatgpt2cpa-0.1.0-py3-none-any.whl}"

echo "[INFO] Working directory: $CUR_DIR"
echo "[INFO] System python: $(command -v python || true)"

if [[ ! -f "$WHEEL_FILE" ]]; then
    echo "[ERROR] Wheel file not found: $WHEEL_FILE"
    exit 1
fi

if [[ ! -d "$VENV_DIR" ]]; then
    echo "[INFO] Creating virtual environment: $VENV_DIR"
    python -m venv "$VENV_DIR"
fi

# shellcheck disable=SC1090
source "$VENV_DIR/bin/activate"

echo "[INFO] Venv python: $(command -v python)"
echo "[INFO] Python version: $(python -V)"

echo "[INFO] Installing package: $WHEEL_FILE"
python -m pip install --upgrade pip
python -m pip install --upgrade "$WHEEL_FILE"

echo "[INFO] Starting chatgpt2cpa on ${HOST}:${PORT}"

exec python -m chatgpt2cpa \
    --host "$HOST" \
    --port "$PORT"
