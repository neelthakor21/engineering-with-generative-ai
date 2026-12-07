"""Two prompt strategies for the scientific-conflict detection experiment."""

SYSTEM_PROMPT = """You are assisting with a scientific literature comparison.
Use only the supplied text from Paper A and Paper B. Do not use outside knowledge.
Do not invent claims, results, datasets, methods, quotations, or citations.
If the evidence is insufficient, say so explicitly in the explanation.
Distinguish a genuine disagreement from differences in scope, assumptions,
definitions, datasets, or evaluation conditions.
Return only a JSON object with exactly these string fields:
- conflicting_claim
- conflict_type
- explanation
The conflict_type must be one of:
contradictory_empirical_conclusions, methodological_disagreement,
replication_failure, definition_scope_mismatch, effect_size_disagreement,
outdated_information, other.
"""

STRATEGY_1_PROMPT = """Compare the two papers and identify their main scientific conflict.

Read Paper A and Paper B. In the JSON response:
1. State the central claim on which their conclusions differ.
2. Select the most appropriate conflict_type from the allowed categories.
3. Explain briefly how the papers differ, using only evidence in the supplied text.
If the papers do not directly contradict each other, explain the qualification
rather than forcing a contradiction.

PAPER A
========
{paper_a}

PAPER B
========
{paper_b}
"""

STRATEGY_2_PROMPT = """Perform a structured, evidence-led comparison before writing the final answer.

Internally follow these steps:
1. Identify the research question addressed by both papers.
2. Extract Paper A's central conclusion and the evidence it reports.
3. Extract Paper B's central conclusion and the evidence it reports.
4. Compare the conclusions, methods, assumptions, datasets, and evaluation settings.
5. Decide whether the difference is a direct contradiction or a disagreement
   caused by methodology, scope, definitions, replication, effect size, or timing.
6. Do not treat different results as contradictory unless the papers address
   sufficiently comparable claims or conditions.
7. Write a concise explanation that accurately qualifies any limitations.

Return only the required JSON object. Do not include your private step-by-step
reasoning; provide only the final claim, category, and concise evidence-based
explanation.

PAPER A
========
{paper_a}

PAPER B
========
{paper_b}
"""


def build_messages(strategy: str, paper_a: str, paper_b: str) -> list[dict[str, str]]:
    if strategy == "strategy_1":
        user_prompt = STRATEGY_1_PROMPT.format(paper_a=paper_a, paper_b=paper_b)
    elif strategy == "strategy_2":
        user_prompt = STRATEGY_2_PROMPT.format(paper_a=paper_a, paper_b=paper_b)
    else:
        raise ValueError(f"Unknown strategy: {strategy}")

    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]
