# n8n Local Prototype

The local n8n workflow is documented in `docs/n8n-workflow.md` with screenshots.

The exported workflow JSON is not committed because the original local HTTP node contained the data.gov.in API key in plain text. Before exporting, move the key to an n8n credential or environment variable, export the workflow, and verify the JSON contains no API key or database password.
