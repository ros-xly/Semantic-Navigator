# Known Limitations and Future Improvements

This page records behavior observed in the current implementation, not promises about future releases.

## Known limitations

### Input and parsing

- The parser scans `.tmdl` files directly inside one folder; it does not recurse into nested folders.
- It recognizes a narrow subset of TMDL declarations (`table`, `column`, `dataType:`, and `measure`). It is not a full TMDL grammar parser.
- Measure expression capture is based on the next `measure` or `column` declaration; other valid TMDL constructs and unusual ordering may affect the captured text.
- The Streamlit upload path puts uploaded names in a shared `temp_upload/` directory. Repeated names can overwrite earlier uploads, and a stale file can be included in later parsing.
- Relationship parsing expects a sibling `relationships.tmdl` file and assumes endpoint strings split into table and column components at a dot.

### AI output and operations

- AI output can be incomplete, inconsistent, or incorrect; business review is necessary.
- Calls run synchronously, one by one, for each field/measure. Large models can be slow, costly, or throttled.
- There is no common retry, timeout, concurrency, caching, or quota policy.
- Responses generally are not schema/length validated. Synonym generation does not enforce exactly three results.
- Process-group JSON is parsed with a fallback, but the result is not checked for missing, repeated, or unknown tables. Some other JSON-returning helpers call `json.loads()` without a fallback.
- Azure client configuration is read at import time and is coupled to required environment variables.
- Some ontology helpers overlap or may be unused in the primary entry points; do not assume every prompt is included in generated workbooks.

### Lineage and metrics

- Lineage uses a regular expression, not a DAX parser or model engine. It does not resolve variables, functions, calculation groups, indirect measure references, or full DAX semantics.
- Dependency expansion excludes references with parentheses and those without a dot; this is a heuristic for identifying physical columns.
- Field/measure coverage checks whether the generated definition is non-empty, not whether it is correct or approved.
- Ontology coverage is currently an assignment count, not a percentage or completeness score; duplicate/missing assignments are not checked.
- The health score averages values even though its inputs may have different units, so it should not be treated as a calibrated quality score.
- The CLI currently hard-codes ontology coverage to 100. The exporter computes basic lineage internally, but the CLI does not supply impact-analysis or ontology data as the Streamlit workflow does.

### Workbook and validation

- The codebase has no substantive automated test suite at present.
- The Streamlit workflow uses a fixed model label (`Uploaded_Model`) and downloads the latest workbook in the shared output folder. Concurrent or repeated runs can make “latest” ambiguous.
- Workbook output and temporary upload data remain on disk until cleaned up manually.
- Relationship enrichment is AI-assisted and based on entity labels; the produced relationship descriptions are not verified against model cardinality or business rules.

## Suggested improvements

Prioritize by risk and leverage:

1. **Add tests and fixtures:** cover representative TMDL syntax, quoted names, multiline DAX, relationships, empty models, malformed AI responses, and workbook contents.
2. **Use a proper TMDL/DAX parser:** improve model metadata fidelity and dependency analysis, including indirect measure references.
3. **Unify workflow services:** move shared parsing/enrichment/export orchestration out of `app.py` and `main.py`; ensure both interfaces generate equivalent outputs and scores.
4. **Validate and type AI responses:** use structured output/schema validation, verify process groups against the input table set, and make fallback cases visible in reports.
5. **Improve AI call operations:** add configurable timeout, bounded retries for transient errors, throttling/backoff, request batching where supported, and caching keyed by prompt version and input.
6. **Add an offline/mock mode:** allow deterministic tests and local documentation without credentials; make generated-vs-rule-based descriptions explicit in the workbook.
7. **Correct governance measurement:** normalize ontology coverage to a documented denominator and define a meaningful, comparable health score with explicit weights.
8. **Harden file handling:** isolate each run in a unique temporary directory, sanitize upload names, prevent stale-file inclusion, and provide cleanup/retention controls.
9. **Make paths and configuration portable:** centralize output/temp directories and validate required settings with actionable errors before processing.
10. **Improve workbook usability:** add filters, freeze panes, consistent styling, provenance/model metadata, and clear AI-generated content labels.
11. **Track prompt and output provenance:** record prompt version, deployment, generation time, and human review status without storing unnecessary model metadata.

See [Developer Guide](developer-guide.md) for suggested implementation and validation practices.
