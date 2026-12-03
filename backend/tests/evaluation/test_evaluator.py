import json
from unittest.mock import patch

import pytest

from app.evaluation.evaluator import compute_retrieval_metrics, evaluate, judge_answer, snippet_hit
from app.llm.client import LLMClient, LLMResponse
from app.schemas.chunk import DocumentChunk, ScoredChunk

SNIPPET = "Limit wynosi sto jednostek dziennie"
QUESTION = "Ile jednostek można wykorzystać dziennie?"
GROUND_TRUTH = "Sto jednostek."
ANSWER = "Dziennie można wykorzystać sto jednostek."


def _chunk(rank: int, text: str) -> ScoredChunk:
    return ScoredChunk(
        chunk=DocumentChunk(chunk_id=str(rank), document_id="demo", text=text, position=rank - 1),
        score=1 / rank,
        rank=rank,
    )


@pytest.mark.parametrize(
    ("text", "expected_snippet", "expected"),
    [
        ("Zasady: LIMIT wynosi, sto\njednostek dziennie.", SNIPPET, True),
        ("Limit wynosi sto jednostek.", SNIPPET, True),
        ("Limit wynosi sto.", SNIPPET, False),
        ("Limit wynosi pięćset jednostek dziennie.", SNIPPET, False),
        ("Dowolny tekst.", "", False),
    ],
    ids=["normalized", "at-threshold", "below-threshold", "wrong-value", "empty-snippet"],
)
def test_snippet_hit(text: str, expected_snippet: str, expected: bool) -> None:
    assert snippet_hit(text, expected_snippet) is expected


@pytest.mark.parametrize(
    ("k", "recall", "reciprocal_rank"),
    [(2, 1.0, 0.5), (1, 0.0, 0.0)],
)
def test_retrieval_metrics_use_first_rank_within_k_and_mark_all_chunks(
    k: int, recall: float, reciprocal_rank: float
) -> None:
    chunks = [_chunk(3, SNIPPET), _chunk(1, "Informacje ogólne."), _chunk(2, SNIPPET)]

    metrics = compute_retrieval_metrics(chunks, SNIPPET, k)

    assert metrics.recall_at_k == recall
    assert metrics.mrr == reciprocal_rank
    assert [chunk.rank for chunk in chunks] == [3, 1, 2]
    assert [chunk.contains_expected_snippet for chunk in chunks] == [True, False, True]


def test_retrieval_metrics_without_chunks() -> None:
    metrics = compute_retrieval_metrics([], SNIPPET, k=3)

    assert metrics.recall_at_k == 0.0
    assert metrics.mrr == 0.0


def test_evaluate_retries_invalid_json_and_returns_both_metrics() -> None:
    source = _chunk(1, SNIPPET)
    client = LLMClient("test-model")
    invalid = LLMResponse("{", 0, 0)
    valid = LLMResponse(
        '{"answer_correctness": 1.0, "faithfulness": 0.8, "rationale": "Ocena testowa."}',
        0,
        0,
    )

    with (
        patch("app.evaluation.evaluator.get_judge_client", return_value=client),
        patch.object(client, "_complete", side_effect=[invalid, valid]) as complete,
    ):
        result = evaluate(QUESTION, GROUND_TRUTH, [source], ANSWER, expected_snippet=SNIPPET, k=1)

    assert complete.call_count == 2
    messages = complete.call_args.args[0]
    assert json.loads(messages[-1]["content"]) == {
        "question": QUESTION,
        "ground_truth_answer": GROUND_TRUTH,
        "retrieved_context": [SNIPPET],
        "generated_answer": ANSWER,
    }
    assert result.retrieval.recall_at_k == 1.0
    assert result.retrieval.mrr == 1.0
    assert source.contains_expected_snippet is True
    assert result.judge.answer_correctness == 1.0
    assert result.judge.faithfulness == 0.8
    assert result.judge.rationale == "Ocena testowa."


def test_judge_returns_missing_scores_when_all_attempts_are_out_of_range() -> None:
    client = LLMClient("test-model", max_json_attempts=3)
    invalid = LLMResponse(
        '{"answer_correctness": 1.5, "faithfulness": 0.8, "rationale": "Poza skalą."}',
        0,
        0,
    )

    with (
        patch("app.evaluation.evaluator.get_judge_client", return_value=client),
        patch.object(client, "_complete", return_value=invalid) as complete,
    ):
        result = judge_answer(QUESTION, GROUND_TRUTH, [], ANSWER)

    assert complete.call_count == 3
    assert result.answer_correctness is None
    assert result.faithfulness is None
    assert result.rationale is None
