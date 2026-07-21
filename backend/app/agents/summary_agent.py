from __future__ import annotations

from app.agents.base_agent import BaseAgent
from app.models.schemas import AudienceLevel, RepoMeta, SummaryReport
from app.services.repo_analyzer import RepoIndex


class SummaryAgent(BaseAgent):
    name = "summary-agent"

    async def run(self, meta: RepoMeta, index: RepoIndex, audience: AudienceLevel) -> SummaryReport:
        digest = self.build_repo_digest(index)

        system_prompt = (
            "You are a senior software architect who writes precise, accurate "
            "summaries of unfamiliar codebases for other developers. Only state "
            "things you can support from the provided repository digest — "
            "never invent features, frameworks, or files that aren't shown. "
            "If something is unclear from the digest, say it is likely rather "
            "than certain. " + self.audience_instruction(audience) + "\n\n"
            "Respond ONLY with a JSON object with these exact keys: "
            '"tldr" (one sentence), "purpose" (2-4 sentences on what problem '
            'this project solves and for whom), "technologies" (array of '
            "strings — languages, frameworks, notable libraries actually "
            'present in the digest), "functionality" (array of 4-8 short '
            "bullet strings describing concrete things the project does)."
        )

        user_prompt = (
            f"Repository: {meta.full_name}\n"
            f"GitHub description: {meta.description or '(none provided)'}\n"
            f"Primary language (per GitHub): {meta.primary_language or 'unknown'}\n"
            f"Topics: {', '.join(meta.topics) or '(none)'}\n\n"
            f"{digest}\n\n"
            "Produce the JSON summary now."
        )

        raw = await self._call(system_prompt, user_prompt, json_mode=True, temperature=0.2, max_tokens=1200)
        try:
            data = self.parse_json(raw)
        except Exception:
            # The model occasionally returns malformed JSON (or gets cut off
            # by max_tokens on very large digests) — degrade to a minimal,
            # still-useful summary instead of failing the whole analysis.
            data = {}

        return SummaryReport(
            tldr=data.get("tldr") or f"{meta.full_name}: automatic summary unavailable this time.",
            purpose=data.get("purpose", ""),
            technologies=data.get("technologies", []) or [],
            functionality=data.get("functionality", []) or [],
            audience=audience,
        )
