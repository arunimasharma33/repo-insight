from __future__ import annotations

from app.agents.base_agent import BaseAgent
from app.models.schemas import DocEnhanceResponse, RepoMeta, SummaryReport
from app.services.repo_analyzer import RepoIndex


class DocEnhancerAgent(BaseAgent):
    name = "doc-enhancer-agent"

    async def run(self, meta: RepoMeta, index: RepoIndex, summary: SummaryReport) -> DocEnhanceResponse:
        digest = self.build_repo_digest(index, max_files=15, max_chars_per_file=800)
        original = index.readme_content or "(This repository has no top-level README.md.)"

        system_prompt = (
            "You are a technical writer who improves open-source READMEs. "
            "Given the project's current README (if any) and a digest of the "
            "actual repository contents, produce a better README in clean "
            "Markdown. Only describe things that are supported by the digest "
            "— do not invent installation steps, scripts, or badges that "
            "aren't evidenced by the repository contents. Prefer improving "
            "the existing structure over replacing it wholesale when the "
            "existing README is already reasonable.\n\n"
            "Respond ONLY with a JSON object: "
            '{"improved_readme_markdown": "...", "suggestions": ["short '
            'bullet strings describing what you changed and why", ...]}'
        )
        user_prompt = (
            f"Project: {meta.full_name}\n"
            f"One-line summary: {summary.tldr}\n\n"
            f"## Current README\n{original[:4000]}\n\n"
            f"## Repository digest\n{digest}\n\n"
            "Produce the improved README now."
        )

        raw = await self._call(system_prompt, user_prompt, json_mode=True, temperature=0.3, max_tokens=2500)
        try:
            data = self.parse_json(raw)
        except Exception:
            data = {}

        return DocEnhanceResponse(
            original_readme_found=index.readme_content is not None,
            improved_readme_markdown=data.get("improved_readme_markdown") or original,
            suggestions=data.get("suggestions", []) or [],
        )
