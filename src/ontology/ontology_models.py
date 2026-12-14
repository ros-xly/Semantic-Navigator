from dataclasses import dataclass


@dataclass
class OntologyNode:
    """A classified ontology concept and the kind of source it came from."""

    domain: str

    concept: str

    source_type: str