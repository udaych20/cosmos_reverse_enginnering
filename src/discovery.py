"""Azure Cosmos DB metadata and document discovery."""

from __future__ import annotations

from typing import Any


class CosmosDiscovery:
    def __init__(self, endpoint: str) -> None:
        if not endpoint:
            raise ValueError("Cosmos endpoint is required")
        try:
            from azure.cosmos import CosmosClient
            from azure.identity import DefaultAzureCredential
        except ImportError as exc:
            raise RuntimeError("Install dependencies with: pip install -r requirements.txt") from exc
        credential = DefaultAzureCredential()
        self.client = CosmosClient(endpoint, credential=credential)

    def discover(self, sample_size: int = 500) -> dict[str, list[dict[str, Any]]]:
        """Discover databases/containers and sample documents from each container."""
        result: dict[str, list[dict[str, Any]]] = {}
        for database_info in self.client.list_databases():
            database_name = database_info["id"]
            database = self.client.get_database_client(database_name)
            result[database_name] = []
            for container_info in database.list_containers():
                container_name = container_info["id"]
                container = database.get_container_client(container_name)
                query = "SELECT TOP @limit * FROM c"
                parameters = [{"name": "@limit", "value": sample_size}]
                documents = list(
                    container.query_items(
                        query=query,
                        parameters=parameters,
                        enable_cross_partition_query=True,
                    )
                )
                result[database_name].append(
                    {
                        "container": container_name,
                        "partition_key": container_info.get("partitionKey", {}),
                        "indexing_policy": container_info.get("indexingPolicy", {}),
                        "documents": documents,
                    }
                )
        return result
