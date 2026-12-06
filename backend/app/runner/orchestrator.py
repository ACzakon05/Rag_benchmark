"""Modul Wykonawczy (Osoba 1) — orkiestracja eksperymentu.

Odpowiedzialnosc: spina ingestion + retrieval + evaluation, mierzy czasy i tokeny,
prowadzi sekwencyjna petle wykonawcza (1 zapytanie naraz dla modeli lokalnych).

Przeplyw (per konfiguracja):
  1. chunk_documents -> index_chunks (brakujace kolekcje, wspoldzielone - ADR-0004)
  2. dla kazdego pytania: search -> (reranking) -> generate -> evaluate
  3. zapis wynikow do PostgreSQL; postep wynika z zapisanych wynikow (ExperimentProgress)
"""

from __future__ import annotations

import time
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.evaluation.evaluator import evaluate
from app.ingestion.chunker import chunk_documents
from app.models import Chunk, Experiment, Question, QuestionResult, RagConfig, RetrievedChunk
from app.retrieval.retriever import index_chunks, search, warm_up
from app.runner.pipeline import config_to_schema, generate_answer, warm_up_generation
from app.schemas.experiment import ExperimentStatus
from app.schemas.experiment import RagConfig as RagConfigSchema


def run_experiment(experiment_id: UUID) -> None:
    """Zadanie w tle: wykonuje caly eksperyment sekwencyjnie i zapisuje wyniki."""
    with SessionLocal() as db:
        experiment = db.get(Experiment, experiment_id)
        if experiment is None:
            return
        try:
            _set_status(db, experiment, ExperimentStatus.INDEXING, started_at=datetime.now(UTC))
            _index_missing_collections(db, experiment)

            _set_status(db, experiment, ExperimentStatus.RUNNING)
            warm_up_generation()
            for rag_config in experiment.configs:
                config = config_to_schema(rag_config)
                warm_up(config)
                for question in experiment.dataset.questions:
                    db.add(_run_question(rag_config, config, question))
                    db.commit()

            _set_status(db, experiment, ExperimentStatus.COMPLETED, finished_at=datetime.now(UTC))
        except Exception as e:
            db.rollback()
            _set_status(
                db, experiment, ExperimentStatus.FAILED, error=str(e), finished_at=datetime.now(UTC)
            )
            raise


def _set_status(
    db: Session, experiment: Experiment, status: ExperimentStatus, **fields: object
) -> None:
    experiment.status = status
    for name, value in fields.items():
        setattr(experiment, name, value)
    db.commit()


def _index_missing_collections(db: Session, experiment: Experiment) -> None:
    """Chunking + indeksowanie raz na kolekcje; kolekcje zaindeksowane wczesniej sa pomijane."""
    documents = [(str(d.id), d.path) for d in experiment.dataset.documents]
    done: set[UUID] = set()
    for rag_config in experiment.configs:
        collection_id = rag_config.collection_id
        if collection_id in done or _is_indexed(db, collection_id):
            done.add(collection_id)
            continue
        chunks = chunk_documents(documents, config_to_schema(rag_config))
        if not chunks:
            raise ValueError("No text could be extracted from the dataset's documents.")
        index_chunks(str(collection_id), chunks)
        done.add(collection_id)


def _is_indexed(db: Session, collection_id: UUID) -> bool:
    return bool(db.scalar(select(exists().where(Chunk.collection_id == collection_id))))


def _run_question(
    rag_config: RagConfig, config: RagConfigSchema, question: Question
) -> QuestionResult:
    """search -> generate -> evaluate; czasy systemowe nie obejmuja oceny sedziego."""
    started = time.perf_counter()
    retrieved = search(str(rag_config.collection_id), question.question, config)
    retrieved_at = time.perf_counter()
    generation = generate_answer(question.question, retrieved)
    finished = time.perf_counter()

    # evaluate() uzupelnia contains_expected_snippet w `retrieved`.
    metrics = evaluate(
        question.question,
        question.ground_truth_answer,
        retrieved,
        generation.text,
        expected_snippet=question.expected_context_snippet,
        k=config.top_k,
    )

    result = QuestionResult(
        rag_config_id=rag_config.id,
        question_id=question.id,
        generated_answer=generation.text,
        recall_at_k=metrics.retrieval.recall_at_k,
        mrr=metrics.retrieval.mrr,
        answer_correctness=metrics.judge.answer_correctness,
        faithfulness=metrics.judge.faithfulness,
        judge_rationale=metrics.judge.rationale,
        retrieval_time_ms=(retrieved_at - started) * 1000,
        generation_time_ms=(finished - retrieved_at) * 1000,
        total_time_ms=(finished - started) * 1000,
        prompt_tokens=generation.prompt_tokens,
        completion_tokens=generation.completion_tokens,
    )
    result.retrieved = [
        RetrievedChunk(
            chunk_id=UUID(scored.chunk.chunk_id),
            rank=scored.rank,
            score=scored.score,
            contains_expected_snippet=bool(scored.contains_expected_snippet),
        )
        for scored in retrieved
    ]
    return result
