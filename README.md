# LangGraph CLI Deployment

> Deploy LangGraph applications from local development through Docker-based production using the LangGraph CLI.

## Overview

### What is this?

A complete deployment workflow for LangGraph applications. It covers every step from writing a project configuration file, running a local development server with hot reloading, building production Docker images, launching a full deployment stack with Docker Compose, and connecting remote clients to the deployed API.

### Why use this?

Deploying a LangGraph agent as a production API involves multiple moving parts: configuration files, Docker images, database provisioning for checkpoint persistence, and client SDK setup. This workflow packages all of those steps into a repeatable, well-documented process so you can go from a local graph to a production deployment without guesswork.

### When to use this?

Use this workflow when you need to:

- Serve a LangGraph agent as an HTTP API (local or production)
- Run a development server with hot reloading for rapid iteration
- Build Docker images for cloud deployment (AWS, GCP, Azure, etc.)
- Deploy a complete stack with Postgres persistence and Redis
- Connect frontend or backend applications to a deployed LangGraph API

**Example use cases:**

- Deploying a customer support chatbot as a REST API
- Setting up a local development environment for agent development
- Building CI/CD pipelines for LangGraph applications
- Connecting a web application to a deployed agent via the SDK

---

## Quick Start

### Prerequisites

- Python 3.11+
- Docker and Docker Compose (for production deployment)
- An OpenAI API key (for the example graphs)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-langchain-ai-langgraph-cli-deployment.git
cd workflow-langchain-ai-langgraph-cli-deployment
pip install -r requirements.txt
```

### Set up environment

```bash
cp config/.env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### Run the development server

```bash
langgraph dev --config config/langgraph.json
```

The API will be available at `http://localhost:2024` with automatic hot reloading.

---

## Project Structure

```
workflow-langchain-ai-langgraph-cli-deployment/
├── README.md
├── requirements.txt
├── pyproject.toml
├── .gitignore
├── config/
│   ├── langgraph.json              # Default deployment config
│   ├── langgraph.production.json   # Production config (with auth, store)
│   └── .env.example                # Environment variable template
├── src/
│   ├── graph/
│   │   ├── chatbot.py              # Simple stateful chatbot graph
│   │   └── react_agent.py          # ReAct agent with tool calling
│   ├── deployment/
│   │   ├── auth.py                 # Custom auth handler for production
│   │   └── config_validator.py     # Pre-flight config validation
│   └── client/
│       └── remote.py               # Remote connection utilities
├── scripts/
│   ├── dev.sh                      # Start development server
│   ├── build.sh                    # Build Docker image
│   ├── deploy.sh                   # Deploy with Docker Compose
│   ├── validate_config.py          # Validate config before deploy
│   └── connect_remote.py           # Interactive remote session
├── examples/
│   ├── invoke_example.py           # Basic invoke usage
│   ├── stream_example.py           # Streaming responses
│   └── sdk_client_example.py       # SDK client for low-level access
└── tests/
    └── test_config_validator.py    # Config validation tests
```

**Why this structure?** The project follows a deployment/DevOps workflow pattern. `config/` holds deployment configurations, `src/graph/` contains the deployable graphs, `src/deployment/` has server-side helpers, `src/client/` provides connection utilities, and `scripts/` wraps the CLI commands with project-specific defaults.

---

## Configuration

The LangGraph CLI is driven by a `langgraph.json` configuration file. Two configurations are included:

| File | Purpose |
|------|---------|
| `config/langgraph.json` | Development - minimal config for local work |
| `config/langgraph.production.json` | Production - adds auth, vector store |

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `python_version` | Python version for the Docker image | `"3.11"` |
| `dependencies` | Pip packages and local paths to install | Required |
| `graphs` | Map of graph ID to `"./path/file.py:attribute"` | Required |
| `env` | Path to `.env` file or dict of environment variables | `".env"` |
| `store` | Vector store config (dims, embed function) | None |
| `auth` | Custom authentication handler path | None |

### Graph path format

Each graph entry maps a name to a Python module path:

```json
{
  "graphs": {
    "chatbot": "./src/graph/chatbot.py:graph",
    "react_agent": "./src/graph/react_agent.py:graph"
  }
}
```

The part before `:` is the file path (relative to the config file). The part after `:` is the module-level variable name of the compiled graph.

---

## Detailed Usage

### Step 1: Create project configuration

Create or edit `config/langgraph.json`. Use the validator to check it:

```bash
python scripts/validate_config.py --config config/langgraph.json
```

### Step 2: Define graph modules

Create compiled graph objects in `src/graph/`. Each graph module must export a compiled graph at module level:

```python
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import MessagesState

builder = StateGraph(MessagesState)
builder.add_node("my_node", my_function)
builder.add_edge(START, "my_node")
builder.add_edge("my_node", END)

# This variable name must match the langgraph.json config
graph = builder.compile()
```

### Step 3: Run in development mode

```bash
# Using the script
./scripts/dev.sh

# Or directly with the CLI
langgraph dev --config config/langgraph.json

# With options
langgraph dev --config config/langgraph.json --port 3000 --no-browser
```

The dev server provides:
- Hot reloading on code changes
- API at `http://localhost:2024`
- API docs at `http://localhost:2024/docs`
- LangGraph Studio integration for visual debugging

### Step 4: Build a Docker image

```bash
# Using the script
./scripts/build.sh my-langgraph-app:v1.0

# Or directly
langgraph build -t my-langgraph-app:v1.0 --config config/langgraph.json
```

### Step 5: Deploy with Docker Compose

```bash
# Using the script
./scripts/deploy.sh --wait

# Or directly
langgraph up --config config/langgraph.json --wait
```

This starts:
- **LangGraph API** on port 8000
- **PostgreSQL** on port 5433 (for checkpoint persistence)
- **Redis** (for internal state)

### Step 6: Connect remote clients

Using `RemoteGraph` (same interface as local graphs):

```python
from langgraph.pregel.remote import RemoteGraph

remote = RemoteGraph("chatbot", url="http://localhost:8000")
result = remote.invoke(
    {"messages": [("user", "Hello!")]},
    config={"configurable": {"thread_id": "my-thread"}},
)
```

Using the SDK client (lower-level access):

```python
from langgraph_sdk import get_sync_client

client = get_sync_client(url="http://localhost:8000")
assistants = client.assistants.search()
```

Or use the interactive script:

```bash
python scripts/connect_remote.py --url http://localhost:8000 --graph chatbot
```

---

## Development

### Running tests

```bash
pytest tests/
```

### Validating configuration

```bash
python scripts/validate_config.py --config config/langgraph.json
```

### Adding a new graph

1. Create a new module in `src/graph/` with a compiled graph variable
2. Add the graph to `config/langgraph.json` under `"graphs"`
3. Run the config validator to verify
4. Test locally with `langgraph dev`

---

## References

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [LangGraph CLI Reference](https://langchain-ai.github.io/langgraph/cloud/reference/cli/)
- [LangGraph SDK (Python)](https://langchain-ai.github.io/langgraph/cloud/reference/sdk/python_sdk_ref/)
- [LangGraph Source Repository](https://github.com/langchain-ai/langgraph)

---

## License

MIT
