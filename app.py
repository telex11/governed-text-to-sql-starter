"""Streamlit UI for the Governed Text-to-SQL Starter."""

import streamlit as st
from dotenv import load_dotenv

from src.db import get_connection, run_query
from src.llm_sql import generate_governed_sql, load_semantic_layer

load_dotenv()

st.set_page_config(page_title="Governed Text-to-SQL Starter", page_icon="📊", layout="wide")

st.title("📊 Governed Text-to-SQL Starter")
st.caption("Semantic Layer + Read-Only SQL Guardrails + DuckDB + Gemini API")

semantic_layer = load_semantic_layer()
conn = get_connection()

with st.sidebar:
    st.header("🛡️ Active Semantic Layer")
    st.markdown("Approved metrics & governance rules sent to the LLM:")
    for metric_name, details in semantic_layer.get("metrics", {}).items():
        with st.expander(f"Metric: `{metric_name}`"):
            st.write(details.get("description", ""))
            st.code(details.get("sql_expression", ""), language="sql")
            st.caption(f"Rule: {details.get('governance_rule', '')}")

sample_questions = [
    "What is our Net Order Revenue by region?",
    "Show Active MRR and customer count by plan tier.",
    "Which subscription tier has the highest churn rate?",
    "What is our Average Order Value by industry?",
]

st.subheader("Ask a business question")
cols = st.columns(len(sample_questions))
selected_sample = None
for idx, q in enumerate(sample_questions):
    if cols[idx].button(q, use_container_width=True):
        selected_sample = q

question = st.text_input(
    "Or type your own question:",
    value=selected_sample or "",
    placeholder="e.g., What is our Active MRR by region?",
)

if question:
    with st.spinner("Generating governed SQL and querying DuckDB..."):
        try:
            result = generate_governed_sql(question, semantic_layer)
            sql = result["sql"]
            explanation = result.get("explanation", "")
            metrics_used = result.get("metrics_used", [])

            df = run_query(conn, sql)

            st.success("Query executed safely.")
            if metrics_used:
                st.markdown(f"**Governed Metrics Applied:** {', '.join(f'`{m}`' for m in metrics_used)}")
            if explanation:
                st.write(explanation)

            col_table, col_chart = st.columns([1, 1])
            with col_table:
                st.subheader("Query Results")
                st.dataframe(df, use_container_width=True)

            with col_chart:
                st.subheader("Quick Visualization")
                numeric_cols = df.select_dtypes(include="number").columns.tolist()
                non_numeric_cols = df.select_dtypes(exclude="number").columns.tolist()
                if numeric_cols and non_numeric_cols and len(df) > 1:
                    st.bar_chart(df.set_index(non_numeric_cols[0])[numeric_cols[0]])
                else:
                    st.info("Chart appears when results contain multiple rows with a category and numeric column.")

            with st.expander("🔍 Audit Trail: Generated DuckDB SQL", expanded=True):
                st.code(sql, language="sql")

        except Exception as exc:
            st.error(f"Error: {exc}")
