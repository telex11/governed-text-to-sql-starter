# Governed Text-to-SQL Starter (AI Analytics)

A lightweight, production-minded reference implementation showing how to build **trustworthy conversational analytics** using a **YAML semantic layer**, **read-only SQL guardrails**, **DuckDB**, **Streamlit**, and the **Gemini API**.

<!-- > 📺 **Watch the Walkthrough:** [YouTube Video](https://youtube.com/@your-channel) (coming soon) -->
> 📝 **Read the Business & Architecture Deep-Dive:** [Portal Article](https://telex.here/articles/governed-text-to-sql-starter-guide)

---

## Why Raw Text-to-SQL Fails in the Enterprise

Pointing an LLM directly at raw database tables breaks down quickly in real business environments:
1. **Ambiguous KPIs:** *"Net Revenue"* might exclude cancelled orders, refunds, or internal test accounts—the schema alone doesn't tell the LLM that.
2. **Hallucinated Joins & Columns:** Without explicit join paths and metric definitions, LLMs guess.
3. **Zero Auditability or Guardrails:** Business leaders need to see the exact SQL executed and know the system cannot run destructive queries.

This starter solves all three in ~250 lines of clean Python.

---

## Architecture

```mermaid
flowchart LR
    U[Business User Question] --> S[Semantic Layer<br/>metrics.yaml]
    S --> L[Gemini API<br/>Structured JSON Output]
    L --> G[SQL Guardrails<br/>Read-Only Validator]
    G --> D[(DuckDB<br/>Synthetic SaaS Data)]
    D --> R[Verified Table + Chart<br/>+ Auditable SQL]
```

---

## When to Use This Pattern (and When Not To)

**Use this pattern when:**
* You want to demonstrate **governed self-service analytics** to Data, BI, or Executive stakeholders.
* Your organization has well-defined KPIs that must be calculated consistently across teams.
* You need an **auditable SQL trail** for every AI-generated answer.

**Do NOT use this pattern when:**
* Your underlying data model has no agreed-upon metric definitions yet (fix the data modeling first).
* Users need open-ended data science / ML modeling rather than governed BI queries.

---

## Quickstart (Runs Locally in 3 Steps)

### 1. Clone & install dependencies
```bash
git clone https://github.com/telex11/governed-text-to-sql-starter.git
cd governed-text-to-sql-starter
pip install -r requirements.txt
```

### 2. Configure your Gemini API key
```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### 3. Run the Streamlit app
```bash
streamlit run app.py
```

---

## Project Structure

```text
├── app.py                        # Streamlit UI with semantic layer inspector & audit trail
├── semantic_layer/
│   └── metrics.yaml              # Governed metric definitions, joins, and business rules
├── src/
│   ├── db.py                     # DuckDB synthetic SaaS seed data + read-only SQL guardrail
│   └── llm_sql.py                # Gemini API structured SQL generator
├── requirements.txt
└── .env.example
```
