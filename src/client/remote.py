"""Remote client utilities for connecting to deployed LangGraph APIs.

Wraps RemoteGraph and the LangGraph SDK to provide convenient
connection helpers for applications that need to call a deployed
LangGraph API server.
"""

import logging
from typing import Any, Iterator

logger = logging.getLogger(__name__)


def create_remote_graph(
    graph_id: str,
    url: str,
    api_key: str | None = None,
) -> Any:
    """Create a RemoteGraph instance for calling a deployed graph.

    RemoteGraph provides the same interface as a locally compiled
    graph (invoke, stream, get_state, update_state), making it
    straightforward to switch between local and remote execution.

    Args:
        graph_id: The graph/assistant ID as defined in langgraph.json.
        url: The base URL of the deployed LangGraph API
             (e.g., "http://localhost:8000").
        api_key: Optional API key for authentication.

    Returns:
        A RemoteGraph instance.

    Example:
        >>> remote = create_remote_graph(
        ...     "chatbot",
        ...     url="http://localhost:8000",
        ... )
        >>> result = remote.invoke(
        ...     {"messages": [("user", "Hello!")]},
        ...     config={"configurable": {"thread_id": "1"}},
        ... )
    """
    from langgraph.pregel.remote import RemoteGraph

    return RemoteGraph(
        graph_id,
        url=url,
        api_key=api_key,
    )


def create_sdk_client(
    url: str = "http://localhost:8000",
    api_key: str | None = None,
) -> Any:
    """Create a LangGraph SDK client for lower-level API access.

    The SDK client provides direct access to the LangGraph REST API
    including assistants, threads, runs, and store endpoints.

    Args:
        url: The base URL of the deployed LangGraph API.
        api_key: Optional API key for authentication.

    Returns:
        A SyncLangGraphClient instance.

    Example:
        >>> client = create_sdk_client("http://localhost:8000")
        >>> assistants = client.assistants.search()
    """
    from langgraph_sdk import get_sync_client

    return get_sync_client(url=url, api_key=api_key)


def invoke_remote(
    graph_id: str,
    url: str,
    messages: list[tuple[str, str]],
    thread_id: str = "default",
    api_key: str | None = None,
) -> dict[str, Any]:
    """Convenience function to invoke a remote graph with messages.

    A simplified wrapper that handles RemoteGraph creation and
    config setup for the common case of sending messages.

    Args:
        graph_id: The graph/assistant ID.
        url: The deployed API URL.
        messages: List of (role, content) tuples.
        thread_id: Thread ID for conversation persistence.
        api_key: Optional API key.

    Returns:
        The final state dictionary from the graph execution.

    Example:
        >>> result = invoke_remote(
        ...     "chatbot",
        ...     "http://localhost:8000",
        ...     messages=[("user", "What is LangGraph?")],
        ... )
        >>> print(result["messages"][-1].content)
    """
    remote = create_remote_graph(graph_id, url=url, api_key=api_key)

    config = {"configurable": {"thread_id": thread_id}}
    input_data = {"messages": messages}

    result = remote.invoke(input_data, config=config)
    return result


def stream_remote(
    graph_id: str,
    url: str,
    messages: list[tuple[str, str]],
    thread_id: str = "default",
    stream_mode: str = "values",
    api_key: str | None = None,
) -> Iterator[dict[str, Any]]:
    """Stream results from a remote graph execution.

    Args:
        graph_id: The graph/assistant ID.
        url: The deployed API URL.
        messages: List of (role, content) tuples.
        thread_id: Thread ID for conversation persistence.
        stream_mode: One of "values", "updates", "messages".
        api_key: Optional API key.

    Yields:
        State updates from the graph execution.

    Example:
        >>> for chunk in stream_remote(
        ...     "chatbot",
        ...     "http://localhost:8000",
        ...     messages=[("user", "Tell me a story")],
        ...     stream_mode="messages",
        ... ):
        ...     print(chunk)
    """
    remote = create_remote_graph(graph_id, url=url, api_key=api_key)

    config = {"configurable": {"thread_id": thread_id}}
    input_data = {"messages": messages}

    for chunk in remote.stream(input_data, config=config, stream_mode=stream_mode):
        yield chunk
