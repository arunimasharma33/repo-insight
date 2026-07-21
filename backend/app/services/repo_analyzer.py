from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Dict, Tuple

from app.config import get_settings
from app.models.schemas import FileNode, KeyComponent
from app.utils.file_utils import (
    should_ignore_dir,
    should_ignore_file,
    detect_language,
    is_probably_entrypoint,
    is_probably_config,
    safe_read_text,
)


@dataclass
class IndexedFile:
    path: str
    language: str | None
    content: str


@dataclass
class RepoIndex:
    root: Path
    tree: FileNode
    files: List[IndexedFile] = field(default_factory=list)
    key_components: List[KeyComponent] = field(default_factory=list)
    language_counts: Counter = field(default_factory=Counter)
    top_level_dirs: List[str] = field(default_factory=list)
    readme_content: str | None = None
    truncated: bool = False


def _build_tree(root: Path, rel: Path = Path(".")) -> FileNode:
    abs_path = root / rel
    name = abs_path.name or root.name
    node = FileNode(name=name, path=str(rel) if str(rel) != "." else "", type="dir", children=[])

    entries = sorted(
        abs_path.iterdir(), key=lambda p: (p.is_file(), p.name.lower())
    )
    for entry in entries:
        if entry.is_dir():
            if should_ignore_dir(entry.name):
                continue
            child = _build_tree(root, rel / entry.name)
            if child.children:  # skip empty dirs after filtering
                node.children.append(child)
        else:
            if should_ignore_file(entry.name):
                continue
            node.children.append(
                FileNode(
                    name=entry.name,
                    path=str(rel / entry.name),
                    type="file",
                    language=detect_language(entry.name),
                    size=entry.stat().st_size if entry.exists() else None,
                )
            )
    return node


def analyze_repo(root: Path) -> RepoIndex:
    settings = get_settings()
    tree = _build_tree(root)

    files: List[IndexedFile] = []
    key_components: List[KeyComponent] = []
    language_counts: Counter = Counter()
    readme_content = None
    truncated = False

    max_file_bytes = settings.MAX_FILE_SIZE_KB * 1024
    count = 0

    for path in sorted(root.rglob("*")):
        if path.is_dir():
            continue
        rel_parts = path.relative_to(root).parts
        if any(should_ignore_dir(p) for p in rel_parts[:-1]):
            continue
        if should_ignore_file(path.name):
            continue

        rel_path = str(path.relative_to(root))
        language = detect_language(path.name)

        if is_probably_entrypoint(path.name):
            key_components.append(
                KeyComponent(path=rel_path, kind="entrypoint", reason="Recognized as a common application entrypoint filename.")
            )
        if is_probably_config(path.name):
            key_components.append(
                KeyComponent(path=rel_path, kind="config", reason="Project configuration / dependency manifest.")
            )
        if "test" in path.name.lower() or "spec" in path.name.lower():
            key_components.append(
                KeyComponent(path=rel_path, kind="test", reason="Filename suggests this contains tests.")
            )

        if language:
            language_counts[language] += 1

        if count >= settings.MAX_FILES_TO_INDEX:
            truncated = True
            continue

        content = safe_read_text(path, max_file_bytes)
        if content is None:
            continue

        if path.name.lower() == "readme.md" and len(rel_parts) == 1:
            readme_content = content

        files.append(IndexedFile(path=rel_path, language=language, content=content))
        count += 1

    top_level_dirs = sorted(
        {p.name for p in root.iterdir() if p.is_dir() and not should_ignore_dir(p.name)}
    )

    # Cap key components to the most relevant ones (entrypoints/configs first)
    key_components = _dedupe_key_components(key_components)[:25]

    return RepoIndex(
        root=root,
        tree=tree,
        files=files,
        key_components=key_components,
        language_counts=language_counts,
        top_level_dirs=top_level_dirs,
        readme_content=readme_content,
        truncated=truncated,
    )


def _dedupe_key_components(components: List[KeyComponent]) -> List[KeyComponent]:
    seen: Dict[str, KeyComponent] = {}
    order = {"entrypoint": 0, "config": 1, "core-module": 2, "test": 3, "docs": 4}
    for c in components:
        seen[c.path] = c
    return sorted(seen.values(), key=lambda c: order.get(c.kind, 9))


def build_module_map(index: RepoIndex) -> List[dict]:
    """One row per top-level directory summarizing what's inside, for the architecture tab."""
    counts: Dict[str, Counter] = {d: Counter() for d in index.top_level_dirs}
    file_totals: Counter = Counter()

    for f in index.files:
        top = f.path.split("/")[0] if "/" in f.path else "(root)"
        file_totals[top] += 1
        if f.language and top in counts:
            counts[top][f.language] += 1

    rows = []
    for top, langs in counts.items():
        if file_totals[top] == 0:
            continue
        rows.append(
            {
                "directory": top,
                "file_count": file_totals[top],
                "languages": ", ".join(f"{lang} ({n})" for lang, n in langs.most_common(3)) or "mixed / non-code",
            }
        )
    rows.sort(key=lambda r: -r["file_count"])
    return rows


def _mermaid_label(text: str, max_len: int = 60) -> str:
    """Strips characters that break Mermaid node/edge syntax and caps length."""
    cleaned = (
        text.replace('"', "'")
        .replace("[", "(")
        .replace("]", ")")
        .replace("{", "(")
        .replace("}", ")")
        .replace("|", "-")
        .replace("\n", " ")
        .replace("\r", " ")
        .strip()
    )
    if len(cleaned) > max_len:
        cleaned = cleaned[: max_len - 1].rstrip() + "…"
    return cleaned or "unnamed"


def build_architecture_mermaid(index: RepoIndex) -> str:
    lines = ["graph TD", '  ROOT["repo root"]']
    for i, d in enumerate(index.top_level_dirs[:14]):
        node_id = f"D{i}"
        lines.append(f'  ROOT --> {node_id}["{_mermaid_label(d + "/")}"]')
    for i, kc in enumerate([c for c in index.key_components if c.kind == "entrypoint"][:6]):
        lines.append(f'  ROOT --> E{i}(["{_mermaid_label(kc.path)}"])')
    return "\n".join(lines)


_MERMAID_SHAPE_BY_KIND = {
    "entrypoint": ('(["', '"])'),   # stadium
    "config": ('{{"', '"}}'),       # hexagon
    "core-module": ('["', '"]'),    # rectangle
    "test": ('["', '"]'),
    "docs": ('["', '"]'),
}


def build_relationship_mermaid(
    key_components: List[KeyComponent],
    relationships: List[Tuple[str, str, str]],
    valid_nodes: set[str],
    max_nodes: int = 14,
    max_edges: int = 20,
) -> str | None:
    """Assembles a component-relationship diagram from LLM-identified edges.

    The LLM only supplies *which paths relate to which*, in plain JSON —
    never raw Mermaid syntax — so a malformed or hallucinated response can't
    produce broken diagram syntax. Returns None if there isn't enough valid
    signal to build something meaningful (caller should fall back to the
    deterministic directory-tree diagram).
    """
    # Only keep edges where both endpoints are real paths/dirs from this repo.
    clean_edges: List[Tuple[str, str, str]] = []
    seen_pairs = set()
    for src, dst, label in relationships:
        if src not in valid_nodes or dst not in valid_nodes or src == dst:
            continue
        pair = (src, dst)
        if pair in seen_pairs:
            continue
        seen_pairs.add(pair)
        clean_edges.append((src, dst, label))
        if len(clean_edges) >= max_edges:
            break

    if not clean_edges:
        return None

    # Node set: every path that appears in a kept edge, capped and prioritized
    # by whichever key_components the LLM/deterministic pass already ranked.
    nodes_in_edges = {n for e in clean_edges for n in (e[0], e[1])}
    kind_by_path = {kc.path: kc.kind for kc in key_components}
    ordered_paths = [kc.path for kc in key_components if kc.path in nodes_in_edges]
    for n in nodes_in_edges:
        if n not in ordered_paths:
            ordered_paths.append(n)
    ordered_paths = ordered_paths[:max_nodes]
    node_set = set(ordered_paths)

    node_id_map = {path: f"N{i}" for i, path in enumerate(ordered_paths)}

    lines = ["graph LR"]
    for path in ordered_paths:
        open_tag, close_tag = _MERMAID_SHAPE_BY_KIND.get(kind_by_path.get(path, ""), ('["', '"]'))
        lines.append(f'  {node_id_map[path]}{open_tag}{_mermaid_label(path)}{close_tag}')

    for src, dst, label in clean_edges:
        if src not in node_set or dst not in node_set:
            continue
        edge_label = _mermaid_label(label, max_len=28) if label else ""
        arrow = f'-- "{edge_label}" -->' if edge_label else "-->"
        lines.append(f"  {node_id_map[src]} {arrow} {node_id_map[dst]}")

    return "\n".join(lines)
