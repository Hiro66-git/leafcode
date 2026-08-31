"""Workspace file and folder manager."""

import os
from pathlib import Path
from typing import Optional

EXTENSION_MAP = {
    ".py": "python", ".js": "javascript", ".ts": "typescript",
    ".jsx": "jsx", ".tsx": "tsx", ".html": "html", ".css": "css",
    ".json": "json", ".yaml": "yaml", ".yml": "yaml", ".toml": "toml",
    ".md": "markdown", ".sh": "bash", ".bash": "bash", ".sql": "sql",
    ".rs": "rust", ".go": "go", ".java": "java", ".c": "c", ".cpp": "cpp",
    ".h": "c", ".hpp": "cpp", ".cs": "csharp", ".rb": "ruby",
    ".php": "php", ".swift": "swift", ".lua": "lua", ".xml": "xml",
    ".ini": "ini", ".cfg": "ini", ".env": "bash", ".txt": "text",
    ".log": "text", ".csv": "text", ".dockerfile": "dockerfile",
}


class FileManager:
    def __init__(self, folders: Optional[list] = None):
        self.folders: list = []
        if folders:
            for f in folders:
                self.add_folder(f)

    def add_folder(self, path: str) -> tuple:
        resolved = str(Path(path).resolve())
        if not os.path.isdir(resolved):
            return False, f"Directory does not exist: {resolved}"
        if resolved in self.folders:
            return False, f"Already registered: {resolved}"
        self.folders.append(resolved)
        return True, f"Added: {resolved}"

    def remove_folder(self, path: str) -> tuple:
        resolved = str(Path(path).resolve())
        if resolved in self.folders:
            self.folders.remove(resolved)
            return True, f"Removed: {resolved}"
        for f in self.folders:
            if f.endswith(path) or path in f:
                self.folders.remove(f)
                return True, f"Removed: {f}"
        return False, f"Not found in workspace: {path}"

    def _is_within_workspace(self, path: str) -> bool:
        resolved = str(Path(path).resolve())
        return any(resolved.startswith(f) for f in self.folders)

    def _resolve_path(self, path: str) -> Optional[str]:
        if os.path.isabs(path):
            resolved = str(Path(path).resolve())
            if self._is_within_workspace(resolved):
                return resolved
            return None
        for folder in self.folders:
            candidate = str(Path(folder) / path)
            if os.path.exists(candidate):
                return candidate
        return None

    def list_files(self, subpath: str = "") -> tuple:
        if not self.folders:
            return False, "No workspace folders registered. Use /add <path>"
        target = None
        if subpath:
            target = self._resolve_path(subpath)
            if not target:
                return False, f"Path not found or not in workspace: {subpath}"
            if not os.path.isdir(target):
                return False, f"Not a directory: {subpath}"
        else:
            entries = []
            for folder in self.folders:
                entries.append({"name": folder, "type": "workspace-root", "size": ""})
                try:
                    for item in sorted(os.listdir(folder)):
                        if item.startswith("."):
                            continue
                        full = os.path.join(folder, item)
                        if os.path.isdir(full):
                            entries.append({"name": f"  {item}/", "type": "dir", "size": ""})
                        else:
                            entries.append({"name": f"  {item}", "type": Path(item).suffix or "file", "size": _fmt(os.path.getsize(full))})
                except PermissionError:
                    entries.append({"name": "  [permission denied]", "type": "", "size": ""})
            return True, entries
        entries = []
        try:
            for item in sorted(os.listdir(target)):
                if item.startswith("."):
                    continue
                full = os.path.join(target, item)
                if os.path.isdir(full):
                    entries.append({"name": f"{item}/", "type": "dir", "size": ""})
                else:
                    entries.append({"name": item, "type": Path(item).suffix or "file", "size": _fmt(os.path.getsize(full))})
        except PermissionError:
            return False, f"Permission denied: {target}"
        return True, entries

    def read_file(self, filepath: str) -> tuple:
        resolved = self._resolve_path(filepath)
        if not resolved:
            return False, f"File not found or not in workspace: {filepath}", "text"
        if not os.path.isfile(resolved):
            return False, f"Not a file: {filepath}", "text"
        ext = Path(resolved).suffix.lower()
        language = EXTENSION_MAP.get(ext, "text")
        try:
            size = os.path.getsize(resolved)
            if size > 512 * 1024:
                return False, f"File too large ({_fmt(size)}). Max: 512KB", "text"
            with open(resolved, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
            return True, content, language
        except PermissionError:
            return False, f"Permission denied: {resolved}", "text"
        except Exception as e:
            return False, f"Error reading file: {e}", "text"

    def get_file_context(self, filepath: str) -> Optional[str]:
        success, content, language = self.read_file(filepath)
        if not success:
            return None
        resolved = self._resolve_path(filepath) or filepath
        return f"--- File: {resolved} ---\n```{language}\n{content}\n```\n--- End of file ---"

    def get_folders(self) -> list:
        return list(self.folders)


def _fmt(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes}B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f}KB"
    else:
        return f"{size_bytes / (1024 * 1024):.1f}MB"
