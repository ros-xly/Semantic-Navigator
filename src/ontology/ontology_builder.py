"""Build the in-memory business ontology used by governance and reporting."""

from ontology.process_mapper import (
    discover_processes
)


def build_ontology(
    tables,
    lineage=None
):

    ontology = (
        discover_processes(
            tables
        )
    )

    return ontology