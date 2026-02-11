#!/usr/bin/env bash
# Start the LangGraph development server with hot reloading.
#
# Usage:
#   ./scripts/dev.sh
#   ./scripts/dev.sh --port 3000
#   ./scripts/dev.sh --no-browser
#
# Prerequisites:
#   pip install "langgraph-cli[inmem]"

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
CONFIG_PATH="${PROJECT_ROOT}/config/langgraph.json"

# Verify config exists
if [ ! -f "$CONFIG_PATH" ]; then
    echo "Error: Config file not found at $CONFIG_PATH"
    exit 1
fi

# Verify .env file exists
ENV_FILE="${PROJECT_ROOT}/.env"
if [ ! -f "$ENV_FILE" ]; then
    echo "Warning: .env file not found at $ENV_FILE"
    echo "Copy config/.env.example to .env and fill in your API keys"
fi

echo "Starting LangGraph development server..."
echo "Config: $CONFIG_PATH"
echo ""

cd "$PROJECT_ROOT"
langgraph dev --config "$CONFIG_PATH" "$@"
