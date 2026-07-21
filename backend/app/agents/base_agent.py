from __future__ import annotations

import json
import logging
import re
from typing import Any, Dict, List, Optional

from app.models.schemas import AudienceLevel
from app.services.mistral_client import mistral_service
from app.services.repo_analyzer import RepoIndex

logger = logging.getLogger("repo_insight.agents")

AUDIENCE_INSTRUCTIONS = {
    AudienceLevel.beginner: (
        "Write for a beginner developer. Avoid unexplained jargon, define any "
        "technical term the first time you use it, and prefer concrete, "
        "everyday analogies. Keep sentences short."
    ),
    AudienceLevel.advanced: (
        "Write for an experienced software engineer. Be precise and dense, "
        "use correct technical terminology without hand-holding, and focus on "
        "design decisions, trade-offs, and non-obvious implementation details."
    ),
}


class BaseAgent:
    """Common utilities shared by all analysis agents."""

    name = "base-agent"

    def __init__(self, model: Optional[str] = None):
        self.model = model

    async def _call(
        self,
        system_prompt: str,
        user_prompt: str,
        json_mode: bool = False,
        temperature: float = 0.3,
        max_tokens: int = 2000,
    ) -> str:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        logger.info("[%s] calling Mistral (json_mode=%s)", self.name, json_mode)
        return await mistral_service.chat(
            messages,
            model=self.model,
            temperature=temperature,
            max_tokens=max_tokens,
            json_mode=json_mode,
        )

    @staticmethod
    def parse_json(raw: str) -> Dict[str, Any]:
        """Best-effort JSON parsing: strips markdown fences if the model added them."""
        cleaned = raw.strip()
        cleaned = re.sub(r"^```(json)?", "", cleaned).strip()
        cleaned = re.sub(r"```$", "", cleaned).strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", cleaned, re.DOTALL)
            if match:
                return json.loads(match.group(0))
            raise

    @staticmethod
    def audience_instruction(audience: AudienceLevel) -> str:
        return AUDIENCE_INSTRUCTIONS[audience]

    @staticmethod
    def build_repo_digest(index: RepoIndex, max_files: int = 25, max_chars_per_file: int = 1200) -> str:
        """
        Builds a compact, prompt-friendly digest of the repository: file tree
        summary, language breakdown, key components, and snippets from the
        most important files. Keeps agent prompts within a reasonable token
        budget regardless of repo size.
        """
        lines: List[str] = []

        lines.append("## Top-level directories")
        lines.append(", ".join(index.top_level_dirs) or "(flat repository, no subdirectories)")

        lines.append("\n## Language breakdown (files per language)")
        for lang, n in index.language_counts.most_common(12):
            lines.append(f"- {lang}: {n} files")

        lines.append("\n## Key components detected")
        for kc in index.key_components[:20]:
            lines.append(f"- [{kc.kind}] {kc.path} — {kc.reason}")

        if index.readme_content:
            lines.append("\n## README excerpt")
            lines.append(index.readme_content[:2500])

        # Prioritize entrypoints/config files, then fill with other source files
        priority_paths = {kc.path for kc in index.key_components}
        priority_files = [f for f in index.files if f.path in priority_paths]
        other_files = [f for f in index.files if f.path not in priority_paths]
        selected = (priority_files + other_files)[:max_files]

        lines.append("\n## File contents (truncated excerpts)")
        for f in selected:
            snippet = f.content[:max_chars_per_file]
            lines.append(f"\n### {f.path} ({f.language or 'unknown'})\n```\n{snippet}\n```")

        if index.truncated:
            lines.append(
                "\n(Note: this repository is large — analysis is based on a "
                "representative subset of files.)"
            )

        return "\n".join(lines)
