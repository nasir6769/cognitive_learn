#!/bin/bash
set -eu
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
cd "$(dirname "$0")"
PORT=8029
if [ -x .venv/bin/python ]; then PY=.venv/bin/python
elif [ -x "../CognitiveLearn_Repo_Review/private/test-venv/bin/python" ]; then PY="../CognitiveLearn_Repo_Review/private/test-venv/bin/python"
else
  python3 -m venv .venv
  .venv/bin/python -m pip install -r requirements.txt
  PY=.venv/bin/python
fi
if [ ! -d dist ]; then npm install && npm run build; fi
# Use a separate local Postgres cluster, never a user's existing database.
# Run with COGNITIVE_SQLITE=1 ./start.command for the portable one-file database.
if [ "${COGNITIVE_SQLITE:-0}" != "1" ] && command -v initdb >/dev/null && command -v pg_ctl >/dev/null && "$PY" -c 'import psycopg' 2>/dev/null; then
  mkdir -p .pgsocket
  if [ ! -d .pgdata ]; then initdb -D .pgdata -A trust -U cognitive --no-locale --encoding=UTF8 >/dev/null; fi
  if ! pg_ctl -D .pgdata status >/dev/null 2>&1; then
    pg_ctl -D .pgdata -l "$PWD/postgres.log" -o "-p 55439 -h 127.0.0.1" start >/dev/null
  fi
  export COGNITIVE_DB="postgresql+psycopg://cognitive@127.0.0.1:55439/postgres"
fi
MODEL_PID=""
if command -v ollama >/dev/null && [ -f "$HOME/.ollama/models/manifests/registry.ollama.ai/library/qwen2.5/1.5b" ]; then
  if ! curl -fsS --max-time 2 http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
    OLLAMA_HOST=127.0.0.1:11434 OLLAMA_NO_CLOUD=1 ollama serve >ollama.log 2>&1 &
    MODEL_PID=$!
  fi
fi
cleanup() { if [ -n "$MODEL_PID" ]; then kill "$MODEL_PID" 2>/dev/null || true; fi; }
trap cleanup EXIT
(sleep 2; open "http://127.0.0.1:$PORT") &
echo "CognitiveLearn: http://127.0.0.1:$PORT  (Ctrl+C to stop)"
"$PY" -m uvicorn main:app --host 127.0.0.1 --port "$PORT"
