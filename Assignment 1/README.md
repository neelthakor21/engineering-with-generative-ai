<<<<<<< HEAD
# Detecting Scientific Conflicts with Prompting

**Course:** Engineering with Generative AI  
**Assignment:** Assignment 1 — Detecting Scientific Conflicts with Prompting  
**Semester:** Winter Semester 2026/27  
**Author:** Neel Thakor  
**Matriculation number:** 434360  
**GitHub repository:** https://github.com/neelthakor21/engineering-with-generative-ai

## 1. Project overview

This project investigates whether a locally hosted large language model (LLM) can identify and explain disagreements between pairs of scientific papers.

Three pairs of papers from different research areas are compared:

1. **Explainability in NLP:** *Attention is not Explanation* (Jain & Wallace, 2019) and *Attention is not not Explanation* (Wiegreffe & Pinter, 2019).
2. **Language-model scaling:** *Scaling Laws for Neural Language Models* (Kaplan et al., 2020) and *Training Compute-Optimal Large Language Models* (Hoffmann et al., 2022).
3. **Usable security:** *Stronger Password Authentication Using Browser Extensions* (Ross et al., 2005) and *A Usability Study and Critique of Two Password Managers* (Chiasson et al., 2006).

For each pair, two prompting strategies are evaluated:

- **Zero-shot/direct comparison:** asks the model to compare the two papers and explain the disagreement.
- **Structured comparison:** guides the model through an evidence-first comparison before asking it to classify and explain the relationship.

This results in six experiments. The model outputs are stored as JSON and evaluated against manually prepared gold labels.

## 2. Research questions

The project addresses the following questions:

- Can a small local LLM identify the central disagreement between two scientific papers?
- Does structured prompting improve conflict identification and explanation compared with direct zero-shot prompting?
- How accurately does the model classify the type of conflict and attribute claims to the correct paper?
- What are the limitations of relying on abstracts or selected portions of full papers?

## 3. Model and experiment configuration

| Setting | Value |
|---|---|
| Model | `qwen3:4b` |
| Runtime | Ollama |
| Temperature | `0.0` |
| Context size | `32768` tokens |
| Prompt strategies | Zero-shot/direct and structured comparison |
| Number of paper pairs | 3 |
| Number of experiments | 6 |
| Output format | JSON |

The experiment runner uses Python to extract text from the PDF papers and sends the selected text to the local Ollama API. Each result records the model response and run metadata.

> **Input provenance:** The six JSON outputs currently included in this repository record `input_truncation_chars_per_paper = 30000`. The evaluation and report are based on those uploaded outputs. Do not describe this run as section-prioritized extraction unless the JSON metadata from the actual run confirms that extraction method.

## 4. Repository structure

The intended repository layout is:

```text
engineering-with-generative-ai/
│
├── data/
│   ├── README.txt
│   └── paper_pairs.json
│
├── gold_labels/
│   ├── wei-schaeffer-pair1.json
│   ├── kosinski-ullman-pair2.json
│   └── madaan-huang-pair3.json
│
├── outputs/
│   ├── README.md
│   ├── evaluation_results.csv
│   ├── evaluation_template.csv
│   ├── pair1_zero_shot.json
│   ├── pair1_structured_comparison.json
│   ├── pair2_zero_shot.json
│   ├── pair2_structured_comparison.json
│   ├── pair3_zero_shot.json
│   └── pair3_structured_comparison.json
│
├── papers/
│   ├── README.md
│   ├── pair1_paper_a.pdf
│   ├── pair1_paper_b.pdf
│   ├── pair2_paper_a.pdf
│   ├── pair2_paper_b.pdf
│   ├── pair3_paper_a.pdf
│   └── pair3_paper_b.pdf
│
├── src/
│   ├── run_experiments.py
│   └── prompts.py
│
├── report.docx
├── report.md
├── report.pdf
├── requirements.txt
├── .gitignore
└── README.md
```

The six PDFs are expected in `papers/`. Keep the filenames consistent with the experiment runner. The `prompts.py` module must be in the same `src/` directory as `run_experiments.py`, because the runner imports `build_messages` from that module.

## 5. Requirements

- Windows, macOS, or Linux
- Python 3.10 or newer
- Git
- [Ollama](https://ollama.com/)
- The `qwen3:4b` model downloaded in Ollama
- The six research-paper PDFs included in `papers/`

## 6. Setup

### 6.1 Install and start Ollama

Install Ollama from [https://ollama.com/](https://ollama.com/).

Download the model:

```bash
ollama pull qwen3:4b
```

Check that the model is available:

```bash
ollama list
```

Ollama should be running locally and exposing its API at:

```text
http://localhost:11434
```

### 6.2 Create a Python environment

Open a terminal in the repository root (the directory containing this `README.md`).

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run the commands below for the current terminal session and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 7. Running the experiments

Run the experiment script from the repository root:

```bash
python src/run_experiments.py
```

The runner is expected to:

1. Load the six PDFs.
2. Extract text from each paper.
3. Run both prompting strategies for each of the three pairs using the local Ollama model.
4. Validate that the model response contains the required JSON fields.
5. Save six experiment JSON files in `outputs/`.

Expected output files:

```text
outputs/
├── pair1_zero_shot.json
├── pair1_structured_comparison.json
├── pair2_zero_shot.json
├── pair2_structured_comparison.json
├── pair3_zero_shot.json
└── pair3_structured_comparison.json
```

**Important path check before running:** the runner must resolve the repository root as the parent directory of `src/`, use `papers/` for the PDF directory, and use the root-level `outputs/` directory. In `src/run_experiments.py`, these paths should be configured consistently, for example:

```python
ROOT = Path(__file__).resolve().parent.parent
PAPERS_DIR = ROOT / "papers"
OUTPUT_DIR = ROOT / "outputs"
```

If your script currently uses `Path(__file__).resolve().parent` as `ROOT` or points to `data/papers/`, update those path definitions before running it with the repository layout shown above. The `prompts.py` file must also be present in `src/`.

## 8. Evaluation

The model outputs are compared with the corresponding gold-label JSON files. The evaluation considers:

- **Conflict-type accuracy:** whether the predicted conflict category exactly matches the gold label.
- **Conflicting-claim assessment:** whether the model identifies the substantive disagreement between the papers.
- **Explanation quality:** a manual score from 1 (poor) to 5 (strong), considering correctness, evidence use, paper attribution, and clarity.

The evaluation results are stored in:

```text
outputs/evaluation_results.csv
```

The evaluation is a human-reviewed assessment of a small set of six experiments; it should not be interpreted as a general benchmark of LLM performance.

## 9. Gold-label data

The `gold_labels/` directory contains one JSON reference record for each paper pair. Each record describes the two papers, the central conflicting claim, the conflict category, evidence from both papers, and an explanation of the disagreement.

The gold labels are reference annotations used for evaluation. They should not be modified merely to make them agree with the model's predictions.

## 10. Reproducibility and limitations

- Use the same model, temperature, context setting, paper inputs, and prompts when reproducing a run.
- Keep the two prompting strategies' paper inputs identical within each pair.
- The extraction method is an automated text-selection step; it may omit relevant material, especially when PDF headings are unusual or the paper layout is difficult to parse.
- A generated explanation can sound plausible while misattributing a claim. Always verify important statements against the source papers.
- Abstract-only analysis may miss methodological details, operational definitions, evaluation conditions, and limitations. This project did not include a separate abstract-only experiment.
- Local inference requires sufficient memory and may take several minutes per experiment, depending on the machine.

## 11. AI-use acknowledgement

ChatGPT was used to refine search terms, compare candidate pairs, help prepare draft gold-label records, formulate the prompts, develop and debug the Python script, and edit the report. All six experiments were run locally using Ollama and Qwen3:4b. ChatGPT also provided a second-pass assessment of claim correctness and explanation scores against the gold labels; the resulting judgements were reviewed and documented in `outputs/evaluation_results.csv`. AI-generated interpretations were treated as provisional and checked against the selected papers rather than accepted as authoritative.

## 12. References

- Jain, S. & Wallace, B. C. (2019). *Attention is not Explanation.* NAACL-HLT. https://doi.org/10.18653/v1/N19-1357
- Wiegreffe, S. & Pinter, Y. (2019). *Attention is not not Explanation.* EMNLP-IJCNLP. https://doi.org/10.18653/v1/D19-1002
- Kaplan, J. et al. (2020). *Scaling Laws for Neural Language Models.* arXiv:2001.08361.
- Hoffmann, J. et al. (2022). *Training Compute-Optimal Large Language Models.* arXiv:2203.15556.
- Ross, B. et al. (2005). *Stronger Password Authentication Using Browser Extensions.* USENIX Security.
- Chiasson, S., van Oorschot, P. C. & Biddle, R. (2006). *A Usability Study and Critique of Two Password Managers.* USENIX Security.
=======
# engineering-with-generative-ai
Assignment submissions for the course Engineering with Generative AI
>>>>>>> 05ecba10ed7d5b7ee384920e9c5c115e58330807
