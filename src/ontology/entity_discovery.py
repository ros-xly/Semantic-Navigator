import os

from ai.azure_client import (
    client
)

from ai.azure_dictionary_ai import (
    load_business_context
)


def discover_entity(
    table_name
):
    """Ask Azure to translate one technical table name into a business entity label."""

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
You are building an MMCG ontology.

Business Context:

{business_context}

Convert technical table names
into business entities.

Examples:

P2P_Purchase_Orders
    -> Purchase Order

P2P_Invoice_Details
    -> Invoice

Master_CostCentre
    -> Cost Centre

Return only entity name.
"""
                },

                {
                    "role": "user",

                    "content":
                    table_name
                }

            ]

        )
    )

    return (

        response.choices[0]
        .message.content
        .strip()

    )