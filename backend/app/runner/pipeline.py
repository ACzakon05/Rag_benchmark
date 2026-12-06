"""RAG pipeline steps shared by the benchmark (orchestrator) and the Playground."""

from app.llm.client import LLMResponse, get_generation_client
from app.models import RagConfig
from app.schemas.chunk import ScoredChunk
from app.schemas.config import ChunkingStrategy
from app.schemas.experiment import RagConfig as RagConfigSchema

# The prompt is in Polish on purpose: the corpus and testset are Polish, like the judge prompt.
GENERATION_SYSTEM_PROMPT = (
    "Odpowiadasz na pytania wyłącznie na podstawie podanych fragmentów dokumentów. "
    "Nie korzystaj z wiedzy spoza fragmentów. Jeśli fragmenty nie zawierają odpowiedzi, "
    "napisz wprost, że nie wiesz. Odpowiadaj zwięźle, w języku pytania."
)


def generate_answer(question: str, context: list[ScoredChunk]) -> LLMResponse:
    """Answers the question with the generation model, grounded in the retrieved chunks."""
    fragments = "\n\n".join(f"[{c.rank}] {c.chunk.text}" for c in context) or "(brak fragmentów)"
    prompt = f"Fragmenty:\n{fragments}\n\nPytanie: {question}"
    return get_generation_client().generate(prompt, system=GENERATION_SYSTEM_PROMPT)


def warm_up_generation() -> None:
    """Loads the generation model up front so the first question's timing isn't inflated."""
    get_generation_client().generate("ok")


def config_to_schema(config: RagConfig) -> RagConfigSchema:
    """`rag_config` row (+ its collection) -> the schema ingestion and retrieval accept."""
    collection = config.collection
    return RagConfigSchema.model_construct(
        label=config.label,
        chunking=ChunkingStrategy(collection.chunking),
        chunk_size_tokens=collection.chunk_size_tokens,
        chunk_overlap_tokens=collection.chunk_overlap_tokens,
        retrieval=config.retrieval,
        top_k=config.top_k,
        reranking_enabled=config.reranking_enabled,
    )
