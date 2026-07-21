from __future__ import annotations

import asyncio
import logging
from typing import List, Tuple

from app.agents.architecture_agent import ArchitectureAgent
from app.agents.code_walkthrough_agent import CodeWalkthroughAgent
from app.agents.comparison_agent import ComparisonAgent
from app.agents.doc_enhancer_agent import DocEnhancerAgent
from app.agents.qa_agent import QAAgent
from app.agents.runtime_agent import RuntimeAgent
from app.agents.summary_agent import SummaryAgent
from app.models.schemas import (
    AnalyzeResponse,
    AudienceLevel,
    CompareResponse,
    DocEnhanceResponse,
    QAResponse,
)
from app.db import SessionLocal
from app.models.db_models import AnalysisHistory
from app.services import github_service
from app.services.repo_analyzer import analyze_repo
from app.services.session_store import Session, session_store
from app.services.vector_store import RepoVectorStore
from app.utils.chunking import chunk_file

logger = logging.getLogger("repo_insight.orchestrator")

summary_agent = SummaryAgent()
runtime_agent = RuntimeAgent()
architecture_agent = ArchitectureAgent()
walkthrough_agent = CodeWalkthroughAgent()
qa_agent = QAAgent()
doc_agent = DocEnhancerAgent()
comparison_agent = ComparisonAgent()


async def _ingest(repo_url: str, branch: str | None) -> Tuple[Session, List[str]]:
    """Clones the repo, builds the deterministic index + vector store, and registers a session."""
    warnings: List[str] = []
    owner, repo = github_service.parse_github_url(repo_url)
    meta = await github_service.fetch_repo_metadata(owner, repo)

    repo_path = github_service.clone_repo(owner, repo, branch or meta.default_branch)
    try:
        index = analyze_repo(repo_path)
    except Exception:
        github_service.cleanup_repo(repo_path)
        raise

    if index.truncated:
        warnings.append(
            f"Repository is large — analysis used the first "
            f"{len(index.files)} indexed files as a representative sample."
        )

    chunks = []
    for f in index.files:
        chunks.extend(chunk_file(f.path, f.content))

    vector_store = RepoVectorStore(chunks)
    await vector_store.build()

    session_id = session_store.create_id()
    session = Session(
        session_id=session_id,
        meta=meta,
        index=index,
        vector_store=vector_store,
        repo_path=repo_path,
    )
    session_store.put(session)
    return session, warnings


def _save_history(
    user_id: int | None,
    session_id: str,
    repo_url: str,
    full_name: str,
    kind: str,
    audience: AudienceLevel,
    tldr: str | None,
    response_obj,
) -> None:
    if user_id is None:
        return
    import json

    db = SessionLocal()
    try:
        row = AnalysisHistory(
            user_id=user_id,
            session_id=session_id,
            repo_url=repo_url,
            full_name=full_name,
            kind=kind,
            audience=audience.value if hasattr(audience, "value") else str(audience),
            tldr=tldr,
            response_json=json.dumps(response_obj, default=str),
        )
        db.add(row)
        db.commit()
    except Exception:
        logger.exception("Failed to save analysis history (non-fatal)")
        db.rollback()
    finally:
        db.close()


async def run_full_analysis(
    repo_url: str,
    branch: str | None,
    audience: AudienceLevel,
    user_id: int | None = None,
) -> AnalyzeResponse:
    session, warnings = await _ingest(repo_url, branch)

    summary, runtime, architecture = await asyncio.gather(
        summary_agent.run(session.meta, session.index, audience),
        runtime_agent.run(session.index, audience),
        architecture_agent.run(session.index, audience),
    )
    walkthrough = await walkthrough_agent.run(session.index, audience)

    response = AnalyzeResponse(
        session_id=session.session_id,
        meta=session.meta,
        summary=summary,
        runtime=runtime,
        architecture=architecture,
        walkthrough=walkthrough,
        indexed_files=len(session.index.files),
        warnings=warnings,
    )

    _save_history(
        user_id=user_id,
        session_id=session.session_id,
        repo_url=repo_url,
        full_name=session.meta.full_name,
        kind="analysis",
        audience=audience,
        tldr=summary.tldr,
        response_obj=response.model_dump(),
    )

    return response


async def answer_question(session_id: str, question: str, audience: AudienceLevel) -> QAResponse:
    session = session_store.get(session_id)
    if session is None:
        raise KeyError(f"Unknown or expired session_id: {session_id}")
    return await qa_agent.run(question, session.index, session.vector_store, audience)


async def enhance_docs(session_id: str) -> DocEnhanceResponse:
    session = session_store.get(session_id)
    if session is None:
        raise KeyError(f"Unknown or expired session_id: {session_id}")
    # Reuse a fresh, fast summary so the doc enhancer has purpose/tech context.
    summary = await summary_agent.run(session.meta, session.index, AudienceLevel.advanced)
    return await doc_agent.run(session.meta, session.index, summary)


async def compare_repos(
    repo_url_a: str,
    repo_url_b: str,
    audience: AudienceLevel,
    user_id: int | None = None,
) -> CompareResponse:
    (session_a, _warn_a), (session_b, _warn_b) = await asyncio.gather(
        _ingest(repo_url_a, None),
        _ingest(repo_url_b, None),
    )

    summary_a, summary_b = await asyncio.gather(
        summary_agent.run(session_a.meta, session_a.index, audience),
        summary_agent.run(session_b.meta, session_b.index, audience),
    )

    result = await comparison_agent.run(
        session_a.meta, summary_a, session_a.index,
        session_b.meta, summary_b, session_b.index,
        audience,
    )

    response = CompareResponse(
        session_id_a=session_a.session_id,
        session_id_b=session_b.session_id,
        summary_a=summary_a,
        summary_b=summary_b,
        comparison_markdown=result["comparison_markdown"],
        verdict_table=result["verdict_table"],
    )

    _save_history(
        user_id=user_id,
        session_id=session_a.session_id,
        repo_url=f"{repo_url_a} vs {repo_url_b}",
        full_name=f"{session_a.meta.full_name} vs {session_b.meta.full_name}",
        kind="comparison",
        audience=audience,
        tldr=f"{summary_a.tldr} — vs — {summary_b.tldr}",
        response_obj=response.model_dump(),
    )

    return response
