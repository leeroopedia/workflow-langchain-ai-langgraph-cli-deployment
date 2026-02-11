#!/usr/bin/env bash
# Deploy the LangGraph application using Docker Compose.
#
# Usage:
#   ./scripts/deploy.sh                     # Start with defaults
#   ./scripts/deploy.sh --port 9000         # Custom port
#   ./scripts/deploy.sh --watch             # Watch for file changes
#   ./scripts/deploy.sh --wait              # Wait until healthy
#
# Prerequisites:
#   - Docker and Docker Compose installed
#   - pip install langgraph-cli
#   - .env file with required API keys

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
CONFIG_PATH="${PROJECT_ROOT}/config/langgraph.json"

# Verify config
if [ ! -f "$CONFIG_PATH" ]; then
    echo "Error: Config file not found at $CONFIG_PATH"
    exit 1
fi

# Check for .env
ENV_FILE="${PROJECT_ROOT}/.env"
if [ ! -f "$ENV_FILE" ]; then
    echo "Error: .env file not found at $ENV_FILE"
    echo "Copy config/.env.example to .env and fill in your API keys"
    exit 1
fi

echo "Deploying LangGraph application..."
echo "Config: $CONFIG_PATH"
echo ""

cd "$PROJECT_ROOT"
langgraph up --config "$CONFIG_PATH" "$@"
