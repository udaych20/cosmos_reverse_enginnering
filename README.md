# Cosmos DB Reverse Engineering

A small Python toolkit that inventories Azure Cosmos DB databases and containers, samples documents, infers field types, detects shared-field relationships, and exports an ER diagram plus a data dictionary.

## Quick start

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py --sample samples/example.json
```

Generated files appear under `output/`:

- `schema/schemas.json`
- `relationships/relationships.json`
- `erd/diagram.mmd`
- `reports/data_dictionary.csv`

## Connect to Azure

Set the account endpoint, authenticate with Azure, then run without `--sample`:

```powershell
$env:COSMOS_ENDPOINT = "https://YOUR_ACCOUNT.documents.azure.com:443/"
az login
python main.py
```

The application uses `DefaultAzureCredential`, so it supports Azure CLI login locally as well as managed identity and other standard Azure credential sources. The signed-in identity needs a Cosmos DB data-plane role that permits listing databases/containers and reading items. Tune `sampling.per_container` and `output.dir` in `config.yaml`.

Relationship detection is intentionally heuristic: a relationship is proposed when multiple containers share the same top-level field. Review the generated report before treating it as a data-model constraint.

## Tests

```powershell
python -m pytest
```
