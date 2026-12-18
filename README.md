# Execution-Guided Self-Correction for Cross-Domain Text-to-SQL

**Implementation and Empirical Evaluation**  
Junior Tayaye · University of North Texas · M.S. Data Science · DTSC 5525

This project evaluates whether an execution-guided language-model agent can improve natural-language-to-SQL generation across unfamiliar database schemas. It compares a single-generation baseline with execution-error feedback, lightweight semantic checks, and a random re-ask on a paired sample of the Spider 1.0 development set.

## Key findings

| Experimental condition | Accuracy (95% Wilson CI) | SQL validity | Extra successful generations |
|---|---:|---:|---:|
| Baseline | 79% (70.0–85.8%) | 100% | 0 |
| Execution feedback | 79% (70.0–85.8%) | 100% | 0 |
| Heuristic checks | 79% (70.0–85.8%) | 100% | 8 |
| Random re-ask | 77% (67.8–84.2%) | 100% | 55 |

100 completed paired examples across 18 databases; model recorded as `gemini-3.5-flash-lite`. These are **local result-comparison scores**, not official Spider leaderboard scores. Execution-only repair never triggered because every initial query ran successfully. Heuristic corrections produced no gains or losses; random re-ask gained one correct answer but lost three, with exact paired McNemar p = 0.625. The findings illustrate why executable SQL is not necessarily semantically correct.

![Recorded execution-result accuracy and Wilson confidence intervals](figures/accuracy.png)

![Additional intervention call count and mean latency](figures/intervention_cost.png)

The original accuracy figure is preserved. Recreate both graphics with `python -m src.plot_results` after installing Matplotlib.

## Architecture

```mermaid
flowchart TD
    Q[Natural-language question + database schema] --> G[Gemini: common initial SQL]
    G --> E[Bounded read-only SQLite execution]
    E --> B[Baseline: keep initial result]
    E --> X[Execution feedback: repair on error]
    E --> C[Checks: error or lexical heuristic]
    E --> R[Random re-ask]
    B --> V[Local reference-result comparison]
    X --> V
    C --> V
    R --> V
    V --> A[Paired metrics and results]
```

The reference query is used for evaluation only. It is never added to the generation or repair prompt.

## Start here: verify the recorded results offline

Requires Python 3.10+; no Gemini key, dataset, GPU or additional Python packages are needed.

```bash
python -m src.replay
python -m unittest discover -s tests -v
```

The default replay compares every archived summary statistic to `results/summary.csv`. To write a new CSV:

```bash
python -m src.replay --out runs/replayed_summary.csv
```

The SQLite integration test is skipped if the optional live dependency `sqlparse` is not installed. The offline notebook in `notebooks/` describes the same workflow.

## Reproduce the live experiment

1. Install Python 3.13 (the recorded environment used 3.13.18). Use a fresh virtual environment:

   **Windows PowerShell**
   ```powershell
   py -3.13 -m venv .venv
   # Run the virtual environment's Python directly if activation is restricted.
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

   **macOS/Linux**
   ```bash
   python3.13 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

2. Follow [dataset setup](data/README.md) to download Spider 1.0. Keep the files in `data/spider/`.
3. Obtain a Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey). Set the `GEMINI_API_KEY` environment variable locally; in Colab use Secrets. Never hard-code it, commit it, or publish outputs containing it. `.env.example` is a reminder template; the runner reads the process environment, not a dotenv file. See [Google's key instructions](https://ai.google.dev/gemini-api/docs/api-key).
4. Activate your virtual environment (Windows: `.\.venv\Scripts\Activate.ps1`) or substitute the virtual environment's Python path for `python` below. Start with a small smoke experiment and a separate output directory:

   ```bash
   python -m src.run_experiments --data data/spider --out runs/smoke --n 5
   python -m src.analyze_live runs/smoke
   ```

5. Run and analyze the 100-question configuration:

   ```bash
   python -m src.run_experiments --data data/spider --out runs/reproduction --n 100
   python -m src.analyze_live runs/reproduction
   ```

The historical defaults preserve the archived model identifier, seed (42), and temperature (0). If that Gemini model or SDK combination is no longer available, consult [Gemini model documentation](https://ai.google.dev/gemini-api/docs/models), use a compatible SDK/model, pass `--model MODEL_ID`, and use a new output directory. Such a run is a new experiment and must not be represented as exact reproduction of the model outputs. API use can incur costs and rate limits; the original run logged 43 recovered HTTP 429 events. No cost estimate is claimed. Live reruns are not required to validate the archived outcomes.

The runner checkpoints after each completed pair. Resume by repeating the same command with the same configuration and environment; it skips completed examples. Keep raw prediction logs local. A missing reference execution or failed API attempt may leave incomplete pairs; inspect the terminal, logs, and completion count before interpreting a new summary.

## Repository layout

| Path | Purpose |
|---|---|
| `src/run_experiments.py` | Historical paired experiment implementation, adapted for portable paths |
| `src/analyze_live.py` | Analysis of locally generated raw predictions |
| `src/replay.py` | Dependency-free reconstruction and verification of recorded metrics |
| `src/plot_results.py` | Recreate accuracy and intervention-cost graphics from archived outcomes |
| `results/` | Anonymous paired metrics, archived summary, recorded configuration and metadata |
| `figures/` | Original accuracy figure and regenerated accuracy/cost graphics |
| `notebooks/` | Offline portfolio walkthrough with optional live-run guidance |
| `tests/` | Regression tests of results, heuristics, comparison, and SQLite execution |
| `data/README.md` | Source and setup instructions for Spider 1.0 |
| `docs/` | Research interpretation, limitations and publication review |
| `requirements.txt` | Historical exact direct dependencies for live runs |

## Research scope and limitations

See [research summary](docs/research_summary.md) for metric definitions, the experimental protocol, interpretation and limitations. In particular, the 100-example dev-set sample is not a held-out benchmark; random re-ask is not call-budget matched; and the natural execution-repair rate is undefined (zero initially invalid queries). Recorded extra latency is the mean across all paired examples, with zero for examples receiving no extra generation, not per-call latency. Confidence intervals do not account for database clustering.

## Data, attribution and citation

- Yu et al. (2018), *Spider: A Large-Scale Human-Labeled Dataset for Complex and Cross-Domain Semantic Parsing and Text-to-SQL Task*. EMNLP. [Paper](https://aclanthology.org/D18-1425/) · [Dataset](https://yale-lily.github.io/spider).
- Google, [Gemini API](https://ai.google.dev/gemini-api/docs).
- Python [sqlite3](https://docs.python.org/3/library/sqlite3.html), [sqlparse](https://sqlparse.readthedocs.io/), [pandas](https://pandas.pydata.org/), [SciPy](https://scipy.org/), and [Matplotlib](https://matplotlib.org/).

Cite this project using `CITATION.cff`. This portfolio package does not redistribute Spider, personal files, raw query logs, or API credentials. The code license has not yet been selected by the author; see [publication review](docs/publication_review.md) before redistribution.
