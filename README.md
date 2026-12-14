# Semantic Navigator

Semantic Navigator turns Power BI semantic-model metadata in TMDL files into business-facing Excel documentation. It parses tables, columns, measures, and relationships; enriches names with Azure OpenAI; derives measure lineage; groups tables into business processes; and reports metadata coverage.

## What it produces

The workbook may include a data dictionary, measure catalogue, lineage, impact analysis, business ontology, entity relationship sheets, and governance summary. Exact sheets depend on which outputs the chosen workflow provides. AI-generated descriptions and classifications are suggestions: review them before relying on them for governance or business decisions.

## Quick start

Requires Python 3.10+ and, for AI enrichment, access to a configured Azure OpenAI chat-completions deployment.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create a repository-root `.env` file:

```dotenv
AZURE_OPENAI_ENDPOINT=https://<resource-name>.openai.azure.com
AZURE_OPENAI_KEY=<your-api-key>
AZURE_OPENAI_MODEL=<your-deployment-name>
```

Launch the web app:

```powershell
streamlit run src/app.py
```

Or run the interactive command-line workflow:

```powershell
python src/main.py
```

Both workflows expect TMDL files for a model and write Excel output under `outputs/`. Read [Developer Guide](docs/developer-guide.md) for a complete programmatic workflow and setup details.

## Project documentation

- [Architecture](docs/architecture.md) - component responsibilities, data flow, entry-point differences, and workbook contents.
- [Developer Guide](docs/developer-guide.md) - setup, module modification guidance, function-level workflow, and a complete example.
- [Azure Integration](docs/azure-integration.md) - configuration, exact AI tasks/prompts, metadata sent, and integration considerations.
- [Known Limitations and Future Improvements](docs/known-limitations.md) - current constraints and prioritized improvement ideas.
- [Roadmap](roadmap.md) - project phases.
- [Project Vision](docs/project-vision.md) - direction and goals.

## Data handling

TMDL metadata is parsed locally, but configured AI functions send selected metadata names and (for several ontology operations) business context to Azure OpenAI. Raw data values are not required by the current workflow. Uploaded files and generated workbooks are local artifacts; see [Azure Integration](docs/azure-integration.md#data-sent-to-azure) for detail. Keep `.env` private and validate generated content.
