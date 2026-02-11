#!/usr/bin/env python3
"""Validate langgraph.json configuration before deployment.

Usage:
    python scripts/validate_config.py
    python scripts/validate_config.py --config config/langgraph.production.json
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from src.deployment.config_validator import main

if __name__ == "__main__":
    sys.exit(main())
