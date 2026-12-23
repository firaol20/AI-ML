"""Entrypoint for the rule-based chatbot application."""

from __future__ import annotations

import argparse

from chatbot.engine import ChatbotEngine
from gui.chat_window import ChatWindow


def run_cli(engine: ChatbotEngine) -> None:
    """Run an interactive terminal session for the chatbot."""
    print(f"{engine.bot_name}: Hi! Type 'quit' or 'exit' to leave.")
    while True:
        try:
            user_input = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print(f"\n{engine.bot_name}: Goodbye!")
            break

        reply = engine.get_response(user_input)
        print(f"{engine.bot_name}: {reply}")
        if user_input.strip().lower() in {"quit", "exit", "bye", "goodbye"}:
            break


def main() -> None:
    parser = argparse.ArgumentParser(description="Rule-Based Chatbot (Tkinter GUI & CLI)")
    parser.add_argument("--cli", action="store_true", help="Run in terminal mode instead of GUI")
    parser.add_argument("--name", default="PyBot", help="Custom name for the chatbot")
    args = parser.parse_args()

    engine = ChatbotEngine(bot_name=args.name)
    if args.cli:
        run_cli(engine)
    else:
        app = ChatWindow(engine=engine)
        app.run()


if __name__ == "__main__":
    main()
