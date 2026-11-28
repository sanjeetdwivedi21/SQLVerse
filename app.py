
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

st.set_page_config(
    page_title="SQLVerse",
    page_icon="ðŸ”Ž",
    layout="wide",
)


# --------------------------------------------------
# Header
# --------------------------------------------------

st.title("SQLVerse")
st.caption("Your Data. Your Questions. Instant Insights.")

st.markdown(
    """
    Ask questions about your Olist e-commerce data
    in plain English. SQLVerse will generate SQL,
    execute it safely, and explain the results.
    """
)


# --------------------------------------------------
# Database Status
# --------------------------------------------------

if not DB_PATH.exists():
    st.error("Database file not found: data/olist.sqlite")
    st.stop()

st.success("Olist database connected.")


# --------------------------------------------------
# User Question
# --------------------------------------------------

question = st.text_area(
    "Ask your business question",
    placeholder=(
        "Example: Which are the top 10 product categories "
        "by revenue?"
    ),
    height=100,
)

run_query = st.button(
    "Generate Insights",
    type="primary",
    use_container_width=True,
)


# --------------------------------------------------
# Query Pipeline
# --------------------------------------------------

if run_query:

    if not question.strip():
        st.warning("Please enter a business question.")
        st.stop()

    try:

        # Step 1: Retrieve database schema
        with st.spinner("Retrieving database schema..."):
            schema_context = retrieve_schema_context(DB_PATH)

        # Step 2: Generate SQL using Gemini
        with st.spinner("Generating SQL with Gemini..."):
            generated_sql = generate_sql(
                question,
                schema_context,
            )

        st.subheader("Generated SQL")

        with st.expander("View SQL query", expanded=True):
            st.code(generated_sql, language="sql")

        # Step 3: Validate SQL
        with st.spinner("Validating SQL security..."):
            validation = validate_sql(generated_sql)

        if not validation.valid:
            st.error(
                f"SQL validation failed: {validation.message}"
            )
            st.stop()

        st.success("SQL validation successful.")

        # Step 4: Explain SQL in plain language
        st.subheader("SQL Explanation")

        with st.expander(
            "Understand how this query works",
            expanded=False,
        ):
            sql_explanation = explain_sql(validation.sql)
            st.markdown(sql_explanation)

        # Step 5: Execute read-only SQL
        with st.spinner("Executing read-only query..."):
            results = execute_readonly_query(
                sql=validation.sql,
                db_path=DB_PATH,
                max_rows=1000,
                timeout_seconds=10,
            )

        st.subheader("Query Results")

        if results.empty:
            st.info("No matching records found.")
            st.stop()

        # Step 6: Display result table
        st.dataframe(
            results,
            use_container_width=True,
            hide_index=True,
        )

        st.caption(f"Rows returned: {len(results)}")

        if results.attrs.get("truncated", False):
            st.warning(
                "Results were limited to 1,000 rows."
            )

        # Step 7: Generate automatic chart
        st.subheader("Data Visualization")

        chart = generate_chart(results)

        if chart is not None:
            st.plotly_chart(
                chart,
                use_container_width=True,
            )
        else:
            st.info(
                "No suitable chart could be generated "
                "for these results."
            )

        # Step 8: Generate automatic business insights
        st.subheader("Business Insights")

        insights = generate_insights(results)

        if insights:
            for insight in insights:
                st.markdown(f"- {insight}")
        else:
            st.info(
                "No significant insights available "
                "for these results."
            )

        # Step 9: Generate business explanation
        with st.spinner("Generating business explanation..."):
            answer = generate_answer(
                question=question,
                sql=validation.sql,
                results=results,
            )

        st.subheader("AI Analysis")
        st.markdown(answer)

    except Exception as exc:
        st.error(
            "Something went wrong while processing your question."
        )
        st.caption(str(exc))

