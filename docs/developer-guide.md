# Developer Guide

This guide is for developers changing parsing, AI enrichment, analysis, or workbook behavior. Start with the shared in-memory model, keep the Streamlit and CLI workflows consistent where intended, and update the related documentation when behavior changes.

## Local setup

From the repository root, create a virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create `.env` in the repository root with `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_KEY`, and `AZURE_OPENAI_MODEL`. Never check secrets into source control. The active Azure client loads this file. For local work without credentials, isolate/test pure parsing and scoring functions or mock the AI calls; the application does not yet expose a complete offline mode.

Run the web UI using `streamlit run src/app.py`, or start the interactive local-folder workflow with `python src/main.py`.

## Main data model and function reference

The pipeline uses these dataclasses from `src/parser/models.py`:

- `Column(name, data_type, definition="", synonyms=None, alternative_names=None, business_domain="")`
- `Measure(name, expression, definition="", purpose="", friendly_name="")`
- `Table(name, columns, measures)`

Core functions:

| Function | Inputs and output | Behavior |
| --- | --- | --- |
| `parse_tmdl_file(file_path)` | Path -> `Table` | Reads one TMDL file and captures recognized table/column/type/measure declarations. |
| `parse_model_folder(folder_path)` | Folder -> `list[Table]` | Parses `*.tmdl` files directly in the folder (not recursively). |
| `enrich_columns(tables)` | Tables -> same tables | Mutates columns with Azure-generated or deterministic definitions and generated synonyms. |
| `enrich_measures(tables)` | Tables -> same tables | Mutates measures with generated definition, purpose, and friendly name. |
| `extract_dependencies(expression)` | DAX expression -> sorted `list[str]` | Finds textual `Table[Field]` references and normalizes them as `Table.Field`. |
| `build_lineage(tables)` | Tables -> list of `{measure, dependencies}` | Creates one lineage record per measure. |
| `build_impact_analysis(lineage)` | Lineage -> `dict[field, list[measure]]` | Inverts lineage so each dependency lists measures that reference it. |
| `build_ontology(tables)` | Tables -> process-to-table mapping | Calls Azure process grouping for the table names. |
| `score_field_coverage(tables)` | Tables -> percentage | Percentage of columns with a non-empty definition; 0 when there are no columns. |
| `score_measure_coverage(tables)` | Tables -> percentage | Percentage of measures with a non-empty definition; 0 when there are no measures. |
| `score_ontology_coverage(ontology)` | Mapping -> count | Counts table assignments; despite its name, this is not normalized to a percentage. |
| `calculate_health_score(field, measure, ontology)` | Numeric scores -> numeric score | Arithmetic mean of the supplied values. |
| `create_data_dictionary(...)` | Analysis objects -> saved workbook | Builds available Excel sheets and saves a timestamped file in `outputs/`. |

Function docstrings in the parser, AI, lineage, ontology, governance, and export modules describe local parameters, return shapes, and side effects. Keep these accurate as behavior evolves.

## Complete workflow example

The sample model contains `Customer.tmdl` and `Sales.tmdl` under `samples/simple_model/tables/`. From the repository root, the CLI workflow is:

```powershell
python src/main.py
```

When prompted, enter the path to `samples/simple_model/tables`. Conceptually, the core processing sequence is:

```python
from pathlib import Path
import sys

sys.path.insert(0, "src")

from parser.model_parser import parse_model_folder
from ai.enrichment import enrich_columns
from ai.measure_enrichment import enrich_measures
from lineage.lineage_builder import build_lineage
from lineage.impact_analysis import build_impact_analysis
from ontology.ontology_builder import build_ontology
from governance.coverage_scoring import score_field_coverage
from governance.measure_scoring import score_measure_coverage
from governance.ontology_scoring import score_ontology_coverage
from governance.health_score import calculate_health_score
from governance.governance_builder import build_governance_summary
from excel.exporter import create_data_dictionary

tables = parse_model_folder(
    str(Path("samples/simple_model/tables"))
)
tables = enrich_columns(tables)
tables = enrich_measures(tables)

lineage = build_lineage(tables)
impact = build_impact_analysis(lineage)
ontology = build_ontology(tables)

field_score = score_field_coverage(tables)
measure_score = score_measure_coverage(tables)
ontology_score = score_ontology_coverage(ontology)
health_score = calculate_health_score(
    field_score, measure_score, ontology_score
)
governance = build_governance_summary(
    field_score, measure_score, ontology_score, health_score
)

create_data_dictionary(
    tables=tables,
    model_name="Simple_Model",
    governance_summary=governance,
    lineage=lineage,
    impact=impact,
    ontology=ontology,
)
```

This example intentionally uses Azure-backed enrichment and ontology calls, so valid credentials and deployment configuration are required. The sample expressions demonstrate dependencies such as `Sales[SalesAmount]`; the current scanner does not interpret DAX semantics.

## Modifying the application

### Change parsing

Update `parse_tmdl_file()` and add representative TMDL fixtures when expanding supported syntax. Preserve the `Table`/`Column`/`Measure` object contract so enrichment, scoring, and export consumers continue to work. Parser changes should explicitly account for multiline expressions, quoting, annotations, and nested model layouts rather than assuming every construct is a single simple declaration.

### Change an AI task

Keep each prompt in the module responsible for its task. Document the exact metadata sent, expected response shape, fallback behavior, and whether the call is used by an entry point. Test prompt-processing logic separately from network calls by mocking the shared client.

### Add or change workbook fields

Update the exporter and its call sites together. Verify the argument is actually consumed and that output sheets match the README/architecture descriptions. Keep the two entry points' intentional differences explicit.

### Change scoring

Document score units, denominator, empty-input behavior, and aggregation. In particular, do not label a count as a percentage. Review how each workflow supplies each score before changing the health formula.

## Validation checklist

- Compile/import the changed modules.
- Run parsing against `samples/simple_model/tables`.
- Unit-test parser, dependency extraction, and scoring without requiring Azure.
- Mock AI clients for tests of prompt/response handling.
- Generate and inspect a workbook for sheet names, headers, and sample rows.
- Test both Streamlit and CLI flows when shared signatures or exporter arguments change.
- Ensure no API keys, personal model metadata, or uploaded customer data are added to fixtures or commits.
