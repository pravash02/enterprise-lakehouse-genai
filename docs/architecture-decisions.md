# Architecture decisions

## ADR-001: Medallion architecture
- Bronze preserves source-shaped data and ingestion metadata for replay.
- Silver applies schema conformance, cleansing, deduplication and quarantine.
- Gold contains business-facing aggregates and curated outputs.

## ADR-002: Reliability and idempotency
- API retries are bounded and use exponential backoff.
- Production incremental pipelines should persist watermarks and use stable business keys.
- Delta MERGE must compare source change sequence/timestamp to avoid overwriting newer target state with stale events.

## ADR-003: RAG indexing
- Store chunks and metadata in a governed Delta table.
- Use a Delta Sync Vector Search index to keep embeddings/index data aligned with source changes.
- Apply authorization-aware metadata filters before passing retrieved context to an LLM.

## ADR-004: Observability
- Capture status, records read/written/rejected, duration and timestamps per run.
- Production extension: emit structured logs and metrics to Azure Monitor / Log Analytics; alert on failures, freshness and SLA breaches.
