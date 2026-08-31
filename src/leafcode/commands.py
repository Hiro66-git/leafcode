"""Command handler."""

from .display import (
    render_error, render_info, render_success, render_warning,
    render_models_table, render_files_table, render_file_content,
    render_help, render_response, render_metrics, render_status, show_thinking,
)
from .groq_client import GroqClient
from .file_manager import FileManager


class CommandHandler:
    def __init__(self, client: GroqClient, file_manager: FileManager):
        self.client = client
        self.fm = file_manager

    def handle(self, raw_input: str) -> bool:
        text = raw_input.strip()
        if not text:
            return True
        if text.startswith("/"):
            return self._handle_command(text)
        self._do_chat(text)
        return True

    def _handle_command(self, text: str) -> bool:
        parts = text.split(maxsplit=1)
        cmd = parts[0].lower()
        arg = parts[1].strip() if len(parts) > 1 else ""

        if cmd in ("/quit", "/exit", "/q"):
            render_info("Exiting LeafCode.")
            return False
        elif cmd == "/help":
            render_help()
        elif cmd == "/models":
            with show_thinking():
                models = self.client.list_models()
            render_models_table(models, self.client.model)
        elif cmd == "/model":
            if not arg:
                render_error("Usage: /model <model_id>")
            else:
                self.client.set_model(arg)
                render_success(f"Switched to model: {arg}")
        elif cmd == "/folders":
            folders = self.fm.get_folders()
            if not folders:
                render_info("No workspace folders. Use /add <path>")
            else:
                entries = [{"name": f, "type": "workspace", "size": ""} for f in folders]
                render_files_table(entries)
        elif cmd == "/ls":
            success, result = self.fm.list_files(arg)
            if success:
                render_files_table(result)
            else:
                render_error(result)
        elif cmd == "/cat":
            if not arg:
                render_error("Usage: /cat <filepath>")
            else:
                success, content, language = self.fm.read_file(arg)
                if success:
                    render_file_content(arg, content, language)
                else:
                    render_error(content)
        elif cmd == "/add":
            if not arg:
                render_error("Usage: /add <folder_path>")
            else:
                success, msg = self.fm.add_folder(arg)
                if success:
                    render_success(msg)
                else:
                    render_error(msg)
        elif cmd == "/remove":
            if not arg:
                render_error("Usage: /remove <folder_path>")
            else:
                success, msg = self.fm.remove_folder(arg)
                if success:
                    render_success(msg)
                else:
                    render_error(msg)
        elif cmd == "/include":
            parts2 = arg.split(maxsplit=1)
            if len(parts2) < 2:
                render_error("Usage: /include <filepath> <message>")
            else:
                filepath, message = parts2[0], parts2[1]
                file_context = self.fm.get_file_context(filepath)
                if not file_context:
                    render_error(f"Could not read file: {filepath}")
                else:
                    render_info(f"Including file: {filepath}")
                    self._do_chat(message, file_context=file_context)
        elif cmd == "/clear":
            self.client.clear_history()
            render_success("Conversation history cleared.")
        elif cmd == "/status":
            render_status(self.client.model, self.fm.get_folders(), len(self.client.history) // 2)
        else:
            render_error(f"Unknown command: {cmd}. Type /help for available commands.")
        return True

    def _do_chat(self, message: str, file_context: str = None):
        try:
            with show_thinking():
                full_response = self.client.chat(message, file_context=file_context)
            render_response(full_response)
            render_metrics(self.client.last_metrics)
        except RuntimeError as e:
            render_error(str(e))
        except KeyboardInterrupt:
            render_warning("Request interrupted.")
