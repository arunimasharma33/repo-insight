from __future__ import annotations

from app.agents.base_agent import BaseAgent
from app.models.schemas import AudienceLevel, RuntimeFlow
from app.services.repo_analyzer import RepoIndex


class RuntimeAgent(BaseAgent):
    name = "runtime-agent"

    async def run(self, index: RepoIndex, audience: AudienceLevel) -> RuntimeFlow:
        digest = self.build_repo_digest(index)
        entrypoints = [kc.path for kc in index.key_components if kc.kind == "entrypoint"]

        system_prompt = (
            "You are a systems engineer explaining program execution flow. "
            "Based ONLY on the repository digest provided (file tree, detected "
            "entrypoints, and file excerpts), describe what plausibly happens "
            "when this project is started/run, from process boot to serving "
            "its main function. Be explicit when you are inferring rather than "
            "reading it directly from code. " + self.audience_instruction(audience) + "\n\n"
            "Respond ONLY with a JSON object with keys: "
            '"entrypoints" (array of file paths that look like where '
            'execution starts), "steps" (array of 5-10 short strings, each '
            "one stage of what happens at runtime, in chronological order)."
        )

        user_prompt = (
            f"Detected entrypoint candidates: {entrypoints or 'none confidently detected'}\n\n"
            f"{digest}\n\n"
            "Produce the JSON runtime flow now."
        )

        raw = await self._call(system_prompt, user_prompt, json_mode=True, temperature=0.25, max_tokens=1200)
        try:
            data = self.parse_json(raw)
        except Exception:
            # Same rationale as SummaryAgent: don't fail the whole analysis
            # just because this one enrichment call returned malformed JSON.
            data = {}

        steps = data.get("steps", []) or []
        detected_entrypoints = data.get("entrypoints", []) or entrypoints

        def sanitize(text: str, max_len: int = 70) -> str:
            cleaned = (
                text.replace('"', "'")
                .replace("[", "(")
                .replace("]", ")")
                .replace("{", "(")
                .replace("}", ")")
                .replace("|", "-")
                .replace("\n", " ")
                .strip()
            )
            return (cleaned[: max_len - 1].rstrip() + "…") if len(cleaned) > max_len else (cleaned or "step")

        diagram_lines = ["flowchart TD"]
        prev_id = None
        for i, step in enumerate(steps):
            node_id = f"S{i}"
            diagram_lines.append(f'  {node_id}["{sanitize(step)}"]')
            if prev_id:
                diagram_lines.append(f"  {prev_id} --> {node_id}")
            prev_id = node_id

        return RuntimeFlow(
            steps=steps,
            entrypoints=detected_entrypoints,
            diagram_mermaid="\n".join(diagram_lines) if steps else "flowchart TD\n  A[No runtime steps could be inferred]",
        )
