from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path
from typing import Any

import requests
from pypdf import PdfReader

from prompts import build_messages

ROOT = Path(__file__).resolve().parent
PAPERS_DIR = ROOT / "data" / "papers"
OUTPUT_DIR = ROOT / "outputs"
MODEL = "qwen3:4b"
OLLAMA_URL = "http://localhost:11434/api/chat"

# Keep a single fixed context setting for all six experiments.
NUM_CTX = 32768
TEMPERATURE = 0.0
MAX_PAPER_CHARS = 30000  # per paper; same extracted text reused by both strategies
REQUEST_TIMEOUT = 900

PAIRS = {
    "pair_1": {
        "paper_a": "pair1_paper_a.pdf",
        "paper_b": "pair1_paper_b.pdf",
    },
    "pair_2": {
        "paper_a": "pair2_paper_a.pdf",
        "paper_b": "pair2_paper_b.pdf",
    },
    "pair_3": {
        "paper_a": "pair3_paper_a.pdf",
        "paper_b": "pair3_paper_b.pdf",
    },
}

REQUIRED_KEYS = {"conflicting_claim", "conflict_type", "explanation"}
ALLOWED_CONFLICT_TYPES = {
    "contradictory_empirical_conclusions",
    "methodological_disagreement",
    "replication_failure",
    "definition_scope_mismatch",
    "effect_size_disagreement",
    "outdated_information",
    "other",
}


def extract_pdf_text(pdf_path: Path) -> str:
    """Extract text from every page of a PDF, preserving page boundaries."""
    if not pdf_path.exists():
        raise FileNotFoundError(
            f"Missing paper PDF: {pdf_path}\n"
            "Place the six PDFs in data/papers/ and use the filenames "
            "shown in README/setup instructions."
        )

    reader = PdfReader(str(pdf_path))
    pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""
        if page_text.strip():
            pages.append(f"\n[PDF page {page_number}]\n{page_text}")
    text = "\n".join(pages).strip()

    if len(text) < 1000:
        raise ValueError(
            f"Very little text extracted from {pdf_path.name}. "
            "The PDF may be scanned; OCR it to a searchable PDF first."
        )

    # Deterministic truncation: both strategies receive exactly this same text.
    if len(text) > MAX_PAPER_CHARS:
        text = text[:MAX_PAPER_CHARS] + "\n[TEXT TRUNCATED AT FIXED CHARACTER LIMIT]"
    return text


def load_pair_text(pair_id: str, filenames: dict[str, str]) -> tuple[str, str]:
    paper_a = extract_pdf_text(PAPERS_DIR / filenames["paper_a"])
    paper_b = extract_pdf_text(PAPERS_DIR / filenames["paper_b"])
    return paper_a, paper_b


def call_ollama(messages: list[dict[str, str]]) -> dict[str, Any]:
    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": False,
        "format": "json",
        "options": {
            "temperature": TEMPERATURE,
            "num_ctx": NUM_CTX,
        },
        "think": False,
    }
    response = requests.post(OLLAMA_URL, json=payload, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    body = response.json()
    content = body.get("message", {}).get("content", "")
    if not content:
        raise ValueError(f"Ollama returned no message content: {body}")
    return {"content": content, "raw_response": body}


def parse_json_object(content: str) -> dict[str, Any]:
    """Parse JSON, with a conservative fallback if the model adds surrounding text."""
    try:
        parsed = json.loads(content)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", content, flags=re.DOTALL)
        if not match:
            raise ValueError(f"Model response was not valid JSON:\n{content}")
        parsed = json.loads(match.group(0))

    if not isinstance(parsed, dict):
        raise ValueError("Model output must be a JSON object.")

    missing = REQUIRED_KEYS - set(parsed)
    if missing:
        raise ValueError(f"Model output is missing required keys: {sorted(missing)}")

    for key in REQUIRED_KEYS:
        if not isinstance(parsed[key], str) or not parsed[key].strip():
            raise ValueError(f"'{key}' must be a non-empty string.")

    # Keep model's original category but flag unexpected values for review.
    parsed["_conflict_type_in_allowed_set"] = (
        parsed["conflict_type"].strip().lower() in ALLOWED_CONFLICT_TYPES
    )
    return parsed


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Check the local Ollama service and model before starting.
    try:
        tags = requests.get("http://localhost:11434/api/tags", timeout=10)
        tags.raise_for_status()
        installed_models = [m.get("name", "") for m in tags.json().get("models", [])]
        if not any(name == MODEL or name.startswith(MODEL + ":") for name in installed_models):
            raise RuntimeError(
                f"{MODEL} is not listed by Ollama. Run: ollama pull {MODEL}"
            )
    except requests.RequestException as exc:
        raise RuntimeError(
            "Cannot reach Ollama at localhost:11434. Start Ollama and try again."
        ) from exc

    total = len(PAIRS) * 2
    completed = 0

    for pair_id, filenames in PAIRS.items():
        print(f"\n=== Preparing {pair_id} ===")
        paper_a, paper_b = load_pair_text(pair_id, filenames)
        print(
            f"Extracted Paper A: {len(paper_a):,} characters; "
            f"Paper B: {len(paper_b):,} characters"
        )

        # Both strategies receive the exact same paper strings.
        for strategy in ("strategy_1", "strategy_2"):
            completed += 1
            print(f"[{completed}/{total}] Running {pair_id} / {strategy} ...")
            messages = build_messages(strategy, paper_a, paper_b)
            result = call_ollama(messages)
            parsed = parse_json_object(result["content"])

            output = {
                "pair_id": pair_id,
                "strategy": strategy,
                "model": MODEL,
                "temperature": TEMPERATURE,
                "num_ctx": NUM_CTX,
                "input_truncation_chars_per_paper": MAX_PAPER_CHARS,
                "paper_a_file": filenames["paper_a"],
                "paper_b_file": filenames["paper_b"],
                "input_characters": {
                    "paper_a": len(paper_a),
                    "paper_b": len(paper_b),
                },
                "result": {
                    "conflicting_claim": parsed["conflicting_claim"],
                    "conflict_type": parsed["conflict_type"],
                    "explanation": parsed["explanation"],
                },
                "validation": {
                    "valid_json": True,
                    "required_fields_present": True,
                    "conflict_type_in_allowed_set": parsed["_conflict_type_in_allowed_set"],
                },
                "ollama_metrics": {
                    "total_duration_ns": result["raw_response"].get("total_duration"),
                    "prompt_eval_count": result["raw_response"].get("prompt_eval_count"),
                    "eval_count": result["raw_response"].get("eval_count"),
                },
            }

            output_path = OUTPUT_DIR / f"{pair_id}_{strategy}.json"
            output_path.write_text(
                json.dumps(output, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            print(f"Saved: {output_path.relative_to(ROOT)}")

    print("\nAll six experiments finished.")
    print("Review outputs before using them in the evaluation; do not edit model answers silently.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nERROR: {exc}", file=sys.stderr)
        sys.exit(1)
