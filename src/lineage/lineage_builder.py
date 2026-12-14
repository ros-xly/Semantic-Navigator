"""Build measure lineage records from parsed measure expressions."""

from lineage.dependency_parser import (
    extract_dependencies
)


def build_lineage(tables):
    """Return one measure/dependency record for each parsed measure."""

    lineage = []

    for table in tables:

        for measure in table.measures:

            dependencies = extract_dependencies(
                measure.expression
            )

            lineage.append(
                {
                    "measure": measure.name,
                    "dependencies": dependencies
                }
            )

    return lineage