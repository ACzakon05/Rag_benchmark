"""Zakladka: RAG Playground (US-5). Wlasciciel: Osoba 6.

Zakres:
  - interaktywny czat podpiety pod indeks wybranej konfiguracji (bez reindeksacji),
  - prezentacja odpowiedzi, czasu wyszukiwania/generacji oraz pobranych zrodel.

Szkielet — bez logiki UI.
"""

import streamlit as st

from lib.api_client import APIClientError, ask_playground
from lib.i18n import t, render_language_selector


# --------------------------------------------------
# LANGUAGE AND PAGE HEADER
# --------------------------------------------------

render_language_selector()

st.header(t("playground.title"))
st.caption(t("playground.description"))


# --------------------------------------------------
# SELECTED CONFIGURATION
# --------------------------------------------------

experiment_id = st.session_state.get("playground_experiment_id")
config_label = st.session_state.get("playground_config_label")

if not experiment_id or not config_label:
    st.info(t("playground.no_configuration"))
    st.stop()

st.success(t("playground.active_config", label=config_label))
st.caption(t("playground.index_info"))


# --------------------------------------------------
# CHAT HISTORY
# --------------------------------------------------

# Osobna historia rozmowy dla każdej konfiguracji.
history_key = f"playground_history_{experiment_id}_{config_label}"

if history_key not in st.session_state:
    st.session_state[history_key] = []


# Wyświetlenie wcześniejszych wiadomości.
for message in st.session_state[history_key]:

    with st.chat_message(message["role"]):
        st.write(message["content"])

        if message["role"] == "assistant":

            retrieval_time = message.get("retrieval_time_ms")
            generation_time = message.get("generation_time_ms")

            metric_col1, metric_col2 = st.columns(2)

            metric_col1.metric(
                t("playground.retrieval_time"),
                f"{retrieval_time:.2f} ms"
                if retrieval_time is not None else "—",
            )

            metric_col2.metric(
                t("playground.generation_time"),
                f"{generation_time:.2f} ms"
                if generation_time is not None else "—",
            )

            # Lista pobranych fragmentów źródłowych.
            chunks = message.get("retrieved_chunks", [])

            with st.expander(
                t("playground.sources", count=len(chunks))
            ):

                if not chunks:
                    st.info(t("playground.no_sources"))

                else:
                    for index, scored_chunk in enumerate(
                        chunks, start=1
                    ):

                        chunk = scored_chunk.get("chunk") or {}
                        rank = scored_chunk.get("rank", index)
                        metadata = chunk.get("metadata") or {}

                        st.markdown(
                            f"**{t('playground.source')} {rank}**"
                        )

                        st.caption(
                            t(
                                "playground.source_score",
                                score=scored_chunk.get("score", 0),
                            )
                        )

                        st.write(chunk.get("text", "—"))

                        if metadata:
                            st.caption(
                                t("playground.source_metadata")
                            )
                            st.json(metadata)

                        st.divider()


# --------------------------------------------------
# ASK A QUESTION
# --------------------------------------------------

question = st.chat_input(
    t("playground.question_placeholder")
)

if question:

    st.session_state[history_key].append({
        "role": "user",
        "content": question,
    })

    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):

        with st.spinner(t("playground.generating")):

            try:
                response = ask_playground(
                    experiment_id=experiment_id,
                    config_label=config_label,
                    question=question,
                )

            except APIClientError as error:

                error_message = t(
                    "playground.ask_error",
                    error=str(error),
                )

                st.error(error_message)

                st.session_state[history_key].append({
                    "role": "assistant",
                    "content": error_message,
                })

            else:

                answer = response.get("answer", "")
                retrieval_time = response.get("retrieval_time_ms")
                generation_time = response.get("generation_time_ms")
                chunks = response.get("retrieved_chunks", [])

                st.write(answer)

                metric_col1, metric_col2 = st.columns(2)

                metric_col1.metric(
                    t("playground.retrieval_time"),
                    f"{retrieval_time:.2f} ms"
                    if retrieval_time is not None else "—",
                )

                metric_col2.metric(
                    t("playground.generation_time"),
                    f"{generation_time:.2f} ms"
                    if generation_time is not None else "—",
                )
                
                with st.expander(
                    t("playground.sources", count=len(chunks))
                ):

                    if not chunks:
                        st.info(t("playground.no_sources"))

                    else:
                        for index, scored_chunk in enumerate(
                            chunks, start=1
                        ):

                            chunk = scored_chunk.get("chunk") or {}
                            rank = scored_chunk.get("rank", index)
                            metadata = chunk.get("metadata") or {}

                            st.markdown(
                                f"**{t('playground.source')} {rank}**"
                            )

                            st.caption(
                                t(
                                    "playground.source_score",
                                    score=scored_chunk.get("score", 0),
                                )
                            )

                            st.write(chunk.get("text", "—"))

                            if metadata:
                                st.caption(
                                    t("playground.source_metadata")
                                )
                                st.json(metadata)

                            st.divider()

                # Zapisanie odpowiedzi wraz z metrykami i źródłami.
                st.session_state[history_key].append({
                    "role": "assistant",
                    "content": answer,
                    "retrieval_time_ms": retrieval_time,
                    "generation_time_ms": generation_time,
                    "retrieved_chunks": chunks,
                })
