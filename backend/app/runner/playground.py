"""Live Playground queries, answered from the config's existing collection (no re-indexing)."""

import time

from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app.models import Chunk, RagConfig
from app.retrieval.retriever import search
from app.runner.pipeline import config_to_schema, generate_answer
from app.schemas.playground import PlaygroundResponse
from app.utils.exceptions import InvalidStateError


def answer_query(db: Session, rag_config: RagConfig, question: str) -> PlaygroundResponse:
    """search -> (rerank) -> generate against the config's already indexed collection."""
    if not db.scalar(select(exists().where(Chunk.collection_id == rag_config.collection_id))):
        raise InvalidStateError(
            "This configuration has no indexed chunks yet. Run the experiment first."
        )

    started = time.perf_counter()
    retrieved = search(str(rag_config.collection_id), question, config_to_schema(rag_config))
    retrieved_at = time.perf_counter()
    generation = generate_answer(question, retrieved)
    finished = time.perf_counter()
    return PlaygroundResponse(
        answer=generation.text,
        retrieved_chunks=retrieved,
        retrieval_time_ms=(retrieved_at - started) * 1000,
        generation_time_ms=(finished - retrieved_at) * 1000,
    )
