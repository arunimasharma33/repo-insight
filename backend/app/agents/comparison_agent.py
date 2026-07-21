from __future__ import annotations

from typing import Any, Dict, List

from app.agents.base_agent import BaseAgent
from app.models.schemas import AudienceLevel, RepoMeta, SummaryReport
from app.services.repo_analyzer import RepoIndex


class ComparisonAgent(BaseAgent):
    name = "comparison-agent"

    async def run(
        self,
        meta_a: RepoMeta,
        summary_a: SummaryReport,
        index_a: RepoIndex,
        meta_b: RepoMeta,
        summary_b: SummaryReport,
        index_b: RepoIndex,
        audience: AudienceLevel,
    ) -> Dict[str, Any]:
        system_prompt = (
            "You compare two GitHub repositories for a developer deciding "
            "between them. Base every claim only on the summaries and stats "
            "given below — do not invent capabilities. Be balanced and "
            "specific about trade-offs rather than declaring one strictly "
            "better. " + self.audience_instruction(audience) + "\n\n"
            "Respond ONLY with a JSON object: "
            '{"comparison_markdown": "a markdown report with sections for '
            'Purpose, Technology Stack, Architecture Style, Maturity/Popularity, '
            'and When to choose each", "verdict_table": [{"dimension": "...", '
            '"repo_a": "...", "repo_b": "..."}, ...] with 5-8 rows}'
        )

        def repo_block(meta: RepoMeta, summary: SummaryReport, index: RepoIndex) -> str:
            return (
                f"Name: {meta.full_name}\n"
                f"Stars: {meta.stars}, Forks: {meta.forks}\n"
                f"Primary language: {meta.primary_language}\n"
                f"Languages detected: {', '.join(index.language_counts.keys()) or 'n/a'}\n"
                f"Summary: {summary.tldr} {summary.purpose}\n"
                f"Technologies: {', '.join(summary.technologies)}\n"
                f"Functionality: {'; '.join(summary.functionality)}\n"
            )

        user_prompt = (
            f"## Repository A\n{repo_block(meta_a, summary_a, index_a)}\n\n"
            f"## Repository B\n{repo_block(meta_b, summary_b, index_b)}\n\n"
            "Produce the comparison JSON now."
        )

        raw = await self._call(system_prompt, user_prompt, json_mode=True, temperature=0.3, max_tokens=1800)
        try:
            data = self.parse_json(raw)
        except Exception:
            data = {}

        return {
            "comparison_markdown": data.get("comparison_markdown", "") or "A structured comparison couldn't be generated this time — the summaries above are still accurate.",
            "verdict_table": data.get("verdict_table", []) or [],
        }
