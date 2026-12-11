# Interview walkthrough (5-minute version)

1. **Problem:** Multiple structured and unstructured source systems need governed ingestion, analytics and semantic search.
2. **Ingestion:** Python REST client/ADF/Auto Loader captures source payloads with run metadata and bounded retries.
3. **Storage:** ADLS Gen2 + Delta Lake; Bronze is replayable, Silver is validated, Gold is optimized for consumers.
4. **Processing:** PySpark transformations use partition pruning, AQE, appropriate joins and measured file sizing.
5. **Quality:** data contracts validate required fields; rejected records are quarantined with error reasons; reconciliation compares counts and business aggregates.
6. **CDC:** Delta MERGE applies inserts/updates using a stable key and source change sequence; watermark state supports restartability.
7. **GenAI:** documents are parsed, chunked, embedded and synchronized to Vector Search; retrieval uses Top-K + metadata filters; retrieved context is sent to an LLM endpoint.
8. **Operations:** job metrics, logs, retries, alerts and SLA checks make the platform supportable.
9. **Delivery:** Git pull requests run lint/tests; Azure DevOps deploys approved bundles across environments using managed identity/service principals.

Be explicit about what is implemented in the demo versus what is configured in a real Azure/Databricks workspace. Never claim a cloud resource is deployed unless you have deployed and tested it.
