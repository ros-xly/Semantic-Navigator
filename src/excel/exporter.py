"""Create timestamped Excel documentation workbooks."""

from pathlib import Path

from datetime import datetime

from openpyxl import Workbook


def create_data_dictionary(
    tables,
    model_name,
    relationships=None,
    governance_summary=None,
    lineage=None,
    impact=None,
    ontology=None
):
    """Write model metadata and supplied analyses to a timestamped Excel workbook.

    If lineage is omitted, it is computed from the tables. The output folder is
    created when needed; the saved workbook path is printed to the console.
    """

    workbook = Workbook()

    # =====================================
    # DATA DICTIONARY
    # =====================================

    dictionary_sheet = workbook.active

    dictionary_sheet.title = (
        "Data Dictionary"
    )

    dictionary_sheet.append(
        [
            "Table",
            "Field",
            "Data Type",
            "Definition",
            "Synonyms"
        ]
    )

    for table in tables:

        for column in table.columns:

            synonyms = ""

            if (
                hasattr(
                    column,
                    "synonyms"
                )
                and
                column.synonyms
            ):

                synonyms = (
                    ", ".join(
                        column.synonyms
                    )
                )

            dictionary_sheet.append(
                [
                    table.name,
                    column.name,
                    column.data_type,
                    getattr(
                        column,
                        "definition",
                        ""
                    ),
                    synonyms
                ]
            )

    # =====================================
    # MEASURES
    # =====================================

    measure_sheet = (
        workbook.create_sheet(
            "Measures"
        )
    )

    measure_sheet.append(
        [
            "Measure",
            "Definition",
            "Type",
            "Fields"
        ]
    )

    from lineage.lineage_builder import (
        build_lineage
    )

    from measures.measure_dependency_expander import (
        expand_measure_dependencies
    )

    from ai.measure_classifier import (
        classify_measure
    )

    if lineage is None:
        lineage = build_lineage(tables)

    expanded_dependencies = (
        expand_measure_dependencies(
            lineage
        )
    )

    for table in tables:

        for measure in table.measures:

            measure_type = (
                classify_measure(
                    measure.name,
                    measure.expression
                )
            )

            fields = ", ".join(

                expanded_dependencies.get(
                    measure.name,
                    []
                )

            )

            measure_sheet.append(
                [
                    measure.name,
                    getattr(
                        measure,
                        "definition",
                        ""
                    ),
                    measure_type,
                    fields
                ]
            )

    # =====================================
    # LINEAGE
    # =====================================

    if lineage:

        lineage_sheet = workbook.create_sheet("Lineage")

        lineage_sheet.append(
            [
                "Measure",
                "Dependency"
            ]
        )

        for item in lineage:

            for dependency in item["dependencies"]:

                lineage_sheet.append(
                    [
                        item["measure"],
                        dependency
                    ]
                )

    # =====================================
    # IMPACT ANALYSIS
    # =====================================

    if impact:

        impact_sheet = workbook.create_sheet("Impact Analysis")

        impact_sheet.append(
            [
                "Physical Field",
                "Affected Measures"
            ]
        )

        for field, measures in impact.items():

            impact_sheet.append(
                [
                    field,
                    ", ".join(sorted(set(measures)))
                ]
            )

    # =====================================
    # BUSINESS ONTOLOGY
    # =====================================

    if ontology:

        ontology_sheet = workbook.create_sheet("Business Ontology")

        ontology_sheet.append(
            [
                "Business Process",
                "Tables"
            ]
        )

        for process, process_tables in ontology.items():

            ontology_sheet.append(
                [
                    process,
                    ", ".join(sorted(process_tables))
                ]
            )

    # =====================================
    # ENTITY RELATIONSHIPS
    # =====================================

    if relationships:

        relationship_sheet = (
            workbook.create_sheet(
                "Entity Relationships"
            )
        )

        relationship_sheet.append(
            [
                "Source Entity",
                "Source Table",
                "Source Field",
                "Relationship",
                "Target Entity",
                "Target Table",
                "Target Field"
            ]
        )

        for relationship in relationships:

            relationship_sheet.append(
                [
                    relationship.source_entity,
                    relationship.source_table,
                    relationship.source_column,
                    relationship.relationship,
                    relationship.target_entity,
                    relationship.target_table,
                    relationship.target_column
                ]
            )

    # =====================================
    # RELATIONSHIP METADATA
    # =====================================

    if relationships:

        metadata_sheet = (
            workbook.create_sheet(
                "Relationship Metadata"
            )
        )

        metadata_sheet.append(
            [
                "Source Table",
                "Source Column",
                "Target Table",
                "Target Column",
                "Relationship",
                "Description"
            ]
        )

        for relationship in relationships:

            metadata_sheet.append(
                [
                    relationship.source_table,
                    relationship.source_column,
                    relationship.target_table,
                    relationship.target_column,
                    relationship.relationship,
                    relationship.description
                ]
            )

    # =====================================
    # GOVERNANCE
    # =====================================

    if governance_summary:

        governance_sheet = (
            workbook.create_sheet(
                "Governance"
            )
        )

        governance_sheet.append(
            [
                "Metric",
                "Score"
            ]
        )

        for metric, score in governance_summary:

            governance_sheet.append(
                [
                    metric,
                    score
                ]
            )

    # =====================================
    # AUTO SIZE
    # =====================================

    for sheet in workbook.worksheets:

        for column in sheet.columns:

            max_length = 0

            column_letter = (
                column[0]
                .column_letter
            )

            for cell in column:

                try:

                    if cell.value:

                        max_length = max(
                            max_length,
                            len(
                                str(
                                    cell.value
                                )
                            )
                        )

                except Exception:

                    pass

            sheet.column_dimensions[
                column_letter
            ].width = (
                min(
                    max_length + 4,
                    80
                )
            )

    # =====================================
    # SAVE
    # =====================================

    timestamp = (
        datetime.now()
        .strftime(
            "%Y-%m-%d_%H-%M-%S"
        )
    )

    project_root = Path(__file__).resolve().parents[2]
    output_folder = project_root / "outputs"
    output_folder.mkdir(parents=True, exist_ok=True)
    output_file = (
        output_folder
        / f"{model_name}_Documentation_{timestamp}.xlsx"
    )

    workbook.save(
        output_file
    )

    print(
        f"\nWorkbook saved to:\n{output_file}"
    )