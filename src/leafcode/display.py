"""Display utilities."""

from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.table import Table
from rich.text import Text
from rich.syntax import Syntax
from rich.rule import Rule
from rich import box

from .config import COLORS, BANNER

console = Console()


def show_banner():
    banner_text = Text(BANNER, style=f"bold {COLORS['primary']}")
    console.print(banner_text)
    console.print(Rule(style=COLORS["border"]))
    console.print(Text("  Structured AI assistant with workspace access", style=COLORS["text_dim"]))
    console.print(Rule(style=COLORS["border"]))
    console.print()


def show_welcome(model: str, folders: list):
    show_banner()
    console.print(Text(f"  model: {model}", style=COLORS["dim"]))
    console.print()
    if folders:
        table = Table(show_header=True, header_style=COLORS["header"],
                      border_style=COLORS["border"], box=box.SIMPLE_HEAVY, padding=(0, 1))
        table.add_column("Workspace Folders", style=COLORS["text_dim"])
        for f in folders:
            table.add_row(f)
        console.print(table)
        console.print()
    console.print(Text("  Type /help for commands, /quit to exit", style=COLORS["text_dim"]))
    console.print()


def render_response(content: str):
    md = Markdown(content, code_theme="monokai")
    panel = Panel(md, border_style=COLORS["border"],
                  title=f"[{COLORS['header']}]response[/]",
                  title_align="left", padding=(1, 2), box=box.ROUNDED)
    console.print(panel)
    console.print()


def render_metrics(metrics):
    if not metrics:
        return
    latency_s = metrics.latency_ms / 1000.0
    tps = metrics.tokens_per_second
    perf = Text()
    perf.append("latency  ", style=COLORS["text_dim"])
    perf.append(f"{latency_s:.2f}s", style=COLORS["primary"])
    perf.append("   throughput  ", style=COLORS["text_dim"])
    perf.append(f"{tps:.1f} tok/s", style=COLORS["primary"])
    tokens = Text()
    tokens.append("tokens  ", style=COLORS["text_dim"])
    tokens.append(f"{metrics.prompt_tokens}", style=COLORS["secondary"])
    tokens.append(" in / ", style=COLORS["text_dim"])
    tokens.append(f"{metrics.completion_tokens}", style=COLORS["secondary"])
    tokens.append(" out / ", style=COLORS["text_dim"])
    tokens.append(f"{metrics.total_tokens}", style=COLORS["primary"])
    tokens.append(" total", style=COLORS["text_dim"])
    rate = Text()
    if metrics.rate_remaining_tokens or metrics.rate_remaining_requests:
        rate.append("rate  ", style=COLORS["text_dim"])
        if metrics.rate_remaining_requests and metrics.rate_limit_requests:
            rate.append(f"{metrics.rate_remaining_requests}/{metrics.rate_limit_requests} req", style=COLORS["info"])
        if metrics.rate_remaining_tokens and metrics.rate_limit_tokens:
            if rate.plain and not rate.plain.endswith(" "):
                rate.append("   ", style=COLORS["text_dim"])
            rate.append(f"{metrics.rate_remaining_tokens}/{metrics.rate_limit_tokens} tok", style=COLORS["info"])
        if metrics.rate_reset_tokens:
            rate.append("   reset ", style=COLORS["text_dim"])
            rate.append(f"{metrics.rate_reset_tokens}", style=COLORS["dim"])
    panel_content = Text()
    panel_content.append_text(perf)
    panel_content.append("\n")
    panel_content.append_text(tokens)
    if rate.plain:
        panel_content.append("\n")
        panel_content.append_text(rate)
    panel = Panel(panel_content, border_style=COLORS["border"],
                  title=f"[{COLORS['dim']}]metrics[/]",
                  title_align="left", padding=(0, 2), box=box.SIMPLE)
    console.print(panel)
    console.print()


def render_error(message: str):
    panel = Panel(Text(message, style=COLORS["error"]),
                  border_style=COLORS["error"],
                  title=f"[{COLORS['error']}]error[/]",
                  title_align="left", box=box.ROUNDED, padding=(0, 1))
    console.print(panel)
    console.print()


def render_info(message: str):
    console.print(Text(f"  {message}", style=COLORS["text_dim"]))
    console.print()


def render_success(message: str):
    console.print(Text(f"  {message}", style=COLORS["success"]))
    console.print()


def render_warning(message: str):
    console.print(Text(f"  {message}", style=COLORS["warning"]))
    console.print()


def render_models_table(models: list, current_model: str):
    table = Table(show_header=True, header_style=COLORS["header"],
                  border_style=COLORS["border"], box=box.SIMPLE_HEAVY, padding=(0, 1),
                  title=f"[{COLORS['header']}]Available Models[/]", title_justify="left")
    table.add_column("Model ID", style=COLORS["text"], min_width=40)
    table.add_column("Owner", style=COLORS["text_dim"])
    table.add_column("Active", style=COLORS["dim"], justify="center")
    for m in models:
        mid = m.get("id", "unknown")
        owner = m.get("owned_by", "-")
        active = ">>>" if mid == current_model else ""
        row_style = COLORS["accent"] if mid == current_model else None
        table.add_row(mid, owner, active, style=row_style)
    console.print()
    console.print(table)
    console.print()


def render_files_table(files: list):
    table = Table(show_header=True, header_style=COLORS["header"],
                  border_style=COLORS["border"], box=box.SIMPLE_HEAVY, padding=(0, 1))
    table.add_column("Name", style=COLORS["text"])
    table.add_column("Type", style=COLORS["text_dim"])
    table.add_column("Size", style=COLORS["dim"], justify="right")
    for f in files:
        table.add_row(f["name"], f["type"], f["size"])
    console.print(table)
    console.print()


def render_file_content(path: str, content: str, language: str = "text"):
    syntax = Syntax(content, language, theme="monokai", line_numbers=True, word_wrap=True)
    panel = Panel(syntax, border_style=COLORS["border"],
                  title=f"[{COLORS['header']}]{path}[/]",
                  title_align="left", box=box.ROUNDED, padding=(0, 1))
    console.print(panel)
    console.print()


def render_help():
    table = Table(show_header=True, header_style=COLORS["header"],
                  border_style=COLORS["border"], box=box.SIMPLE_HEAVY, padding=(0, 1),
                  title=f"[{COLORS['header']}]Commands[/]", title_justify="left")
    table.add_column("Command", style=COLORS["primary"], min_width=30)
    table.add_column("Description", style=COLORS["text_dim"])
    for cmd, desc in [
        ("/help", "Show this help message"),
        ("/models", "List all available Groq models"),
        ("/model <model_id>", "Switch to a different model"),
        ("/folders", "List registered workspace folders"),
        ("/ls [path]", "List files in a workspace path"),
        ("/cat <file>", "Display file contents"),
        ("/add <folder_path>", "Add a folder to workspace"),
        ("/remove <folder_path>", "Remove a folder from workspace"),
        ("/include <file> <message>", "Send message with file context"),
        ("/clear", "Clear conversation history"),
        ("/status", "Show current session status"),
        ("/quit or /exit", "Exit LeafCode"),
    ]:
        table.add_row(cmd, desc)
    console.print()
    console.print(table)
    console.print()


def render_status(model: str, folders: list, history_len: int):
    table = Table(show_header=False, border_style=COLORS["border"],
                  box=box.SIMPLE_HEAVY, padding=(0, 1),
                  title=f"[{COLORS['header']}]Session Status[/]", title_justify="left")
    table.add_column("Key", style=COLORS["text_dim"])
    table.add_column("Value", style=COLORS["text"])
    table.add_row("Model", model)
    table.add_row("Conversation turns", str(history_len))
    table.add_row("Workspace folders", str(len(folders)))
    for f in folders:
        table.add_row("", f)
    console.print()
    console.print(table)
    console.print()


def show_thinking():
    return console.status(
        Text("  processing...", style=COLORS["dim"]),
        spinner="dots", spinner_style=COLORS["dim"],
    )
