"""Playground endpoints (US-5)."""

from fastapi import APIRouter

from app.database import DbSession
from app.schemas.playground import PlaygroundQuery, PlaygroundResponse
from app.services.playground_service import playground_service

router = APIRouter()


@router.post("/playground/ask")
def ask(query: PlaygroundQuery, db: DbSession) -> PlaygroundResponse:
    """Live question to the chosen config, answered from its existing index (no re-indexing)."""
    return playground_service.ask(db, query)


# Should-have: expose the chosen config as a permanent REST endpoint POST /api/v1/ask
# for external apps — to be designed in a later iteration.
