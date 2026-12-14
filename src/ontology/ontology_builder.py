"""Build the in-memory business ontology used by governance and reporting."""

from ontology.process_mapper import (
    discover_processes
)


def build_ontology(
    tables,
    lineage=None
):
    """Build process-to-table groups from the supplied model tables."""

    ontology = (
        discover_processes(
            tables
        )
    )

    return ontology