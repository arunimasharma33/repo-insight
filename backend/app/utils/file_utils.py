from __future__ import annotations

from pathlib import Path
from typing import Optional

IGNORED_DIRS = {
    ".git", "node_modules", "venv", ".venv", "__pycache__", "dist", "build",
    ".next", ".nuxt", "target", "vendor", ".idea", ".vscode", "coverage",
    ".pytest_cache", ".mypy_cache", "out", "bin", "obj", ".gradle", ".cache",
    "egg-info",
}

IGNORED_FILE_SUFFIXES = {
    ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".webp", ".bmp",
    ".woff", ".woff2", ".ttf", ".eot", ".otf",
    ".mp4", ".mov", ".mp3", ".wav", ".avi",
    ".zip", ".tar", ".gz", ".7z", ".rar",
    ".pdf", ".pyc", ".pyo", ".class", ".o", ".so", ".dll", ".exe",
    ".lock",
}

IGNORED_FILE_NAMES = {
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock",
    "Cargo.lock", ".DS_Store",
}

EXT_TO_LANGUAGE = {
    ".py": "Python", ".js": "JavaScript", ".jsx": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript", ".java": "Java",
    ".go": "Go", ".rs": "Rust", ".rb": "Ruby", ".php": "PHP",
    ".c": "C", ".h": "C", ".cpp": "C++", ".hpp": "C++", ".cs": "C#",
    ".swift": "Swift", ".kt": "Kotlin", ".m": "Objective-C",
    ".scala": "Scala", ".sh": "Shell", ".sql": "SQL", ".html": "HTML",
    ".css": "CSS", ".scss": "SCSS", ".vue": "Vue", ".dart": "Dart",
    ".yml": "YAML", ".yaml": "YAML", ".json": "JSON", ".md": "Markdown",
    ".toml": "TOML", ".r": "R", ".lua": "Lua", ".ex": "Elixir",
    ".exs": "Elixir",
}

ENTRYPOINT_HINTS = {
    "main.py", "app.py", "manage.py", "wsgi.py", "asgi.py",
    "index.js", "index.ts", "server.js", "server.ts", "main.go",
    "main.rs", "Main.java", "program.cs", "App.java", "index.html",
    "cmd", "__main__.py",
}

CONFIG_HINTS = {
    "package.json", "requirements.txt", "pyproject.toml", "Pipfile",
    "Dockerfile", "docker-compose.yml", "docker-compose.yaml",
    "go.mod", "Cargo.toml", "pom.xml", "build.gradle", ".env.example",
    "tsconfig.json", "webpack.config.js", "vite.config.ts", "next.config.js",
}


def should_ignore_dir(name: str) -> bool:
    return name in IGNORED_DIRS or name.startswith(".") and name not in {".github"}


def should_ignore_file(name: str) -> bool:
    if name in IGNORED_FILE_NAMES:
        return True
    suffix = Path(name).suffix.lower()
    return suffix in IGNORED_FILE_SUFFIXES


def detect_language(path: str) -> Optional[str]:
    suffix = Path(path).suffix.lower()
    return EXT_TO_LANGUAGE.get(suffix)


def is_probably_entrypoint(name: str) -> bool:
    return name in ENTRYPOINT_HINTS


def is_probably_config(name: str) -> bool:
    return name in CONFIG_HINTS


def safe_read_text(path: Path, max_bytes: int) -> Optional[str]:
    try:
        if path.stat().st_size > max_bytes:
            return None
        return path.read_text(encoding="utf-8", errors="ignore")
    except (OSError, UnicodeDecodeError):
        return None
