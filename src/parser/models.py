"""In-memory data models used for parsed Power BI semantic-model metadata."""

from dataclasses import dataclass
from typing import List


@dataclass
class Column:
    """Parsed column metadata and optional business glossary enrichment."""

    name: str

    data_type: str

    definition: str = ""

    synonyms: list = None

    alternative_names: list = None

    business_domain: str = ""


@dataclass
class Measure:
    """Parsed measure expression and optional business-facing descriptions."""

    name: str

    expression: str

    definition: str = ""

    purpose: str = ""

    friendly_name: str = ""


@dataclass
class Table:
    """A semantic-model table with its columns and measures."""

    name: str
    columns: List[Column]
    measures: List[Measure]