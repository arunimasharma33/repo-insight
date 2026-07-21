from __future__ import annotations

from app.agents.base_agent import BaseAgent
from app.models.schemas import ArchitectureReport, AudienceLevel, KeyComponent
from app.services.repo_analyzer import (
    RepoIndex,
    build_architecture_mermaid,
    build_module_map,
    build_relationship_mermaid,
)


class ArchitectureAgent(BaseAgent):
    name = "architecture-agent"

    async def run(self, index: RepoIndex, audience: AudienceLevel) -> ArchitectureReport:
        module_map = build_module_map(index)
        key_components = list(index.key_components)

        # Ask the LLM to (a) identify core modules beyond the
        # deterministically-detected entrypoints/configs, and (b) describe how
        # the main pieces relate to each other, since both require actually
        # understanding what the code does rather than just its file layout.
        digest = self.build_repo_digest(index, max_files=20, max_chars_per_file=900)
        system_prompt = (
            "You identify the most architecturally important source files in "
            "a repository digest, and how they connect to each other. " + self.audience_instruction(audience) + "\n\n"
            "Respond ONLY with a JSON object:\n"
            '{"core_modules": [{"path": "...", "reason": "one short sentence"}], '
            '"relationships": [{"from": "...", "to": "...", "label": "1-3 word verb phrase, e.g. \'calls\', \'imports\', \'renders\', \'mounts routes\'"}]}\n'
            "Rules: list at most 8 core_modules. List at most 15 relationships, "
            "each describing a real dependency/call/import/render relationship "
            "you can actually infer from the digest — not a guess. Both \"from\" "
            "and \"to\" MUST be paths that literally appear in the digest "
            "(a file path, or a top-level directory name like \"frontend\" or "
            "\"backend\"). If you can't confidently infer any relationships, "
            'return an empty array for "relationships" rather than inventing ones.'
        )
        user_prompt = digest + "\n\nIdentify the core modules and their relationships now."

        relationships: list[tuple[str, str, str]] = []
        try:
            raw = await self._call(system_prompt, user_prompt, json_mode=True, temperature=0.2, max_tokens=1100)
            data = self.parse_json(raw)
            valid_paths = {f.path for f in index.files}

            for item in data.get("core_modules", []) or []:
                path = item.get("path")
                if path in valid_paths and path not in {kc.path for kc in key_components}:
                    key_components.append(
                        KeyComponent(path=path, kind="core-module", reason=item.get("reason", "Identified as core logic."))
                    )

            for rel in data.get("relationships", []) or []:
                src, dst, label = rel.get("from"), rel.get("to"), rel.get("label", "")
                if isinstance(src, str) and isinstance(dst, str):
                    relationships.append((src, dst, label if isinstance(label, str) else ""))
        except Exception:
            # Architecture tab still works fully from deterministic analysis
            # even if this enrichment call fails or the API key isn't set.
            pass

        valid_nodes = {f.path for f in index.files} | set(index.top_level_dirs)
        diagram = build_relationship_mermaid(key_components, relationships, valid_nodes)
        if not diagram:
            # No usable LLM-identified relationships (key missing, model
            # returned nothing confident, etc.) — fall back to the
            # deterministic directory/entrypoint diagram so the tab never
            # shows a blank chart.
            diagram = build_architecture_mermaid(index)

        return ArchitectureReport(
            tree=index.tree,
            key_components=key_components[:30],
            module_map=module_map,
            diagram_mermaid=diagram,
        )
