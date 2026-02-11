"""Validate langgraph.json configuration files before deployment.

Provides pre-flight checks that catch common configuration
mistakes before running CLI commands.
"""

import json
import logging
import sys
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

REQUIRED_FIELDS = ["dependencies", "graphs"]
SUPPORTED_PYTHON_VERSIONS = ["3.11", "3.12", "3.13"]
VALID_GRAPH_PATH_PATTERN = r"^\./.+\.py:.+$"


def load_config(config_path: Path) -> dict[str, Any]:
    """Load and parse a langgraph.json configuration file.

    Args:
        config_path: Path to the langgraph.json file.

    Returns:
        Parsed configuration dictionary.

    Raises:
        FileNotFoundError: If the config file does not exist.
        json.JSONDecodeError: If the file is not valid JSON.
    """
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with open(config_path) as f:
        return json.load(f)


def validate_config(config: dict[str, Any]) -> list[str]:
    """Validate a langgraph.json configuration dictionary.

    Checks for required fields, valid Python version, graph path
    format, and dependency declarations.

    Args:
        config: Parsed configuration dictionary.

    Returns:
        List of validation error messages. Empty if valid.
    """
    errors: list[str] = []

    # Check required fields
    for field in REQUIRED_FIELDS:
        if field not in config:
            errors.append(f"Missing required field: '{field}'")

    # Validate Python version
    python_version = config.get("python_version", "3.11")
    if python_version not in SUPPORTED_PYTHON_VERSIONS:
        errors.append(
            f"Unsupported python_version '{python_version}'. "
            f"Supported: {SUPPORTED_PYTHON_VERSIONS}"
        )

    # Validate graph paths
    graphs = config.get("graphs", {})
    if not graphs:
        errors.append("'graphs' must contain at least one graph definition")

    for name, path in graphs.items():
        if ":" not in path:
            errors.append(
                f"Graph '{name}' path must be in format './path/to/file.py:attribute', "
                f"got: '{path}'"
            )
        else:
            file_part, attr_part = path.rsplit(":", 1)
            if not file_part.endswith(".py"):
                errors.append(
                    f"Graph '{name}' file must be a .py file, got: '{file_part}'"
                )
            if not attr_part.isidentifier():
                errors.append(
                    f"Graph '{name}' attribute must be a valid Python identifier, "
                    f"got: '{attr_part}'"
                )

    # Validate dependencies
    dependencies = config.get("dependencies", [])
    if not isinstance(dependencies, list):
        errors.append("'dependencies' must be a list of strings")

    # Validate env
    env = config.get("env")
    if env is not None and not isinstance(env, (str, dict)):
        errors.append("'env' must be a string (path to .env) or a dict of key-value pairs")

    return errors


def validate_graph_modules(config: dict[str, Any], project_root: Path) -> list[str]:
    """Check that graph module files exist and contain the referenced attributes.

    Args:
        config: Parsed configuration dictionary.
        project_root: Root directory of the project.

    Returns:
        List of warning messages for missing files or attributes.
    """
    warnings: list[str] = []

    for name, path in config.get("graphs", {}).items():
        if ":" not in path:
            continue

        file_part, attr_name = path.rsplit(":", 1)
        file_path = project_root / file_part

        if not file_path.exists():
            warnings.append(f"Graph '{name}': file not found at {file_path}")
            continue

        # Read the file and check for the attribute at module level
        source = file_path.read_text()
        if f"{attr_name} =" not in source and f"{attr_name}=" not in source:
            warnings.append(
                f"Graph '{name}': attribute '{attr_name}' not found in {file_path}"
            )

    return warnings


def main() -> int:
    """Run config validation from the command line.

    Returns:
        0 if valid, 1 if errors found.
    """
    import argparse

    parser = argparse.ArgumentParser(description="Validate langgraph.json configuration")
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("langgraph.json"),
        help="Path to langgraph.json (default: langgraph.json)",
    )
    parser.add_argument(
        "--project-root",
        type=Path,
        default=None,
        help="Project root directory (default: config file's parent)",
    )
    args = parser.parse_args()

    config_path = args.config.resolve()
    project_root = (args.project_root or config_path.parent).resolve()

    try:
        config = load_config(config_path)
    except FileNotFoundError as e:
        logger.error(str(e))
        return 1
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in {config_path}: {e}")
        return 1

    errors = validate_config(config)
    warnings = validate_graph_modules(config, project_root)

    for warning in warnings:
        logger.warning(f"WARNING: {warning}")

    if errors:
        for error in errors:
            logger.error(f"ERROR: {error}")
        return 1

    logger.info(f"Config {config_path} is valid")
    return 0


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    sys.exit(main())
