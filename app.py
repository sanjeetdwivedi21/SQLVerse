
from pathlib import Path
import streamlit as st

from agent.schema_retriever import retrieve_schema_context
from agent.sql_generator import generate_sql
from agent.answer_generator import generate_answer

from database.security import validate_sql
from database.executor import execute_readonly_query

from analytics.chart_generator import generate_chart
from analytics.insights import generate_insights
from analytics.query_explainer import explain_sql


# --------------------------------------------------
# Configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent
DB_PATH = PROJECT_ROOT / "data" / "olist.sqlite"

MAX_ROWS = 1000
TIMEOUT_SECONDS = 10

SAMPLE_QUERIES = [
    "What are the top 10 product categories by revenue?",
    "Which sellers have the highest average review score?",
    "What is the monthly order volume over the past year?",
    "Which states have the longest average delivery times?",
]

st.set_page_config(
    page_title="SQLVerse 2.0",
    page_icon="📊",
    layout="wide",
)

# --------------------------------------------------
# Session state
# --------------------------------------------------

if "question_input" not in st.session_state:
    st.session_state.question_input = ""

if "analysis" not in st.session_state:
    st.session_state.analysis = None

if "error" not in st.session_state:
    st.session_state.error = None


# --------------------------------------------------
# Styling
# --------------------------------------------------

st.markdown(
    """
    <style>
    :root {
        --bg: #0B1120;
        --panel: #111827;
        --border: #243247;
        --text: #E5E7EB;
        --muted: #94A3B8;
        --accent: #14B8A6;
    }

    .stApp {
        background: #0B1120;
        color: #E5E7EB;
    }

    [data-testid="stSidebar"] {
        background: #111827;
        border-right: 1px solid #243247;
    }

    [data-testid="stSidebar"] * {
        color: #E5E7EB;
    }

    .block-container {
        max-width: 1280px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3 {
        color: #F8FAFC !important;
        letter-spacing: -0.025em;
    }

    p, li {
        color: #CBD5E1;
    }

    .muted {
        color: #94A3B8;
    }

    .brand {
        font-size: 1.55rem;
        font-weight: 800;
        letter-spacing: -0.04em;
    }

    .brand-accent {
        color: #14B8A6;
    }

    .hero {
        padding: 1.4rem 0 0.5rem 0;
    }

    .hero-subtitle {
        color: #94A3B8;
        font-size: 0.98rem;
    }

    .feature-card {
        background: #111827;
        border: 1px solid #243247;
        border-radius: 16px;
        padding: 1rem;
        min-height: 115px;
    }

    .feature-card:hover {
        border-color: #14B8A6;
    }

    div[data-testid="stMetric"] {
        background: #111827;
        border: 1px solid #243247;
        border-radius: 12px;
        padding: 1rem;
    }

    div[data-testid="stMetricLabel"] {
        color: #94A3B8;
    }

    .stTextArea textarea {
        background: #111827 !important;
        color: #F8FAFC !important;
        border: 1px solid #334155 !important;
        border-radius: 12px !important;
    }

    .stTextArea textarea:focus {
        border-color: #14B8A6 !important;
        box-shadow: 0 0 0 1px #14B8A6 !important;
    }

    .stButton > button {
        border-radius: 10px;
        min-height: 2.6rem;
        border: 1px solid #334155;
        background: #111827;
        color: #E5E7EB;
        transition: 0.2s ease;
    }

    .stButton > button:hover {
        border-color: #14B8A6;
        color: #14B8A6;
    }

    .stButton > button[kind="primary"] {
        background: #0D9488;
        color: white;
        border: 1px solid #0D9488;
    }

    .stButton > button[kind="primary"]:hover {
        background: #14B8A6;
        color: white;
    }

    div[data-testid="stTabs"] button {
        color: #CBD5E1;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: #111827;
        border: 1px solid #243247;
        border-radius: 14px;
    }

    code {
        color: #5EEAD4;
    }

    hr {
        border-color: #243247;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:

    st.markdown(
        '<div class="brand">SQL<span class="brand-accent">Verse</span></div>',
        unsafe_allow_html=True,
    )

    st.caption("AI-powered analytics workspace")

    st.divider()

    st.markdown("### Workspace")

    if DB_PATH.exists():
        st.success("Olist database connected")
    else:
        st.error("Database not found")
        st.caption("Expected: data/olist.sqlite")
        st.stop()

    st.caption("Read-only SQL execution enabled")

    st.divider()

    st.markdown("### Execution limits")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Row limit", f"{MAX_ROWS:,}")

    with col2:
        st.metric("Timeout", f"{TIMEOUT_SECONDS}s")

    st.divider()

    st.markdown("### Try a question")

    for index, query in enumerate(SAMPLE_QUERIES):

        if st.button(
            query,
            key=f"sample_query_{index}",
            use_container_width=True,
        ):
            st.session_state.question_input = query
            st.session_state.analysis = None
            st.session_state.error = None
            st.rerun()

    st.divider()

    if st.button("＋ New analysis", use_container_width=True):

        st.session_state.question_input = ""
        st.session_state.analysis = None
        st.session_state.error = None
        st.rerun()

    st.caption("SQLVerse 2.0 · Phase 1")


# --------------------------------------------------
# Main header
# --------------------------------------------------

st.markdown(
    """
    <div class="hero">
        <h1>Analytics Workspace</h1>
        <p class="hero-subtitle">
            Ask questions in plain English.
            Explore your data with AI-generated SQL,
            charts and business insights.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("")


# --------------------------------------------------
# Welcome cards (when no analysis exists)
# --------------------------------------------------

if st.session_state.analysis is None:

    st.markdown("### Explore your data")

    card1, card2, card3 = st.columns(3)

    with card1:
        st.markdown(
            """
            <div class="feature-card">
                <h4>💬 Ask questions</h4>
                <p class="muted">
                    Convert business questions into SQL automatically.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with card2:
        st.markdown(
            """
            <div class="feature-card">
                <h4>📊 Visualize</h4>
                <p class="muted">
                    Turn query results into interactive charts.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with card3:
        st.markdown(
            """
            <div class="feature-card">
                <h4>💡 Discover insights</h4>
                <p class="muted">
                    Understand patterns in your business data.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("")

    st.markdown("#### Suggested questions")

    suggestion_cols = st.columns(2)

    for index, query in enumerate(SAMPLE_QUERIES):

        with suggestion_cols[index % 2]:

            if st.button(
                query,
                key=f"suggestion_{index}",
                use_container_width=True,
            ):
                st.session_state.question_input = query
                st.session_state.analysis = None
                st.session_state.error = None
                st.rerun()


# --------------------------------------------------
# Question input
# --------------------------------------------------

st.markdown("")

question = st.text_area(
    "Ask SQLVerse",
    key="question_input",
    placeholder=(
        "Ask something about your Olist data... "
        "e.g. Which product categories generate the most revenue?"
    ),
    height=110,
)

run_query = st.button(
    "✨ Run analysis",
    type="primary",
    use_container_width=True,
)


# --------------------------------------------------
# Query pipeline
# --------------------------------------------------

if run_query:

    question = st.session_state.question_input.strip()

    if not question:
        st.warning("Please enter a business question.")
    else:

        st.session_state.analysis = None
        st.session_state.error = None

        try:

            with st.status(
                "Analyzing your question...",
                expanded=True,
            ) as status:

                st.write("Retrieving database schema...")
                schema_context = retrieve_schema_context(DB_PATH)

                st.write("Generating SQL with Gemini...")
                generated_sql = generate_sql(
                    question,
                    schema_context,
                )

                st.write("Validating SQL security...")
                validation = validate_sql(generated_sql)

                if not validation.valid:

                    status.update(
                        label="SQL validation failed",
                        state="error",
                    )

                    st.session_state.error = validation.message
                    st.error(validation.message)
                    st.stop()

                st.write("Executing read-only query...")
                results = execute_readonly_query(
                    sql=validation.sql,
                    db_path=DB_PATH,
                    max_rows=MAX_ROWS,
                    timeout_seconds=TIMEOUT_SECONDS,
                )

                st.write("Generating business insights...")
                insights = generate_insights(results)

                st.write("Generating executive summary...")
                answer = generate_answer(
                    question=question,
                    sql=validation.sql,
                    results=results,
                )

                st.write("Explaining SQL...")
                explanation = explain_sql(validation.sql)

                status.update(
                    label="Analysis complete",
                    state="complete",
                    expanded=False,
                )

            st.session_state.analysis = {
                "question": question,
                "sql": validation.sql,
                "results": results,
                "answer": answer,
                "insights": insights,
                "explanation": explanation,
            }

        except Exception as exc:

            error_text = str(exc).lower()

            temporary_error_keywords = (
                "503",
                "unavailable",
                "high demand",
                "429",
                "rate limit",
                "timed out",
                "timeout",
                "connection reset",
                "connection error",
            )

            if any(
                keyword in error_text
                for keyword in temporary_error_keywords
            ):
                st.session_state.error = (
                    "The AI service is temporarily busy or unavailable. "
                    "Please wait a little and try again."
                )
            else:
                st.session_state.error = (
                    "We couldn't complete your analysis. "
                    "Please try again or rephrase your question."
                )


# --------------------------------------------------
# Errors
# --------------------------------------------------

if st.session_state.error:

    st.error(
        st.session_state.error,
        icon="⚠️",
    )

    st.caption(
        "Your database remains unchanged. "
        "SQLVerse uses read-only query execution."
    )


# --------------------------------------------------
# Results display
# --------------------------------------------------

analysis = st.session_state.analysis

if analysis is not None:

    results = analysis["results"]

    st.divider()

    st.markdown("### Analysis result")

    st.markdown(
        f"**Question:** {analysis['question']}"
    )

    if results.empty:

        st.info(
            "The query executed successfully, "
            "but no matching records were found."
        )

    else:

        # Executive summary
        st.markdown("#### ✨ Executive summary")

        with st.container(border=True):
            st.markdown(analysis["answer"])

        # KPI metrics
        st.markdown("#### Result overview")

        metric1, metric2, metric3 = st.columns(3)

        with metric1:
            st.metric(
                "Rows returned",
                f"{len(results):,}",
            )

        with metric2:
            st.metric(
                "Columns",
                f"{len(results.columns):,}",
            )

        with metric3:
            st.metric(
                "Query status",
                "Successful",
            )

        if results.attrs.get("truncated", False):
            st.warning(
                f"Results were limited to {MAX_ROWS:,} rows."
            )

        # Tabs
        tab_overview, tab_data, tab_sql = st.tabs(
            ["📊 Overview", "📋 Data", "🧠 SQL & Logic"]
        )

        with tab_overview:

            st.markdown("#### Visualization")

            chart = generate_chart(results)

            if chart is not None:
                st.plotly_chart(
                    chart,
                    use_container_width=True,
                )
            else:
                st.info(
                    "No suitable visualization "
                    "could be generated."
                )

            st.markdown("#### Key insights")

            insights = analysis["insights"]

            if insights:

                for insight in insights:
                    st.markdown(f"- {insight}")

            else:
                st.caption("No insights available.")

        with tab_data:

            st.markdown("#### Query results")

            st.caption(
                f"{len(results):,} rows returned"
            )

            st.dataframe(
                results,
                use_container_width=True,
                hide_index=True,
            )

            csv_data = results.to_csv(index=False).encode("utf-8")

            st.download_button(
                "⬇ Download CSV",
                data=csv_data,
                file_name="sqlverse_results.csv",
                mime="text/csv",
            )

        with tab_sql:

            st.markdown("#### Generated SQL")

            st.code(
                analysis["sql"],
                language="sql",
            )

            st.markdown("#### Plain-English explanation")

            st.markdown(analysis["explanation"])


# --------------------------------------------------
# Footer
# --------------------------------------------------

st.divider()

st.caption(
    "SQLVerse 2.0 · AI-powered analytics · "
    "Read-only database access"
)
