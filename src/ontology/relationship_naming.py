import os

from ai.azure_client import (
    client
)

from ai.azure_dictionary_ai import (
    load_business_context
)


def discover_relationship(
    source_entity,
    target_entity
):
    """Ask Azure for a business relationship label between two entity names."""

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
You are building
an MMCG ontology.

Business Context:

{business_context}

Provide a business relationship.

Examples:

Receives

Creates

Generates

Is Matched To

Belongs To

Fulfilled By

Return only relationship.
"""
                },

                {
                    "role": "user",

                    "content":
                    f"""
Source:

{source_entity}

Target:

{target_entity}
"""
                }

            ]

        )
    )

    return (
        response.choices[0]
        .message.content
        .strip()
    )