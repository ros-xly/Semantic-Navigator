# Azure OpenAI Integration

This document describes what the current AI code sends to Azure OpenAI and what it asks the deployment to return. The active client is created in `src/ai/azure_client.py` using `AzureOpenAI` and API version `2024-10-21`.

## Configuration

Set these variables in the repository-root `.env` file:

```dotenv
AZURE_OPENAI_ENDPOINT=https://<resource-name>.openai.azure.com
AZURE_OPENAI_KEY=<your-api-key>
AZURE_OPENAI_MODEL=<your-deployment-name>
```

`AZURE_OPENAI_MODEL` is passed as the chat-completions `model` argument and should identify the deployed model. Keep `.env` out of source control. The active client constructs at import time, so missing/invalid configuration can fail before processing begins.

## What each active AI feature does

### Column definitions: `ai.azure_dictionary_ai.generate_definition(field_name)`

The application first checks the field name case-insensitively against deterministic rules:

1. `master_home_mapping`
2. `mapping`, `crosswalk`, `lookup`, or `reference`
3. `location`
4. `costcentre` or `cost_centre`
5. `invoice`
6. `supplier`
7. `purchase_order` or `purchaseorder`

A matched rule returns a fixed definition without a network request. Otherwise, the field name and the full contents of `src/ai/business_context.txt` are sent in chat messages. The system prompt asks the model to:

- Write an MMCG business-glossary definition.
- Be specific, use consistent MMCG terminology, and prefer business meaning over technical meaning.
- Avoid repeating the field name and avoid phrases such as “This field” / “The field”.
- Avoid terms such as “table”, “column”, “dataset”, and “semantic model”.
- Return at most 30 words.

The code takes the first response message and strips surrounding whitespace. It does not enforce the word limit or check for empty content.

### Column synonyms: `ai.azure_dictionary_ai.generate_synonyms(field_name)`

The field name and `business_context.txt` content are sent. The prompt asks for exactly three business-friendly synonyms, comma-separated, with no numbering or explanation. The response is split on commas and each item is stripped. The code does not enforce exactly three non-empty values.

### Measure enrichment: `ai.azure_measure_ai`

Three calls are made for each measure, and each call sends the **measure name only** (not its expression):

- `generate_measure_definition()` asks for a short business-glossary definition, no repetition of the measure name, maximum 25 words.
- `generate_measure_purpose()` asks for one sentence describing the business purpose of the KPI.
- `generate_friendly_name()` asks for a user-friendly business name and only that name.

Responses are read from the first completion choice and whitespace is stripped. The application does not validate length, factual grounding, or output shape.

### Business-process grouping: `ontology.process_mapper.discover_processes(tables)`

The code removes names beginning with `LocalDateTable`, sorts the remaining table names, and sends all names together in one request. The system prompt asks an enterprise architect to group tables into business processes, analyze names as a set (not classify one-by-one), and return only JSON shaped as:

```json
{
  "Supplier Management": ["Supplier", "SupplierContact"],
  "Purchase Ordering": ["PurchaseOrder", "PurchaseOrderLine"]
}
```

The code strips Markdown code fences and parses JSON. If JSON parsing fails, it returns `{"Unknown": [all non-date table names]}`. It does not validate that the returned groups cover each input table exactly once or that values are lists of strings.

### Other ontology prompt helpers

The CLI's relationship export calls `entity_discovery` and `relationship_naming` as needed. The Streamlit flow does not currently build entity relationships. Other helpers in this table are separate alternatives or building blocks and are not called by either current entry-point workflow:

| Function/module | Entry-point use | Information sent | Requested result |
| --- | --- | --- | --- |
| `ontology.entity_discovery.discover_entity()` | CLI relationship export | One table name and business context | A business entity name only |
| `ontology.relationship_naming.discover_relationship()` | CLI relationship export | Source and target entity labels and business context | A short business relationship label only |
| `ontology.domain_discovery.discover_domain()` | Not used in current entry points | Entity names | A business-domain label |
| `ontology.process_relationships.discover_process_flow()` | Not used in current entry points | String representation of process input | JSON list of source/relationship/target process links |
| `ontology.business_process_mapper.discover_process_groups()` | Not used in current entry points | Table names | JSON object mapping processes to table-name arrays |
| `ontology.process_discovery.discover_processes()` | Not used in current entry points | Entity names | Business-process text |
| `ontology.relationship_discovery.classify_relationship()` | Not used in current entry points | Source and target strings | A short relationship label |
| `ontology.ontology_story.generate_ontology_story()` | Not used in current entry points | String representation of ontology | Narrative output |

These overlapping helpers should be checked for callers before being treated as production features. `ai.openai_dictionary_ai.test_connection()` is a separate OpenAI (non-Azure) connectivity example and is not used by the main application workflow.

## Data sent to Azure

Depending on the chosen workflow and helper, outbound request content includes:

- Column names.
- Measure names, but not measure expressions in the three active measure-enrichment prompts.
- Table names and entity/process labels.
- Source and target entity labels for relationship naming.
- The complete business-context text file for field definitions, synonyms, entity discovery, and relationship naming.

The parser, local scoring functions, DAX dependency extraction, workbook formatting, and file handling do not require sending raw data rows to Azure. Review table/field/entity names and business-context content for sensitive information before enabling AI calls. Azure service processing, retention, and residency depend on the organization's Azure configuration and policies.

## Prompt changes and reliability

When editing a prompt:

1. State the task and output format in the system prompt.
2. Include only the context necessary to perform that task.
3. Add examples that reflect approved business terminology.
4. Keep parsing/validation code aligned with the promised response schema.
5. Add mocked tests for valid, empty, fenced, malformed, and unexpected responses.
6. Avoid converting service errors into plausible-looking success results; make failure visible or explicitly record a documented fallback.

Current code makes synchronous requests per column/measure, has no retry/rate-limit strategy, and performs little response validation. See [Known Limitations and Future Improvements](known-limitations.md).
