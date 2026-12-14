# Semantic Navigator

Semantic Navigator converts a Power BI/TMDL semantic model folder into a business-friendly Excel documentation workbook. It extracts tables, columns, measures, measure dependencies, and relationships, enriches metadata through Azure OpenAI, groups tables into business processes, calculates metadata coverage scores, and provides the workbook through a Streamlit web UI or a command-line workflow.

## What the application does

The processing pipeline:

1. Loads `.tmdl` files from an uploaded folder or a local model folder.
2. Parses table names, column names/data types, and DAX measure expressions.
3. Uses Azure OpenAI to create column definitions and synonyms and to describe measures.
4. Extracts measure field dependencies from DAX expressions such as `Table[Field]`.
5. Groups table names into business processes by using Azure OpenAI and the table name as context.
6. Calculates field coverage, measure coverage, ontology coverage, and an overall metadata health score.
7. Writes a timestamped `.xlsx` workbook to `outputs/`.

The project intentionally treats TMDL table and field names as metadata. The generated descriptions are suggestions and should be reviewed for business accuracy.

## Generated workbook

`create_data_dictionary()` creates these sheets when data is available:

- **Data Dictionary** - table, field, data type, AI-generated definition, and synonyms.
- **Measures** - measure name, definition, inferred measure type, and expanded physical field dependencies.
- **Lineage** - measure-to-DAX-dependency mappings.
- **Impact Analysis** - physical field-to-measures affected by that field.
- **Business Ontology** - Azure-generated business-process groups containing table names.
- **Entity Relationships** - source/target entities, tables, columns, relationship types, and descriptions.
- **Relationship Metadata** - relationship table/column-level metadata.
- **Governance** - field coverage, measure coverage, ontology coverage, and metadata health score.

Output names use `MODELNAME_Documentation_YYYY-MM-DD_HH-MM-SS.xlsx`.

## Architecture

```text
TMDL files
  -> parser                 Parse tables, columns, and measures
  -> ai                     Azure/OpenAI metadata enrichment
  -> lineage                DAX field dependency extraction and impact analysis
  -> ontology               Business-process discovery and grouping
  -> governance             Coverage and health calculations
  -> excel/exporter         Workbook generation
  -> Streamlit or CLI       User interface
```

Main directories:

| Path | Responsibility |
| --- | --- |
| `src/app.py` | Streamlit web entry point and downloadable workbook UI |
| `src/main.py` | Interactive command-line entry point |
| `src/parser/` | TMDL parsing and in-memory model data classes |
| `src/ai/` | Azure/OpenAI clients and metadata-generation prompts |
| `src/lineage/` | DAX dependency extraction, lineage, and impact analysis |
| `src/ontology/` | Business-process and relationship discovery |
| `src/governance/` | Coverage, ontology, and health scoring |
| `src/excel/exporter.py` | Excel workbook creation |
| `src/ui/` | Streamlit file upload/download helpers |
| `src/input/` | CLI path prompts and model metadata |
| `src/reporting/` | Console processing and governance summaries |
| `samples/simple_model/` | Minimal TMDL example |

## Azure OpenAI API configuration

The active enrichment modules use Azure OpenAI through `src/ai/azure_client.py`. It loads environment variables from the repository-root `.env` file and requires:

```dotenv
AZURE_OPENAI_ENDPOINT=https://<resource-name>.openai.azure.com
AZURE_OPENAI_KEY=<your-api-key>
AZURE_OPENAI_MODEL=<your-deployed-model-name>
```

- `AZURE_OPENAI_ENDPOINT` is the Azure OpenAI resource endpoint.
- `AZURE_OPENAI_KEY` authenticates the Azure client.
- `AZURE_OPENAI_MODEL` must be the deployment name of a chat-completions model; it is used for field definitions, synonyms, measure descriptions, and ontology process discovery.

The API integration looks for the following metadata and prompts the model to return specific shapes:

| Module | What is sent/looked for | Expected result |
| --- | --- | --- |
| `azure_dictionary_ai.py` | Column/field name plus `src/ai/business_context.txt` | A maximum-30-word MMCG-style business definition; otherwise exactly three comma-separated business-friendly synonyms |
| `azure_measure_ai.py` | Measure name | A short definition, one-sentence purpose, and a friendly business name |
| `process_mapper.py` | All non-`LocalDateTable*` table names together | JSON object mapping a business process name to a list of matching table names |
| `process_discovery.py` | A supplied entity/table-name collection | A text description of business processes |

Hard-coded field-name rules run before the Azure call in `azure_dictionary_ai.py`. Names containing mapping/crosswalk/lookup/reference, location, cost centre, invoice, supplier, purchase order, or the known `master_home_mapping` key receive deterministic business definitions. If no rule matches, Azure OpenAI generates the result.

Ontology discovery excludes `LocalDateTable*` names, sends all remaining table names in one request, and falls back to an `Unknown` process containing every table if the model response cannot be parsed as JSON.

## Setup

### Windows prerequisites

- Python 3.10 or later recommended.
- A virtual environment tool.
- Optional Azure OpenAI access for AI-generated descriptions.

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create `.env` from the values above. Do not commit `.env`; it is excluded by `.gitignore`. Keep API keys out of source control and rotate any key that has been exposed.

## Run the Streamlit UI

From the repository root:

```powershell
streamlit run src/app.py
```

Then:

1. Open the local Streamlit URL shown in the terminal.
2. Upload one or more `.tmdl` files that belong to the same semantic model.
3. Wait for parsing, AI enrichment, lineage, ontology, and governance processing.
4. Download the generated workbook with **Download Documentation**.

Uploaded files are written to `temp_upload/`, and output workbooks are stored in `outputs/`.

## Run the command-line workflow

From the repository root:

```powershell
python src/main.py
```

Enter the path to a folder containing TMDL files, for example:

```text
C:\models\P2P\model.bim\Tables
```

The CLI validates that at least one `.tmdl` file exists, prints processing and governance summaries, and creates the workbook in `outputs/`.

## TMDL input requirements

The parser looks for top-level lines beginning with:

- `table <name>`
- `column <name>`
- `dataType: <type>`
- `measure <name> =`

It expects `.tmdl` files in the selected folder. Measure expression text is captured until the next `measure` or `column` line.

Relationship parsing expects Power BI relationship definitions in TMDL files and is used by the CLI relationship worksheets. The Streamlit UI currently exports table, measure, lineage, impact, ontology, and governance sheets.

## DAX and lineage behavior

Dependency extraction looks for DAX references shaped like `Table[Field]`, including quoted table names. It:

- Removes duplicate dependencies.
- Sorts dependencies for stable output.
- Formats physical dependencies as `Table.Field`.
- Excludes entries containing parentheses from expanded physical fields.
- Links each physical field to every measure that depends on it.

The lineage parser does not execute DAX or call a semantic-model engine. It is a textual dependency scan and can miss computed constructs or syntax that do not match its pattern.

## Governance scoring

| Metric | Calculation |
| --- | --- |
| Field Coverage | Percentage of parsed columns with a non-empty definition |
| Measure Coverage | Percentage of parsed measures with a non-empty definition |
| Ontology Coverage | Number of table assignments returned by ontology process discovery |
| Metadata Health Score | Arithmetic mean of field, measure, and ontology scores |

Ontology coverage is a count rather than a 0-100 percentage in the current implementation.

## Privacy and data handling

- Model metadata is processed locally except for the text sent to Azure OpenAI for explicit enrichment prompts.
- The active Azure modules send table, field, and measure names and `business_context.txt` content to Azure.
- The application does not currently require upload of or access to raw data values.
- `temp_upload/` and generated `.xlsx` files are local artifacts.
- Users remain responsible for reviewing generated descriptions, validating data lineage, and selecting appropriate Azure data residency and privacy controls.
- No model metadata should be considered retained by this application unless explicitly stored by your Azure OpenAI service or local environment.

## Troubleshooting

- **No TMDL files found**: confirm the CLI folder contains `.tmdl` files directly, not in nested folders.
- **Authentication error**: verify `.env` values and Azure resource access.
- **Model/deployment error**: set `AZURE_OPENAI_MODEL` to a deployed model name, not a portal resource name.
- **No Excel files found in UI**: processing did not complete or the `outputs/` folder is missing generated workbooks.
- **Missing ontology or field descriptions**: Azure may return malformed or unavailable responses; review connection settings and service logs.
- **Incorrect output path**: the exporter writes to the repository `outputs/` directory regardless of current terminal location.

## Development notes

There are currently no automated tests in `tests/`; it contains only a placeholder. Add tests around TMDL parsing, dependency extraction, exporters, and scoring before production changes.

See [roadmap.md](roadmap.md) for planned phases and [docs/project-vision.md](docs/project-vision.md) for project direction.