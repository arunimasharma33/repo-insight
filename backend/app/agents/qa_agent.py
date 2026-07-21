from __future__ import annotations

from typing import List

from app.agents.base_agent import BaseAgent
from app.models.schemas import AudienceLevel, QAResponse
from app.services.repo_analyzer import RepoIndex
from app.services.vector_store import RepoVectorStore


class QAAgent(BaseAgent):
    name = "qa-agent"

    async def run(
        self,
        question: str,
        index: RepoIndex,
        vector_store: RepoVectorStore,
        audience: AudienceLevel,
    ) -> QAResponse:
        results = await vector_store.search(question, k=6)

        context_blocks: List[str] = []
        sources: List[str] = []
        for chunk, score in results:
            context_blocks.append(
                f"### {chunk.path} (lines {chunk.start_line}-{chunk.end_line})\n```\n{chunk.text}\n```"
            )
            if chunk.path not in sources:
                sources.append(chunk.path)

        context = "\n\n".join(context_blocks) if context_blocks else "(No closely matching code was found for this question.)"

        system_prompt = (
            "You are a repository assistant answering questions about a "
            "specific codebase using only the retrieved code excerpts given "
            "to you. If the excerpts don't contain the answer, say so plainly "
            "instead of guessing. Format your answer as clean, well-structured "
            "Markdown: use short paragraphs, and only use bullet lists or "
            "`inline code` when they genuinely aid clarity — do not wrap whole "
            "sentences in bold or add decorative symbols. Reference file paths "
            "using inline code formatting (e.g. `app/main.py`). "
            + self.audience_instruction(audience)
        )
        user_prompt = (
            f"Question: {question}\n\n"
            f"Retrieved code context:\n{context}\n\n"
            "Answer the question now, grounded strictly in the context above."
        )

        answer = await self._call(system_prompt, user_prompt, json_mode=False, temperature=0.2, max_tokens=900)
        return QAResponse(answer=answer.strip(), sources=sources)
