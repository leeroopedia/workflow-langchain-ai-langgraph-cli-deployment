#!/usr/bin/env python3
"""Connect to a deployed LangGraph API and run an interactive session.

Usage:
    python scripts/connect_remote.py
    python scripts/connect_remote.py --url http://my-server:8000
    python scripts/connect_remote.py --graph react_agent --url http://localhost:8000
"""

import argparse
import logging
import sys
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Connect to a deployed LangGraph API",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--url",
        default="http://localhost:8000",
        help="URL of the deployed LangGraph API (default: http://localhost:8000)",
    )
    parser.add_argument(
        "--graph",
        default="chatbot",
        help="Graph ID to connect to (default: chatbot)",
    )
    parser.add_argument(
        "--thread-id",
        default="interactive-session",
        help="Thread ID for conversation persistence (default: interactive-session)",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="API key for authentication",
    )
    args = parser.parse_args()

    from src.client.remote import create_remote_graph

    logger.info(f"Connecting to {args.url}, graph: {args.graph}")

    try:
        remote = create_remote_graph(
            args.graph, url=args.url, api_key=args.api_key
        )
    except Exception as e:
        logger.error(f"Failed to create remote connection: {e}")
        return 1

    config = {"configurable": {"thread_id": args.thread_id}}
    logger.info("Connected. Type messages below (Ctrl+C to quit).\n")

    try:
        while True:
            user_input = input("You: ").strip()
            if not user_input:
                continue

            result = remote.invoke(
                {"messages": [("user", user_input)]},
                config=config,
            )

            if result and "messages" in result:
                last_msg = result["messages"][-1]
                content = (
                    last_msg.content
                    if hasattr(last_msg, "content")
                    else str(last_msg)
                )
                print(f"Bot: {content}\n")
            else:
                print("Bot: (no response)\n")

    except KeyboardInterrupt:
        print("\nGoodbye!")
        return 0
    except Exception as e:
        logger.error(f"Error during conversation: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
