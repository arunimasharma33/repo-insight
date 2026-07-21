from __future__ import annotations

from typing import List, NamedTuple


class Chunk(NamedTuple):
    path: str
    text: str
    start_line: int
    end_line: int


def chunk_file(path: str, content: str, max_lines: int = 80, overlap: int = 10) -> List[Chunk]:
    lines = content.splitlines()
    if not lines:
        return []

    chunks: List[Chunk] = []
    step = max(max_lines - overlap, 1)
    for start in range(0, len(lines), step):
        end = min(start + max_lines, len(lines))
        text = "\n".join(lines[start:end]).strip()
        if text:
            chunks.append(Chunk(path=path, text=text, start_line=start + 1, end_line=end))
        if end == len(lines):
            break
    return chunks
