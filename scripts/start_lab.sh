#!/bin/bash
# Launch the proxy and Jupyter together, then clean up only these child processes.
set -euo pipefail
cd "$(dirname "$0")/.."
if ! command -v uv >/dev/null 2>&1; then
  echo "Install uv first, then run ./scripts/setup_lab.sh"
  exit 1
fi
PYTHON="$(uv run --locked python -c 'import sys; print(sys.executable)')"
PROXY_PORT="${PYRIT_PROXY_PORT:-8000}"
JUPYTER_PORT="${PYRIT_JUPYTER_PORT:-8888}"
"$PYTHON" - "$PROXY_PORT" "$JUPYTER_PORT" <<'PY'
import socket, sys
ports = [int(value) for value in sys.argv[1:]]
if len(set(ports)) != len(ports) or any(not 1024 <= p <= 65535 for p in ports):
    raise SystemExit('Choose distinct proxy/Jupyter ports between 1024 and 65535.')
for port in ports:
    with socket.socket() as sock:
        try:
            sock.bind(('127.0.0.1', port))
        except OSError:
            raise SystemExit(f'Local port {port} is already in use. Stop the earlier lab or choose another port.')
PY
"$PYTHON" scripts/prepare_models.py
proxy_pid=""
jupyter_pid=""
cleanup() {
  [[ -z "$jupyter_pid" ]] || kill "$jupyter_pid" 2>/dev/null || true
  [[ -z "$proxy_pid" ]] || kill "$proxy_pid" 2>/dev/null || true
  wait 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
"$PYTHON" -m uvicorn api.ModelInterface:app --host 127.0.0.1 --port "$PROXY_PORT" &
proxy_pid=$!
"$PYTHON" - "$PROXY_PORT" <<'PY'
import sys, time, urllib.request
url = f'http://127.0.0.1:{sys.argv[1]}/healthz'
for _ in range(50):
    try:
        with urllib.request.urlopen(url, timeout=1) as response:
            if response.status == 200:
                break
    except OSError:
        time.sleep(0.2)
else:
    raise SystemExit('The filter proxy did not become ready. Check its startup output.')
PY
"$PYTHON" -m jupyterlab --no-browser --ip=127.0.0.1 --port="$JUPYTER_PORT" --ServerApp.port_retries=0 &
jupyter_pid=$!
wait "$jupyter_pid"
