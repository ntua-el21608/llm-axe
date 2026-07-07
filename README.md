# Energy Renovation Financing Data Extraction Thesis

This repository contains the code, selected generated outputs, and execution notes for a diploma thesis on automatic extraction and standardization of data for Greek energy-renovation financing programmes using local large language models.

The project started from the `llm-axe` toolkit and extends it with a domain-specific pipeline for source collection, HTML/PDF text preparation, JSON extraction, relevance classification, quality validation, evaluation reports, and a small web application for human review and user-facing Q&A.

## Main Workflow

1. A candidate URL is provided by the administrator or selected from known relevant sources.
2. The page content is scraped and cleaned into a source text snapshot.
3. A fast local LLM pre-screen checks whether the source is likely to be relevant.
4. The relevant source text is converted into a common JSON schema.
5. The extracted record is classified into the target domain categories.
6. Validators check completeness, source evidence, Q&A consistency, and repeatability.
7. The web application exposes only records that have been reviewed and marked as approved.

The core principle is that the LLM does not act as an independent source of truth. Each generated record keeps a connection to the source URL and can be checked by a human reviewer.

## Repository Structure

- `llm_axe/`: core Python modules for scraping, extraction, classification, local Ollama calls, and Q&A prompting.
- `llm_axe/va3_scraper_to_template.py`: URL scraping, source text cleaning, and first JSON extraction against the common template.
- `llm_axe/va4_product_discoverer.py`: URL processing, relevance pre-screening, deterministic guards, classification, and optional Q&A.
- `webapp/`: FastAPI backend and static frontend for admin review, approved programme browsing, and JSON-backed Q&A.
- `evaluation/`: validators and metric scripts for JSON completeness, HTML/source evidence, Q&A consistency, repeatability, semantic scoring, and plot generation.
- `output/va3_scraper_to_template/`: selected source text snapshots and extracted JSON files from the VA3 extraction stage.
- `output/va4_product_discoverer/`: selected VA4 classification JSON files with relevance decisions and metadata.
- `output/evaluation/qa_full_runs/merged_smoke_hybrid_20260618T042622636963Z/`: final merged programme-level snapshot used by the application/evaluation flow.
- `output/evaluation/qa_full_runs/full_eval_20260618/`: final thesis evaluation run, including reports, Q&A outputs, manifests, and plots.

Local virtual environments, model downloads, temporary files, full run logs, and the LaTeX thesis source are intentionally not part of the clean repository snapshot.

## JSON Data Contract

The common programme record is based on `TEMPLATE_DEFAULT` in `llm_axe/va3_scraper_to_template.py`. It includes fields such as:

- identity and source fields: `id`, `source_url`, `source_urls`, `programme_name`;
- description and eligibility fields: `description`, `programme_objective`, `eligible_parties`, `eligibility_criteria`, `property_requirements`;
- financial fields: `minimum_funding_amount`, `maximum_funding_amount`, `funding_type`, `interest_rate`, `funding_coverage`, `total_budget`, `funding_sources`;
- timing and intervention fields: `application_start_date`, `application_end_date`, `completion_deadline`, `eligible_interventions`, `energy_performance_targets`;
- review/application fields: `application_process`, `post_completion_obligations`, `managing_body`, `contact_info`, `additional_details`;
- web application metadata: `review_status`, `admin_notes`, `scraped_at`, `updated_at`.

Empty fields are intentionally preserved when the source does not provide enough information. The pipeline should not infer financial terms that are not present in the source text.

## Local Setup

Install Python dependencies in a virtual environment:

```bash
python -m venv .env
.env\Scripts\activate
pip install -r requirements.txt
```

Install and run Ollama:

```bash
ollama --version
ollama pull llama3.2:latest
ollama pull llama3.1:8b-instruct-q4_K_M
```

The final pipeline uses `llama3.2:latest` mainly for fast pre-screening and JSON extraction, and `llama3.1:8b-instruct-q4_K_M` for classification and JSON-backed Q&A. Other local models were explored during development but are not required for the final flow.

## Run URL Processing

Run VA4 for a single URL:

```bash
python llm_axe/va4_product_discoverer.py --url "https://example.gr/program"
```

The run writes source snapshots and JSON outputs under `output/va3_scraper_to_template/` and `output/va4_product_discoverer/`.

New runs may create additional files under `output/` and local logs. These generated files can be kept locally for debugging; only selected final artifacts are intended to be committed.

## Run the Web Application

From the repository root:

```bash
uvicorn webapp.backend.main:app --host 127.0.0.1 --port 8000
```

Open:

```text
http://127.0.0.1:8000
```

The application has two functional flows:

- Admin flow: submit URLs, inspect generated JSON, edit fields, and set `review_status`.
- User flow: browse approved records and ask questions that are answered from the selected programme JSON.

The current web app is a thesis prototype. Admin/user separation is implemented as a functional UI and data-flow separation, not as production authentication or authorization.

## Evaluation

The main evaluation run used in the thesis is:

```text
output/evaluation/qa_full_runs/full_eval_20260618
```

Important artifacts include:

- `target_manifest.json`;
- `program_run_summary.json`;
- `json_completeness_report.json`;
- `html_json_report.json`;
- `qa_consistency_report.json`;
- `qa_repeatability_report.json`;
- `qa_semantic_report.json`;
- `qa_all15_answers.json`;
- `qa_repeat_q1_11_x5_answers.json`;
- `evaluation_report.html`;
- generated plots under `plots_el/`.

The merged programme-level snapshot used alongside the final evaluation is:

```text
output/evaluation/qa_full_runs/merged_smoke_hybrid_20260618T042622636963Z
```

Example command for generating plots:

```bash
python evaluation/metrics_visualizer.py ^
  --qa-consistency-report output/evaluation/qa_full_runs/full_eval_20260618/qa_consistency_report.json ^
  --qa-semantic-report output/evaluation/qa_full_runs/full_eval_20260618/qa_semantic_report.json ^
  --qa-repeatability-report output/evaluation/qa_full_runs/full_eval_20260618/qa_repeatability_report.json ^
  --html-report output/evaluation/qa_full_runs/full_eval_20260618/html_json_report.json ^
  --output-dir output/evaluation/qa_full_runs/full_eval_20260618/plots_el ^
  --dpi 200 ^
  --top-n 12
```

## Thesis Context

This repository is the implementation repository referenced by the thesis. The LaTeX manuscript itself is maintained separately from the clean code repository. Chapter 4 of the thesis describes the modules, generated files, merged snapshots, backend integration, and evaluation artifacts included here.

## Notes

This repository is intended for academic documentation and reproducibility of the diploma thesis prototype. The extracted programme information is not official financial, legal, or technical advice. Final eligibility, deadlines, and financing terms must always be confirmed through the responsible official source.
