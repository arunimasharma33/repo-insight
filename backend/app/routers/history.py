from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.db_models import AnalysisHistory, User
from app.models.schemas import HistoryItem
from app.services.auth_service import get_current_user

router = APIRouter(prefix="/api/history", tags=["history"])


@router.get("", response_model=list[HistoryItem])
async def list_history(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(AnalysisHistory)
        .filter(AnalysisHistory.user_id == user.id)
        .order_by(AnalysisHistory.created_at.desc())
        .limit(100)
        .all()
    )
    return [
        HistoryItem(
            id=r.id,
            session_id=r.session_id,
            repo_url=r.repo_url,
            full_name=r.full_name,
            kind=r.kind,
            audience=r.audience,
            tldr=r.tldr,
            created_at=r.created_at.isoformat(),
        )
        for r in rows
    ]


@router.get("/{history_id}")
async def get_history_item(history_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    row = (
        db.query(AnalysisHistory)
        .filter(AnalysisHistory.id == history_id, AnalysisHistory.user_id == user.id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="History entry not found.")
    return json.loads(row.response_json)


@router.delete("/{history_id}")
async def delete_history_item(history_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    row = (
        db.query(AnalysisHistory)
        .filter(AnalysisHistory.id == history_id, AnalysisHistory.user_id == user.id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="History entry not found.")
    db.delete(row)
    db.commit()
    return {"ok": True}
