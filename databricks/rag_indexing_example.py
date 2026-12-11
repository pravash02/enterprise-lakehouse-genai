"""Databricks Vector Search indexing pattern (requires workspace setup and SDK permissions).

Create the endpoint and Delta Sync index once using the Databricks SDK or UI. Keep tokens in
Databricks secret scopes / workload identity; never hardcode credentials.
"""
from databricks.vector_search.client import VectorSearchClient

VECTOR_ENDPOINT = dbutils.widgets.get("vector_endpoint")
INDEX_NAME = dbutils.widgets.get("vector_index")

client = VectorSearchClient()
index = client.get_index(endpoint_name=VECTOR_ENDPOINT, index_name=INDEX_NAME)
results = index.similarity_search(
    query_text="How does the customer data pipeline handle late arriving records?",
    columns=["chunk_id", "document_id", "chunk_text", "domain"],
    num_results=5,
)
display(results)
