#!/bin/bash
# Starts all A2A agents in the background and stops them together on Ctrl+C.
# The TTS MCP server is not started here: it uses stdio, so the Story Agent
# launches it as a subprocess when it needs it.
#
# Usage: ./run_agents.sh                   (uses .venv/bin/python)
#        AGENTS_PYTHON=python3 ./run_agents.sh

set -u

cd "$(dirname "$0")"

PYTHON="${AGENTS_PYTHON:-.venv/bin/python}"

# name:path, in start order. Agents discover each other lazily, so the order
# only affects how the logs look at startup.
AGENTS="
vision:agents/vision/main.py
story-text:agents/story-text/main.py
image:agents/image/main.py
story:agents/story/main.py
"

if [ ! -x "$PYTHON" ] && ! command -v "$PYTHON" >/dev/null 2>&1; then
    echo "Python not found: $PYTHON (create .venv or set AGENTS_PYTHON)" >&2
    exit 1
fi

if ! curl -s --max-time 2 "${OLLAMA_URL:-http://localhost:11434}/api/version" >/dev/null; then
    echo "Warning: Ollama is not responding, Vision and text agents will fail." >&2
fi

# Lets agents import core.* when run by file path (works with "story-text" too).
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"

PIDS=""

# Stop the agents started by this script on exit or Ctrl+C.
cleanup() {
    trap - EXIT INT TERM
    if [ -n "$PIDS" ]; then
        kill $PIDS 2>/dev/null
        wait $PIDS 2>/dev/null
    fi
    echo "all agents stopped"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

prefix() {
    while IFS= read -r line; do
        printf '[%s] %s\n' "$1" "$line"
    done
}

for entry in $AGENTS; do
    name="${entry%%:*}"
    path="${entry#*:}"

    if [ ! -f "$path" ]; then
        echo "[$name] missing $path, skipped" >&2
        continue
    fi

    # $! is the Python process itself, so cleanup can stop it directly.
    "$PYTHON" -u "$path" > >(prefix "$name") 2>&1 &
    PIDS="$PIDS $!"
    echo "[$name] started (pid $!)"
done

wait
