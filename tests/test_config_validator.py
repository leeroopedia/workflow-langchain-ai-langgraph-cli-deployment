"""Tests for the langgraph.json config validator."""

import json
import tempfile
from pathlib import Path

from src.deployment.config_validator import load_config, validate_config, validate_graph_modules


def test_valid_config():
    config = {
        "python_version": "3.11",
        "dependencies": ["langchain_openai", "langgraph"],
        "graphs": {"chatbot": "./src/graph/chatbot.py:graph"},
        "env": ".env",
    }
    errors = validate_config(config)
    assert errors == []


def test_missing_required_fields():
    config = {}
    errors = validate_config(config)
    assert any("dependencies" in e for e in errors)
    assert any("graphs" in e for e in errors)


def test_invalid_python_version():
    config = {
        "python_version": "3.9",
        "dependencies": ["langgraph"],
        "graphs": {"chatbot": "./app.py:graph"},
    }
    errors = validate_config(config)
    assert any("python_version" in e for e in errors)


def test_valid_python_versions():
    for version in ["3.11", "3.12", "3.13"]:
        config = {
            "python_version": version,
            "dependencies": ["langgraph"],
            "graphs": {"bot": "./app.py:graph"},
        }
        errors = validate_config(config)
        assert not any("python_version" in e for e in errors)


def test_invalid_graph_path_no_colon():
    config = {
        "dependencies": ["langgraph"],
        "graphs": {"chatbot": "./src/graph/chatbot.py"},
    }
    errors = validate_config(config)
    assert any("format" in e for e in errors)


def test_invalid_graph_path_not_py():
    config = {
        "dependencies": ["langgraph"],
        "graphs": {"chatbot": "./src/graph/chatbot.js:graph"},
    }
    errors = validate_config(config)
    assert any(".py" in e for e in errors)


def test_invalid_graph_attribute():
    config = {
        "dependencies": ["langgraph"],
        "graphs": {"chatbot": "./app.py:not-valid-identifier"},
    }
    errors = validate_config(config)
    assert any("identifier" in e for e in errors)


def test_empty_graphs():
    config = {
        "dependencies": ["langgraph"],
        "graphs": {},
    }
    errors = validate_config(config)
    assert any("at least one" in e for e in errors)


def test_invalid_env_type():
    config = {
        "dependencies": ["langgraph"],
        "graphs": {"bot": "./app.py:graph"},
        "env": 123,
    }
    errors = validate_config(config)
    assert any("env" in e for e in errors)


def test_env_as_string():
    config = {
        "dependencies": ["langgraph"],
        "graphs": {"bot": "./app.py:graph"},
        "env": ".env",
    }
    errors = validate_config(config)
    assert not any("env" in e for e in errors)


def test_env_as_dict():
    config = {
        "dependencies": ["langgraph"],
        "graphs": {"bot": "./app.py:graph"},
        "env": {"OPENAI_API_KEY": "sk-test"},
    }
    errors = validate_config(config)
    assert not any("env" in e for e in errors)


def test_load_config():
    config_data = {
        "dependencies": ["langgraph"],
        "graphs": {"bot": "./app.py:graph"},
    }
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump(config_data, f)
        f.flush()
        loaded = load_config(Path(f.name))
    assert loaded == config_data


def test_load_config_not_found():
    try:
        load_config(Path("/nonexistent/path.json"))
        assert False, "Should have raised FileNotFoundError"
    except FileNotFoundError:
        pass


def test_validate_graph_modules_file_exists():
    with tempfile.TemporaryDirectory() as tmpdir:
        graph_file = Path(tmpdir) / "app.py"
        graph_file.write_text("graph = build()\n")

        config = {"graphs": {"bot": "./app.py:graph"}}
        warnings = validate_graph_modules(config, Path(tmpdir))
        assert warnings == []


def test_validate_graph_modules_file_missing():
    with tempfile.TemporaryDirectory() as tmpdir:
        config = {"graphs": {"bot": "./app.py:graph"}}
        warnings = validate_graph_modules(config, Path(tmpdir))
        assert any("not found" in w for w in warnings)


def test_validate_graph_modules_attribute_missing():
    with tempfile.TemporaryDirectory() as tmpdir:
        graph_file = Path(tmpdir) / "app.py"
        graph_file.write_text("other_var = build()\n")

        config = {"graphs": {"bot": "./app.py:graph"}}
        warnings = validate_graph_modules(config, Path(tmpdir))
        assert any("attribute" in w for w in warnings)
