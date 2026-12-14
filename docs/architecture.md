# Architecture

Semantic Navigator is a Python application with two user-facing entry points that share parsing, enrichment, analysis, and Excel-export components.

## Component map

```text
TMDL table files (+ optional relationships.tmdl)
             |
             v
   parser / parser.models
             |
      +------+------+
      |             |
      v             v
  AI enrichment   Relationship discovery
      |             |
      +------+------+
             v
    lineage / impact analysis
             |
     ontology discovery
             |
      governance scores
             |
       Excel exporter
        /           \
 Streamlit UI      CLI
```

## Packages

| Package/file | Responsibility |
| --- | --- |
| `src/app.py` | Streamlit UI: upload, run the web workflow, display summary counts, and offer the latest workbook for download. |
| `src/main.py` | Interactive local-folder workflow, console summaries, relationship extraction, and export. |
| `src/parser/models.py` | `Column`, `Measure`, and `Table` data classes passed through the pipeline. |
| `src/parser/tmdl_parser.py` | Parses a single TMDL table file. |
| `src/parser/model_parser.py` | Finds `.tmdl` files directly inside the supplied folder and parses each. |
| `src/ai/` | Azure OpenAI client, prompt logic, deterministic field-name rules, and batch enrichment. |
| `src/lineage/` | Regex-based DAX field dependency extraction and reverse impact mapping. |
| `src/ontology/` | Business-process grouping and optional business entity/relationship discovery. |
| `src/governance/` | Field/measure coverage, ontology count, health score, and console report. |
| `src/measures/` | Removes non-physical and duplicate measure dependencies for catalogue output. |
| `src/excel/exporter.py` | Builds and saves workbook sheets under the repository `outputs/` directory. |
| `src/ui/` | Streamlit upload persistence and newest-workbook lookup. |
| `src/input/`, `src/reporting/` | CLI path handling and console reports. |

## Data flow

1. **Input:** Streamlit accepts one or more uploaded `.tmdl` files. CLI asks for a local folder containing `.tmdl` files.
2. **Parse:** Each file produces a `Table` with `Column` and `Measure` objects. The parser reads table and column declarations, `dataType:` lines, and measure expressions.
3. **Enrich:** Each column gets a definition and synonyms. Each measure gets a definition, purpose, and friendly name. These calls use the configured Azure OpenAI deployment except for known deterministic column-definition rules.
4. **Analyze:** Measure expressions are scanned for `Table[Field]` references. The UI also creates reverse impact data and invokes process grouping for ontology.
5. **Score:** Field and measure coverage are percentages. Ontology coverage is currently a count of table assignments. Health is the arithmetic mean of the three values.
6. **Export:** The workbook contains the available analysis outputs. The CLI additionally parses relationship metadata and builds business relationship descriptions.

## Entry-point differences

The workflows are not currently equivalent:

- The **Streamlit workflow** writes lineage, impact, ontology, and governance inputs to the exporter and shows model counts before download. It does not currently parse the model's `relationships.tmdl`.
- The **CLI workflow** parses and enriches relationships and prints reports. Its ontology score is currently hard-coded as `100`, and it does not supply impact or ontology data to the workbook exporter. The exporter computes lineage itself when the CLI does not pass it.
- Both require successful AI calls for the active enrichment paths; there is no general offline mode wired into these entry points.

These differences matter when comparing workbook contents or governance scores across the two interfaces.

## Workbook sheets

The exporter writes:

- **Data Dictionary:** table, field, type, definition, synonyms.
- **Measures:** name, definition, rule-based type, physical field dependencies.
- **Lineage:** measure-to-dependency rows; supplied by the UI or computed by the exporter when omitted.
- **Impact Analysis:** dependency-to-measures rows, when impact is supplied.
- **Business Ontology:** process-to-table rows, when ontology is supplied.
- **Entity Relationships** and **Relationship Metadata:** available when relationship objects are supplied.
- **Governance:** metrics supplied to the exporter.

Output filenames include the model name and a timestamp. The exporter creates `outputs/` if it does not exist.
