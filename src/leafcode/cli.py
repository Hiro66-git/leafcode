"""LeafCode main entry point."""

import sys
import os
import argparse
from dotenv import load_dotenv
from prompt_toolkit import PromptSession
from prompt_toolkit.styles import Style as PTStyle
from prompt_toolkit.history import FileHistory
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory

from .config import COLORS, DEFAULT_MODEL
from .display import show_welcome, render_error, render_info, console
from .groq_client import GroqClient
from .file_manager import FileManager
from .commands import CommandHandler


def parse_args():
    parser = argparse.ArgumentParser(description="LeafCode - Structured AI assistant powered by Groq")
    parser.add_argument("-m", "--model", default=None, help=f"Model to use (default: {DEFAULT_MODEL})")
    parser.add_argument("-f", "--folders", nargs="*", default=[], help="Workspace folders")
    parser.add_argument("-k", "--api-key", default=None, help="Groq API key")
    parser.add_argument("--list-models", action="store_true", help="List models and exit")
    return parser.parse_args()


def build_prompt_style():
    return PTStyle.from_dict({
        "prompt": COLORS["primary"],
        "": COLORS["text"],
        "bottom-toolbar": f"bg:{COLORS['bg_highlight']} {COLORS['text_dim']}",
    })


def get_toolbar_text(client, fm):
    fc = len(fm.get_folders())
    turns = len(client.history) // 2
    return f"  model: {client.model}  |  folders: {fc}  |  turns: {turns}  |  /help for commands"


def main():
    load_dotenv()
    args = parse_args()
    api_key = args.api_key or os.getenv("GROQ_API_KEY")
    if not api_key:
        render_error("No API key found. Set GROQ_API_KEY in .env or environment.")
        sys.exit(1)
    try:
        client = GroqClient(api_key=api_key)
    except ValueError as e:
        render_error(str(e))
        sys.exit(1)
    if args.model:
        client.set_model(args.model)
    if args.list_models:
        from .display import render_models_table
        render_models_table(client.list_models(), client.model)
        sys.exit(0)
    fm = FileManager()
    for folder in args.folders:
        success, msg = fm.add_folder(folder)
        if not success:
            render_error(msg)
    handler = CommandHandler(client, fm)
    show_welcome(client.model, fm.get_folders())
    history_file = os.path.expanduser("~/.leafcode_history")
    session = PromptSession(
        history=FileHistory(history_file),
        auto_suggest=AutoSuggestFromHistory(),
        style=build_prompt_style(),
        multiline=False,
    )
    prompt_str = [("class:prompt", "leafcode > ")]
    while True:
        try:
            user_input = session.prompt(
                prompt_str,
                bottom_toolbar=lambda: get_toolbar_text(client, fm),
            )
            if not handler.handle(user_input):
                break
        except KeyboardInterrupt:
            console.print()
            render_info("Use /quit to exit or press Ctrl+D")
            continue
        except EOFError:
            render_info("Exiting LeafCode.")
            break
        except Exception as e:
            render_error(f"Unexpected error: {e}")
            continue
    console.print()


if __name__ == "__main__":
    main()
