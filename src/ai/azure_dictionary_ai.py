"""Generate business definitions and synonyms for TMDL column names."""

import os

from pathlib import Path

from ai.azure_client import (
    client
)


def load_business_context():
    """Read the glossary context file next to this module, or return an empty string."""

    context_file = Path(__file__).with_name("business_context.txt")

    if not context_file.exists():

        return ""

    return context_file.read_text(
        encoding="utf-8"
    )


def generate_definition(
    field_name
):
    """Return a rule-based or Azure-generated business definition for a field name."""

    business_context = (
        load_business_context()
    )

    field_lower = (
        field_name.lower()
    )

    # =====================================
    # HARD-CODED BUSINESS RULES
    # =====================================

    if (
        "master_home_mapping"
        in field_lower
    ):

        return (
            "Used to associate source system locations "
            "with MMCG homes, reporting structures "
            "and organisational hierarchies."
        )

    if (
        "mapping"
        in field_lower
        or "crosswalk"
        in field_lower
        or "lookup"
        in field_lower
        or "reference"
        in field_lower
    ):

        return (
            "Used to associate records between "
            "business entities, source systems, "
            "reporting structures or semantic models."
        )

    if (
        "location"
        in field_lower
    ):

        return (
            "Identifies an operational location such "
            "as a care home, floor, wing, room, "
            "department or service area."
        )

    if (
        "costcentre"
        in field_lower
        or "cost_centre"
        in field_lower
    ):

        return (
            "Business area responsible for "
            "managing expenditure and reporting."
        )

    if (
        "invoice"
        in field_lower
    ):

        return (
            "Information relating to supplier "
            "invoice processing and payment."
        )

    if (
        "supplier"
        in field_lower
    ):

        return (
            "Information relating to external "
            "organisations supplying goods or "
            "services to MMCG."
        )

    if (
        "purchase_order"
        in field_lower
        or "purchaseorder"
        in field_lower
    ):

        return (
            "Information relating to authorised "
            "procurement requests issued to suppliers."
        )

    # =====================================
    # AZURE GENERATED DEFINITIONS
    # =====================================

    response = (
        client.chat.completions.create(

            model=os.getenv(
                "AZURE_OPENAI_MODEL"
            ),

            messages=[

                {
                    "role": "system",

                    "content":
                    f"""
You are creating an MMCG business glossary.

Business Context:

{business_context}

Rules:

- Use MMCG terminology
- Be specific
- Avoid generic wording
- Do not repeat the field name
- Do not start with:
  "This field"
  "The field"
- Do not mention:
  table
  column
  dataset
  semantic model
- Maximum 30 words
- Use terminology consistently
- Prefer business definitions over technical definitions

Examples:

Invoice:
Supplier billing information submitted for payment.

Purchase Order:
Authorised procurement request issued to a supplier.

Cost Centre:
Business area responsible for expenditure.

Location:
Operational location such as home, floor, wing or department.
"""
                },

                {
                    "role": "user",

                    "content":
                    field_name
                }

            ]

        )
    )

    return (

        response.choices[0]
        .message.content
        .strip()

    )


def generate_synonyms(
    field_name
):
    """Ask Azure for three comma-separated business synonyms and return split values."""

    business_context = (
        load_business_context()
    )

    response = (
        client.chat.completions.create(

            model=os.getenv(
                "AZURE_OPENAI_MODEL"
            ),

            messages=[

                {
                    "role": "system",

                    "content":
                    f"""
Business Context:

{business_context}

Generate exactly three business-friendly
synonyms.

Rules:

- Return only comma separated values
- No numbering
- No explanation
- Use MMCG terminology where suitable

Example:

Supplier,Vendor,Provider
"""
                },

                {
                    "role": "user",

                    "content":
                    field_name
                }

            ]

        )
    )

    return [

        synonym.strip()

        for synonym in (
            response
            .choices[0]
            .message.content
            .split(",")
        )

    ]