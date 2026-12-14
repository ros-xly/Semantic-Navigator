from dataclasses import dataclass


@dataclass
class ProcessMapping:
    """A table's process, capability, and business-domain classification."""

    domain: str

    capability: str

    process: str

    table: str