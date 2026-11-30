
import streamlit as st


TRANSLATIONS = {
    "en": {
        "language": "Language",
        "english": "English",
        "polish": "Polski",

        "configurator.title": "Experiment configurator",
        "configurator.description": (
            "Prepare source documents and a test question set "
            "for your RAG benchmark."
        ),

        "documents.title": "1. Source documents",
        "documents.upload": "Upload documents",
        "documents.help": "You can select multiple documents.",
        "documents.count": "Number of documents: {count}",
        "documents.duplicates": "Duplicate files were skipped:",
        "documents.duplicate_item": (
            "- `{duplicate}` is identical to `{original}`"
        ),

        "testset.title": "2. Test question set",
        "testset.upload": "Upload test set",
        "testset.help": (
            "Required fields: question, ground_truth_answer, "
            "expected_context_snippet."
        ),
        "testset.invalid_type": "The JSON file must contain a list of questions.",
        "testset.missing_fields": "Missing required fields: {fields}",
        "testset.empty": "The test set does not contain any questions.",
        "testset.success": "Successfully loaded {count} questions.",
        "testset.preview": "Preview questions",
        "testset.invalid": "Invalid test set: {error}",

        "summary.title": "3. Dataset summary",
        "summary.documents": "Documents",
        "summary.size": "Document size",
        "summary.questions": "Questions",
        "summary.ready": "Dataset is ready for configuration.",
        "summary.waiting": (
            "Upload documents and a valid test set "
            "to see the dataset summary."
        ),

        "dataset.upload_to_backend": "Send dataset to backend",
        "dataset.sending": "Uploading dataset...",
        "dataset.uploaded": "Dataset successfully saved on backend.",
        "dataset.backend_id": "Dataset ID: {dataset_id}",
        "dataset.upload_error": "Dataset upload failed: {error}",

        "documents.duplicate_names": "Documents must have unique names: {names}",
        "testset.invalid_row": "Row {row} must be an object.",
        "testset.row_missing_fields": "Row {row} is missing fields: {fields}",
        "testset.invalid_value": "Row {row}: field '{field}' must contain non-empty text.",
        "dataset.missing_id": "The backend response did not include a dataset ID.",
        "variants.title": "4. RAG configurations",
        "variants.count": "Number of configurations",
        "variants.chunking": "Chunking strategy",
        "variants.fixed_tokens": "Fixed token count",
        "variants.structural": "Document structure",
        "variants.chunk_size_tokens": "Chunk size (tokens)",
        "variants.chunk_overlap_tokens": "Chunk overlap (tokens)",
        "variants.retrieval": "Retrieval method",
        "variants.dense": "Vector search (Dense)",
        "variants.hybrid": "Hybrid search (Dense + BM25)",
        "variants.top_k": "Number of retrieved chunks (k)",
        "variants.reranking": "Enable reranking",
        "benchmark.requires_dataset": "Send the dataset to the backend to run a benchmark.",
        "benchmark.start": "Run benchmark",
        "benchmark.starting": "Starting the benchmark…",
        "benchmark.missing_id": "The backend response did not include an experiment ID.",
        "benchmark.start_error": "Could not start the benchmark: {error}",
        "benchmark.progress": "Benchmark progress",
        "benchmark.id": "Experiment ID: {experiment_id}",
        "benchmark.poll_error": "Could not refresh progress. Retrying automatically. {error}",
        "benchmark.pending": "Waiting in the queue",
        "benchmark.indexing": "Indexing documents",
        "benchmark.running": "Benchmark in progress",
        "benchmark.completed": "Benchmark completed",
        "benchmark.failed": "Benchmark failed",
        "benchmark.counters": "Configuration {config}/{configs}, questions completed {question}/{questions}",

        "dashboard.title": "Experiment dashboard",
        "dashboard.description": "Compare RAG configurations and inspect individual results.",
        "dashboard.no_experiment": "No experiment selected. Run a benchmark in the Configurator first.",
        "dashboard.loading": "Loading experiment results...",
        "dashboard.load_error": "Could not load experiment results: {error}",
        "dashboard.empty": "No results available for this experiment yet.",
        "dashboard.experiment_summary": "Experiment summary",
        "dashboard.configurations": "Configurations",
        "dashboard.questions": "Questions",
        "dashboard.status": "Status",
        "dashboard.completed": "Completed",

        "dashboard.macro.title": "1. Configuration comparison",
        "dashboard.macro.description": "Aggregated metrics for all RAG configurations.",
        "dashboard.macro.table": "Configuration comparison",
        "dashboard.macro.config": "Configuration",
        "dashboard.macro.recall": "Recall@k",
        "dashboard.macro.mrr": "MRR",
        "dashboard.macro.correctness": "Answer correctness",
        "dashboard.macro.faithfulness": "Faithfulness",
        "dashboard.macro.retrieval_time": "Avg. retrieval time (ms)",
        "dashboard.macro.total_time": "Avg. total time (s)",
        "dashboard.macro.tokens": "Total tokens used",
        "dashboard.macro.best": "Best results are highlighted in green.",
        "dashboard.macro.no_data": "No aggregated results available.",

        "dashboard.micro.title": "2. Question inspection",
        "dashboard.micro.description": "Compare generated answers and retrieved context for a selected question.",
        "dashboard.micro.select_question": "Select a question to inspect:",
        "dashboard.micro.question": "Question",
        "dashboard.micro.ground_truth": "Ground truth answer",
        "dashboard.micro.generated_answers": "Generated answers",
        "dashboard.micro.configuration": "Configuration {label}",
        "dashboard.micro.no_results": "No results found for the selected question.",

        "dashboard.judge.title": "LLM judge evaluation",
        "dashboard.judge.correctness": "Answer correctness",
        "dashboard.judge.faithfulness": "Faithfulness",
        "dashboard.judge.rationale": "Evaluation rationale",
        "dashboard.judge.no_score": "Score unavailable",
        "dashboard.judge.no_rationale": "No evaluation rationale available.",

        "dashboard.system.title": "Performance metrics",
        "dashboard.system.retrieval_time": "Retrieval time",
        "dashboard.system.total_time": "Total time",
        "dashboard.system.tokens": "Tokens used",

        "dashboard.chunks.title": "Retrieved chunks",
        "dashboard.chunks.item": "Chunk {rank}",
        "dashboard.chunks.rank": "Ranking position",
        "dashboard.chunks.content": "Chunk content",
        "dashboard.chunks.expected_yes": "Contains expected context snippet",
        "dashboard.chunks.expected_no": "Does not contain expected context snippet",
        "dashboard.chunks.no_data": "No chunks were retrieved.",

        "playground.title": "RAG Playground",
        "playground.description": (
            "Ask questions and interact with a selected RAG configuration."
        ),
        "playground.no_configuration": (
            "No configuration selected. Open Playground from the Dashboard."
        ),
        "playground.active_config": "Active configuration: {label}",
        "playground.index_info": (
            "This chat uses the existing index created during the benchmark."
        ),
        "playground.retrieval_time": "Retrieval time",
        "playground.generation_time": "Generation time",
        "playground.sources": "Retrieved sources ({count})",
        "playground.no_sources": "No source fragments were retrieved.",
        "playground.source": "Source",
        "playground.source_score": "Relevance score: {score:.4f}",
        "playground.source_metadata": "Source metadata",
        "playground.question_placeholder": "Ask a question...",
        "playground.generating": "Generating an answer...",
        "playground.ask_error": "Could not generate an answer: {error}",

        "dashboard.playground.title": "Use a configuration",
        "playground.open_button": "Open in Playground",
    },

    "pl": {
        "language": "Język",
        "english": "English",
        "polish": "Polski",

        "configurator.title": "Konfigurator eksperymentu",
        "configurator.description": (
            "Przygotuj dokumenty źródłowe i zestaw pytań "
            "do przeprowadzenia benchmarku RAG."
        ),

        "documents.title": "1. Dokumenty źródłowe",
        "documents.upload": "Wybierz dokumenty",
        "documents.help": "Możesz wybrać kilka dokumentów jednocześnie.",
        "documents.count": "Liczba dokumentów: {count}",
        "documents.duplicates": "Pominięto duplikaty:",
        "documents.duplicate_item": (
            "- `{duplicate}` jest identyczny z `{original}`"
        ),

        "testset.title": "2. Zestaw pytań testowych",
        "testset.upload": "Wybierz plik z pytaniami",
        "testset.help": (
            "Wymagane pola: question, ground_truth_answer, "
            "expected_context_snippet."
        ),
        "testset.invalid_type": "Plik JSON musi zawierać listę pytań.",
        "testset.missing_fields": "Brak wymaganych pól: {fields}",
        "testset.empty": "Testset nie zawiera żadnych pytań.",
        "testset.success": "Poprawnie wczytano {count} pytań.",
        "testset.preview": "Podgląd pytań",
        "testset.invalid": "Niepoprawny testset: {error}",

        "summary.title": "3. Podsumowanie zbioru",
        "summary.documents": "Liczba dokumentów",
        "summary.size": "Rozmiar dokumentów",
        "summary.questions": "Liczba pytań",
        "summary.ready": "Zbiór danych jest gotowy do konfiguracji.",
        "summary.waiting": (
            "Wybierz dokumenty oraz poprawny plik testowy, "
            "aby zobaczyć podsumowanie."
        ),

        "dataset.upload_to_backend": "Wyślij zbiór do backendu",
        "dataset.sending": "Wysyłanie zbioru danych...",
        "dataset.uploaded": "Zbiór danych został zapisany w backendzie.",
        "dataset.backend_id": "ID zbioru danych: {dataset_id}",
        "dataset.upload_error": "Nie udało się wysłać zbioru: {error}",

        "documents.duplicate_names": "Nazwy dokumentów muszą być unikalne: {names}",
        "testset.invalid_row": "Wiersz {row} musi być obiektem.",
        "testset.row_missing_fields": "Brak pól w wierszu {row}: {fields}",
        "testset.invalid_value": "Wiersz {row}: pole „{field}” musi zawierać niepusty tekst.",
        "dataset.missing_id": "Odpowiedź backendu nie zawiera identyfikatora zbioru.",
        "variants.title": "4. Warianty RAG",
        "variants.count": "Liczba wariantów",
        "variants.chunking": "Strategia dzielenia dokumentów",
        "variants.fixed_tokens": "Stała liczba tokenów",
        "variants.structural": "Struktura dokumentu",
        "variants.chunk_size_tokens": "Rozmiar fragmentu (tokeny)",
        "variants.chunk_overlap_tokens": "Nakładanie fragmentów (tokeny)",
        "variants.retrieval": "Metoda wyszukiwania",
        "variants.dense": "Wektorowe (Dense)",
        "variants.hybrid": "Hybrydowe (Dense + BM25)",
        "variants.top_k": "Liczba pobieranych fragmentów (k)",
        "variants.reranking": "Włącz reranking",
        "benchmark.requires_dataset": "Wyślij zbiór do backendu, aby uruchomić benchmark.",
        "benchmark.start": "Uruchom benchmark",
        "benchmark.starting": "Uruchamianie benchmarku…",
        "benchmark.missing_id": "Odpowiedź backendu nie zawiera identyfikatora eksperymentu.",
        "benchmark.start_error": "Nie udało się uruchomić benchmarku: {error}",
        "benchmark.progress": "Postęp benchmarku",
        "benchmark.id": "ID eksperymentu: {experiment_id}",
        "benchmark.poll_error": "Nie udało się odświeżyć postępu. Ponawiam automatycznie. {error}",
        "benchmark.pending": "Oczekiwanie w kolejce",
        "benchmark.indexing": "Indeksowanie dokumentów",
        "benchmark.running": "Benchmark w toku",
        "benchmark.completed": "Benchmark ukończony",
        "benchmark.failed": "Benchmark zakończył się błędem",
        "benchmark.counters": "Wariant {config}/{configs}, ukończone pytania {question}/{questions}",

        "dashboard.title": "Dashboard eksperymentu",
        "dashboard.description": "Porównaj konfiguracje RAG i przeanalizuj szczegółowe wyniki.",
        "dashboard.no_experiment": "Nie wybrano eksperymentu. Najpierw uruchom benchmark w Konfiguratorze.",
        "dashboard.loading": "Pobieranie wyników eksperymentu...",
        "dashboard.load_error": "Nie udało się pobrać wyników eksperymentu: {error}",
        "dashboard.empty": "Brak dostępnych wyników dla tego eksperymentu.",
        "dashboard.experiment_summary": "Podsumowanie eksperymentu",
        "dashboard.configurations": "Liczba konfiguracji",
        "dashboard.questions": "Liczba pytań",
        "dashboard.status": "Status",
        "dashboard.completed": "Ukończony",

        "dashboard.macro.title": "1. Porównanie konfiguracji",
        "dashboard.macro.description": "Zbiorcze metryki wszystkich konfiguracji RAG.",
        "dashboard.macro.table": "Porównanie konfiguracji",
        "dashboard.macro.config": "Konfiguracja",
        "dashboard.macro.recall": "Recall@k",
        "dashboard.macro.mrr": "MRR",
        "dashboard.macro.correctness": "Poprawność odpowiedzi",
        "dashboard.macro.faithfulness": "Zgodność z kontekstem",
        "dashboard.macro.retrieval_time": "Średni czas wyszukiwania (ms)",
        "dashboard.macro.total_time": "Średni czas całkowity (s)",
        "dashboard.macro.tokens": "Łączne zużycie tokenów",
        "dashboard.macro.best": "Najlepsze wyniki zostały wyróżnione na zielono.",
        "dashboard.macro.no_data": "Brak zbiorczych wyników.",

        "dashboard.micro.title": "2. Inspekcja pojedynczych pytań",
        "dashboard.micro.description": "Porównaj wygenerowane odpowiedzi i pobrany kontekst dla wybranego pytania.",
        "dashboard.micro.select_question": "Wybierz pytanie do analizy:",
        "dashboard.micro.question": "Treść pytania",
        "dashboard.micro.ground_truth": "Odpowiedź wzorcowa",
        "dashboard.micro.generated_answers": "Wygenerowane odpowiedzi",
        "dashboard.micro.configuration": "Konfiguracja {label}",
        "dashboard.micro.no_results": "Brak wyników dla wybranego pytania.",

        "dashboard.judge.title": "Ocena sędziego LLM",
        "dashboard.judge.correctness": "Poprawność odpowiedzi",
        "dashboard.judge.faithfulness": "Zgodność z kontekstem",
        "dashboard.judge.rationale": "Uzasadnienie oceny",
        "dashboard.judge.no_score": "Brak oceny",
        "dashboard.judge.no_rationale": "Brak uzasadnienia oceny.",

        "dashboard.system.title": "Metryki wydajnościowe",
        "dashboard.system.retrieval_time": "Czas wyszukiwania",
        "dashboard.system.total_time": "Czas całkowity",
        "dashboard.system.tokens": "Zużyte tokeny",

        "dashboard.chunks.title": "Pobrane fragmenty dokumentów",
        "dashboard.chunks.item": "Fragment {rank}",
        "dashboard.chunks.rank": "Pozycja w rankingu",
        "dashboard.chunks.content": "Treść fragmentu",
        "dashboard.chunks.expected_yes": "Zawiera oczekiwany fragment kontekstu",
        "dashboard.chunks.expected_no": "Nie zawiera oczekiwanego fragmentu kontekstu",
        "dashboard.chunks.no_data": "Nie pobrano żadnych fragmentów.",

        "playground.title": "RAG Playground",
        "playground.description": (
            "Zadawaj pytania i korzystaj z wybranej konfiguracji RAG."
        ),
        "playground.no_configuration": (
            "Nie wybrano konfiguracji. Otwórz Playground z poziomu Dashboardu."
        ),
        "playground.active_config": "Aktywna konfiguracja: {label}",
        "playground.index_info": (
            "Czat korzysta z istniejącego indeksu utworzonego podczas benchmarku."
        ),
        "playground.retrieval_time": "Czas wyszukiwania",
        "playground.generation_time": "Czas generacji",
        "playground.sources": "Pobrane źródła ({count})",
        "playground.no_sources": "Nie pobrano żadnych fragmentów źródłowych.",
        "playground.source": "Źródło",
        "playground.source_score": "Wynik trafności: {score:.4f}",
        "playground.source_metadata": "Metadane źródła",
        "playground.question_placeholder": "Zadaj pytanie...",
        "playground.generating": "Generowanie odpowiedzi...",
        "playground.ask_error": "Nie udało się wygenerować odpowiedzi: {error}",

        "dashboard.playground.title": "Przetestuj konfigurację",
        "playground.open_button": "Otwórz w Playground",
    }
}


def t(key, **kwargs):
    """Return a translated UI string."""
    language = st.session_state.get("language", "en")

    translation = TRANSLATIONS[language].get(key, key)

    return translation.format(**kwargs)


def render_language_selector():
    """Display a language selector in the sidebar."""

    languages = {
        "en": "English",
        "pl": "Polski"
    }

    st.sidebar.selectbox(
        t("language"),
        options=list(languages.keys()),
        format_func=lambda language: languages[language],
        key="language"
    )
