"""Gemini API integration for governed Text-to-SQL generation."""

import json
import os
from pathlib import Path
import yaml
from google import genai
from google.genai import types

SEMANTIC_LAYER_PATH = Path(__file__).resolve().parent.parent / "semantic_layer" / "metrics.yaml"


def load_semantic_layer() -> dict:
    """Load the YAML semantic layer definitions."""
    with open(SEMANTIC_LAYER_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def generate_governed_sql(question: str, semantic_layer: dict) -> dict:
    """Generate DuckDB SQL and an explanation grounded in the semantic layer."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set. Add it to your .env file.")

    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    client = genai.Client(api_key=api_key)

    system_instruction = (
        "You are an enterprise AI Analytics SQL assistant. "
        "Generate accurate, read-only DuckDB SQL strictly following the provided semantic layer. "
        "Apply all governance rules (such as excluding cancelled/refunded orders). "
        "Return JSON with keys: sql (string), explanation (string), metrics_used (list of strings)."
    )

    prompt = (
        f"Semantic Layer:\n```yaml\n{yaml.safe_dump(semantic_layer, sort_keys=False)}\n```\n\n"
        f"Business Question: {question}"
    )

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            temperature=0.0,
        ),
    )

    return json.loads(response.text)
