"""Experiment results endpoints (US-3, US-4)."""

from uuid import UUID

from fastapi import APIRouter

from app.database import DbSession
from app.schemas.evaluation import ExperimentResults
from app.services.experiment_service import experiment_service

router = APIRouter()


@router.get("/experiments/{experiment_id}/results")
def get_results(experiment_id: UUID, db: DbSession) -> ExperimentResults:
    """Aggregate table (macro) + per-question details (micro); partial while still running."""
    return experiment_service.get_results(db, experiment_id)


@router.get("/experiments/{experiment_id}/export")
def export_results(experiment_id: str, fmt: str = "json"):
    """Should-have: export results as CSV / JSON."""
    raise NotImplementedError
