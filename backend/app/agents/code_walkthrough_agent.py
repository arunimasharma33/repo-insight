from __future__ import annotations

from typing import List

from app.agents.base_agent import BaseAgent
from app.models.schemas import AudienceLevel, CodeWalkthroughItem
from app.services.repo_analyzer import RepoIndex


class CodeWalkthroughAgent(BaseAgent):
    name = "code-walkthrough-agent"

    async def run(self, index: RepoIndex, audience: AudienceLevel, max_files: int = 5) -> List[CodeWalkthroughItem]:
        # Prefer entrypoints and core modules; fall back to the largest source files.
        priority_paths = [
            kc.path for kc in index.key_components if kc.kind in ("entrypoint", "core-module")
        ]
        files_by_path = {f.path: f for f in index.files}
        chosen_paths = [p for p in priority_paths if p in files_by_path][:max_files]

        if len(chosen_paths) < max_files:
            remaining = [
                f for f in sorted(index.files, key=lambda f: -len(f.content))
                if f.path not in chosen_paths and f.language
            ]
            for f in remaining:
                if len(chosen_paths) >= max_files:
                    break
                chosen_paths.append(f.path)

        items: List[CodeWalkthroughItem] = []
        for path in chosen_paths:
            f = files_by_path.get(path)
            if not f:
                continue
            item = await self._walkthrough_file(path, f.content, audience)
            if item:
                items.append(item)
        return items

    async def _walkthrough_file(self, path: str, content: str, audience: AudienceLevel) -> CodeWalkthroughItem | None:
        system_prompt = (
            "You explain source code files to developers, function by "
            "function where relevant. " + self.audience_instruction(audience) + "\n\n"
            "Respond ONLY with a JSON object: "
            '{"symbol": "the main function/class/module name", "kind": '
            '"function|class|module", "explanation": "3-6 sentences on what '
            'this file does and how", "beginner_notes": "1-3 sentences of '
            'extra context useful to a beginner, or empty string if audience '
            'is advanced"}.'
        )
        user_prompt = f"File: {path}\n\n```\n{content[:4000]}\n```\n\nExplain this file now."

        try:
            raw = await self._call(system_prompt, user_prompt, json_mode=True, temperature=0.25, max_tokens=700)
            data = self.parse_json(raw)
        except Exception:
            return None

        return CodeWalkthroughItem(
            path=path,
            symbol=data.get("symbol", path),
            kind=data.get("kind", "module"),
            explanation=data.get("explanation", ""),
            beginner_notes=data.get("beginner_notes") or None,
        )
