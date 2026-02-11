#!/usr/bin/env bash
# Build a production Docker image for the LangGraph application.
#
# Usage:
#   ./scripts/build.sh                          # Uses default tag
#   ./scripts/build.sh my-app:v1.0              # Custom tag
#   ./scripts/build.sh my-app:latest --pull     # Pull latest base image
#
# Prerequisites:
#   - Docker installed and running
#   - pip install langgraph-cli

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
CONFIG_PATH="${PROJECT_ROOT}/config/langgraph.json"

# Default image tag
IMAGE_TAG="${1:-langgraph-app:latest}"
shift 2>/dev/null || true

# Verify config exists
if [ ! -f "$CONFIG_PATH" ]; then
    echo "Error: Config file not found at $CONFIG_PATH"
    exit 1
fi

echo "Building Docker image: $IMAGE_TAG"
echo "Config: $CONFIG_PATH"
echo ""

cd "$PROJECT_ROOT"
langgraph build -t "$IMAGE_TAG" --config "$CONFIG_PATH" "$@"

echo ""
echo "Build complete: $IMAGE_TAG"
echo "Run with: docker run -p 8000:8000 $IMAGE_TAG"
