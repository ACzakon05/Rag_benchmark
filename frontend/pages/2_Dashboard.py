"""Zakladka: Dashboard wynikow (US-3 + US-4). Wlasciciel: Osoba 2 / Osoba 6.

Zakres:
  - widok makro: tabela porownawcza usrednionych metryk z wyroznieniem najlepszych,
  - widok mikro: inspekcja pojedynczego pytania (odpowiedzi obok siebie, oceny
    sedziego, rozwijane listy pobranych chunkow + flaga trafienia cytatu),
  - przycisk 'Otworz w Playground' przy kazdej konfiguracji.

Szkielet — bez logiki UI.
"""

import pandas as pd
import streamlit as st

from lib.api_client import APIClientError, get_results
from lib.i18n import t, render_language_selector


# --------------------------------------------------
# LANGUAGE
# --------------------------------------------------

render_language_selector()


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.header(t("dashboard.title"))
st.caption(t("dashboard.description"))


# --------------------------------------------------
# LOAD EXPERIMENT RESULTS
# --------------------------------------------------

experiment_id = st.session_state.get("experiment_id")

if not experiment_id:
    st.info(t("dashboard.no_experiment"))
    st.stop()

try:
    with st.spinner(t("dashboard.loading")):
        results = get_results(experiment_id)

except APIClientError as error:
    st.error(t("dashboard.load_error", error=str(error)))
    st.stop()


aggregates = results.get("aggregates", [])
per_question = results.get("per_question", [])

if not aggregates and not per_question:
    st.info(t("dashboard.empty"))
    st.stop()


# --------------------------------------------------
# EXPERIMENT SUMMARY
# --------------------------------------------------

st.subheader(t("dashboard.experiment_summary"))

progress = st.session_state.get("experiment_progress")

col1, col2, col3 = st.columns(3)

col1.metric(
    t("dashboard.configurations"),
    len(aggregates)
)

unique_questions = list(dict.fromkeys(
    result["question"] for result in per_question
))

col2.metric(
    t("dashboard.questions"),
    len(unique_questions)
)

if progress is not None:
    status = progress.get("status")
    if status:
        status_label = t(f"benchmark.{status}")
    else:
        status_label = "—"
else:
    status_label = "—"

col3.metric(
    t("dashboard.status"),
    status_label
)


# --------------------------------------------------
# 1. MACRO VIEW - CONFIGURATION COMPARISON
# --------------------------------------------------

st.divider()

st.subheader(t("dashboard.macro.title"))
st.caption(t("dashboard.macro.description"))

if not aggregates:
    st.warning(t("dashboard.macro.no_data"))

else:
    table_data = []

    for item in aggregates:
        table_data.append({
            t("dashboard.macro.config"): item["config_label"],
            t("dashboard.macro.recall"): item["retrieval"]["recall_at_k"],
            t("dashboard.macro.mrr"): item["retrieval"]["mrr"],
            t("dashboard.macro.correctness"): item["answer_correctness"],
            t("dashboard.macro.faithfulness"): item["faithfulness"],
            t("dashboard.macro.retrieval_time"): item["avg_retrieval_time_ms"],
            t("dashboard.macro.total_time"): item["avg_total_time_s"],
            t("dashboard.macro.tokens"): item["total_tokens"]
        })

    df = pd.DataFrame(table_data)

    higher_is_better = [
        t("dashboard.macro.recall"),
        t("dashboard.macro.mrr"),
        t("dashboard.macro.correctness"),
        t("dashboard.macro.faithfulness")
    ]

    lower_is_better = [
        t("dashboard.macro.retrieval_time"),
        t("dashboard.macro.total_time"),
        t("dashboard.macro.tokens")
    ]

    def highlight_best(column):
        if column.isna().all():
            return [""] * len(column)

        if column.name in higher_is_better:
            best_value = column.max()
        else:
            best_value = column.min()

        styles = []

        for value in column:
            if pd.notna(value) and value == best_value:
                styles.append(
                    "background-color: #40916c; "
                    "color: white; "
                    "font-weight: bold"
                )
            else:
                styles.append("")

        return styles

    styled_df = df.style.apply(
        highlight_best,
        subset=higher_is_better + lower_is_better
    )

    st.caption(t("dashboard.macro.best"))

    st.dataframe(
        styled_df,
        hide_index=True,
        use_container_width=True
    )


    # --------------------------------------------------
    # OPEN CONFIGURATION IN PLAYGROUND
    # --------------------------------------------------

    st.markdown(f"**{t('dashboard.playground.title')}**")

    for index, item in enumerate(aggregates):

        config_label = item["config_label"]

        config_col, button_col = st.columns([4, 1])

        with config_col:
            st.write(config_label)

        with button_col:

            if st.button(
                t("playground.open_button"),
                key=f"open_playground_{index}",
                use_container_width=True,
            ):

                # Przekazanie identyfikatora eksperymentu
                # i wybranej konfiguracji do Playground.
                st.session_state["playground_experiment_id"] = experiment_id
                st.session_state["playground_config_label"] = config_label

                # Przejście do widoku Playground.
                st.switch_page("pages/3_Playground.py")


# --------------------------------------------------
# 2. MICRO VIEW - QUESTION INSPECTION
# --------------------------------------------------

st.divider()

st.subheader(t("dashboard.micro.title"))
st.caption(t("dashboard.micro.description"))

if not per_question:
    st.info(t("dashboard.micro.no_results"))
    st.stop()


# Select a question
selected_question = st.selectbox(
    t("dashboard.micro.select_question"),
    unique_questions
)

selected_results = [
    result for result in per_question
    if result["question"] == selected_question
]

if not selected_results:
    st.info(t("dashboard.micro.no_results"))
    st.stop()


# Question and ground truth
st.markdown(f"**{t('dashboard.micro.question')}**")
st.write(selected_question)

st.markdown(f"**{t('dashboard.micro.ground_truth')}**")
st.info(selected_results[0]["ground_truth_answer"])



# --------------------------------------------------
# GENERATED ANSWERS - CONFIGURATION TABS
# --------------------------------------------------

st.markdown(f"### {t('dashboard.micro.generated_answers')}")

config_labels = [
    result["config_label"] for result in selected_results
]

tabs = st.tabs(config_labels)

for tab, result in zip(tabs, selected_results):

    with tab:

        # Generated answer
        st.markdown(
            f"#### {t('dashboard.micro.configuration', label=result['config_label'])}"
        )


        st.write(result["generated_answer"])

        st.markdown("</div>", unsafe_allow_html=True)

        st.divider()

        # Judge evaluation
        judge = result.get("judge") or {}

        st.markdown(f"**{t('dashboard.judge.title')}**")

        correctness = judge.get("answer_correctness")
        faithfulness = judge.get("faithfulness")

        metric_col1, metric_col2 = st.columns(2)

        metric_col1.metric(
            t("dashboard.judge.correctness"),
            f"{correctness:.3f}" if correctness is not None else "—"
        )

        metric_col2.metric(
            t("dashboard.judge.faithfulness"),
            f"{faithfulness:.3f}" if faithfulness is not None else "—"
        )

        rationale = judge.get("rationale")

        with st.expander(t("dashboard.judge.rationale")):
            if rationale:
                st.write(rationale)
            else:
                st.caption(t("dashboard.judge.no_rationale"))

        st.divider()

        # System performance metrics
        system = result.get("system") or {}

        st.markdown(f"**{t('dashboard.system.title')}**")

        metric_col1, metric_col2, metric_col3 = st.columns(3)

        metric_col1.metric(
            t("dashboard.system.retrieval_time"),
            f"{system['retrieval_time_ms']:.2f} ms"
            if system.get("retrieval_time_ms") is not None
            else "—"
        )

        metric_col2.metric(
            t("dashboard.system.total_time"),
            f"{system['total_time_ms'] / 1000:.2f} s"
            if system.get("total_time_ms") is not None
            else "—"
        )

        metric_col3.metric(
            t("dashboard.system.tokens"),
            system.get("tokens_used", "—")
        )

        st.divider()

        # Retrieved chunks
        with st.expander(t("dashboard.chunks.title")):

            chunks = result.get("retrieved_chunks", [])

            if not chunks:
                st.info(t("dashboard.chunks.no_data"))

            else:
                for chunk_index, scored_chunk in enumerate(chunks, start=1):

                    chunk = scored_chunk.get("chunk") or {}
                    rank = scored_chunk.get("rank", chunk_index)

                    st.markdown(
                        f"**{t('dashboard.chunks.item', rank=rank)}**"
                    )

                    st.caption(
                        f"{t('dashboard.chunks.rank')}: {rank}"
                    )

                    st.write(chunk.get("text", "—"))

                    contains_expected = scored_chunk.get(
                        "contains_expected_snippet"
                    )

                    if contains_expected is True:
                        st.success(t("dashboard.chunks.expected_yes"))

                    elif contains_expected is False:
                        st.warning(t("dashboard.chunks.expected_no"))

                    st.divider()
