# Enterprise Lakehouse & GenAI Data Platform

A portfolio-grade reference project demonstrating an enterprise data engineering lifecycle: REST ingestion, raw/bronze storage, data contracts, quarantine, PySpark medallion transformations, Delta Lake CDC patterns, monitoring, CI/CD and a RAG/vector-search integration pattern.

> **Important:** This is a learning/portfolio implementation, not a production-certified platform. The local API ingestion and quality checks are executable. The Spark/Delta and Databricks Vector Search examples require a compatible Spark/Databricks environment and workspace resources.

## Architecture

```mermaid
flowchart TD
    A[REST API / Files / Kafka / Databases] --> B[Python API ingestion / ADF / Auto Loader]
    B --> C[ADLS Gen2 / Bronze Delta]
    C --> D[PySpark cleansing + data contracts]
    D --> E[Silver Delta + quarantine]
    E --> F[Gold aggregates / serving]
    E --> G[Document chunks + embeddings]
    G --> H[Databricks Vector Search]
    H --> I[LLM endpoint / RAG application]
    F --> J[BI / Analytics]
    K[Azure DevOps CI/CD] --> B
    K --> D
    L[Logs / metrics / alerts / SLA] --- B
    L --- D
    L --- H
```

## Repository structure

```text
enterprise-lakehouse-genai/
├── src/enterprise_platform/
│   ├── ingestion/          # REST client, raw JSONL writer
│   ├── transformations/    # PySpark + Delta medallion functions
│   ├── quality/            # Data contract and quarantine rules
│   ├── monitoring/         # Pipeline execution metrics
│   ├── genai/              # Chunking, vector similarity, retrieval helpers
│   ├── config.py
│   └── run_pipeline.py
├── databricks/             # Databricks job, CDC MERGE, Vector Search example
├── config/                 # Pipeline configuration
├── data/sample/            # Small synthetic sample input
├── tests/                  # Unit tests
├── azure-pipelines/        # Azure DevOps CI pipeline
└── .github/workflows/      # GitHub Actions CI
```

## 1. Run locally: REST ingestion + validation + metrics

Requirements: Python 3.10 or 3.11 and internet access to JSONPlaceholder.

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e '.[dev]'
cp .env.example .env
python -m enterprise_platform.run_pipeline
```

The run fetches demo posts from `https://jsonplaceholder.typicode.com/posts`, writes timestamped JSONL files under `data/bronze`, separates valid/rejected records under `data/quality`, and appends execution metrics to `data/monitoring/pipeline_metrics.jsonl`.

## 2. Run tests

```bash
pytest -q
ruff check src tests
```

## 3. Run PySpark + Delta transformations

The Spark transformations are in `src/enterprise_platform/transformations/spark_pipeline.py`. Run them in a compatible local Spark/Delta setup or a Databricks cluster. For Databricks:

1. Create a Unity Catalog catalog/schema and Volumes for bronze, silver and gold.
2. Install the project wheel or add the `src` package to the cluster.
3. Upload `databricks/medallion_job.py` and update the three Volume paths.
4. Run the job and inspect row counts and Delta table history.
5. Use `databricks/merge_cdc_example.py` as the CDC upsert pattern; adapt the key and change ordering to your source contract.

## 4. Databricks Vector Search / RAG

`src/enterprise_platform/genai/rag.py` provides deterministic chunking and vector ranking helpers that can be unit-tested locally. `databricks/rag_indexing_example.py` shows the workspace-side similarity-search call.

To complete the workspace implementation:

1. Parse source documents and persist chunks in a Delta table with stable `chunk_id`, `document_id`, `domain`, `source_uri` and `chunk_text` columns.
2. Generate embeddings with an approved embedding model endpoint.
3. Create a Vector Search endpoint and a Delta Sync index; select the embedding source column or configure managed embeddings.
4. Add metadata filters (e.g. domain, access scope) and evaluate Top-K retrieval.
5. Pass retrieved context to an approved LLM serving endpoint and return cited source metadata.
6. Evaluate retrieval precision/recall, answer faithfulness, latency and token usage.

Do not expose secrets in notebooks. Use Databricks secret scopes, service principals or workload identity.

## 5. CI/CD

- GitHub Actions workflow: `.github/workflows/ci.yml` runs lint and tests on pushes and pull requests.
- Azure DevOps pipeline: `azure-pipelines/azure-pipelines.yml` runs the same checks. Add a deployment stage only after configuring a secure Databricks service connection/OIDC identity.
- A starter Databricks Asset Bundle configuration is in `databricks/databricks.yml`. Validate and adapt cluster policy, runtime, paths and service principal variables to your workspace before deployment.

## 6. Production hardening checklist

- [ ] Replace demo API with an approved source and implement its documented auth/pagination contract.
- [ ] Store raw payloads in ADLS Gen2 with immutable run IDs and source metadata.
- [ ] Add a durable control table / watermark store for incremental loads.
- [ ] Implement schema drift policy, PII classification and Unity Catalog grants.
- [ ] Add idempotent Delta MERGE keyed by business key + source change sequence.
- [ ] Add quarantine replay and reconciliation workflows.
- [ ] Configure job retries, notifications, SLA alerts and runbook links.
- [ ] Add integration tests and data-volume/performance benchmarks.
- [ ] Add row-level / domain-level authorization to RAG retrieval.
- [ ] Add model evaluation, prompt/version tracking and responsible AI checks.

## Design decisions worth explaining in an interview

1. **Bronze is replayable:** retain source payloads and ingestion metadata to support recovery and reprocessing.
2. **Silver owns conformance:** enforce schema, normalize values, deduplicate and quarantine invalid records.
3. **Gold is consumer-oriented:** publish stable aggregates and business definitions.
4. **Idempotency:** deterministic keys and ordered change timestamps prevent duplicate or stale updates.
5. **Reliability:** bounded retries with backoff, quarantine, metrics and explicit SLA thresholds make failures observable.
6. **RAG security:** retrieval filters must enforce the caller's authorization scope before context reaches the LLM.

## Suggested GitHub description

Enterprise lakehouse reference implementation using Python, PySpark, Delta Lake, Azure Databricks, REST APIs, data quality controls, CI/CD and RAG/Vector Search patterns.

## 7. Retail customer Medallion pipeline (Unity Catalog)

The project also includes a Retail customer example aligned with the learning workspace:

- `databricks/retail_customer_job.py` writes to `enterprise_lakehouse_dev` and separates valid and quarantined rows.
- `src/enterprise_platform/quality/customer_rules.py` contains the corresponding pure-Python customer data contract.
- `tests/test_customer_quality.py` tests valid-row normalization and rejection reasons.

The Unity Catalog table layout is:

- `enterprise_lakehouse_dev.retail_bronze.customers`
- `enterprise_lakehouse_dev.retail_silver.customers`
- `enterprise_lakehouse_dev.retail_silver.customers_quarantine`
- `enterprise_lakehouse_dev.retail_gold.customer_summary`

The Databricks job is a workspace-side example. Supply the source DataFrame from the approved ingestion stage and call `run(source_df)`. For production, add a stable source change sequence for deterministic tie-breaking, a run/batch identifier for quarantine replay, and idempotent writes or Delta MERGE semantics before scheduling repeated runs.
