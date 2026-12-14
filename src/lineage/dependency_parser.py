"""Extract textual Table[Field] dependencies from DAX expressions."""

import re


def extract_dependencies(
    expression
):
    """Find unique textual Table[Field] references and return sorted Table.Field names."""

    if not expression:

        return []

    matches = re.findall(

        r"([A-Za-z0-9_().' ]+)\[([^\]]+)\]",

        expression

    )

    dependencies = []

    for table_name, field_name in matches:

        table_name = (
            table_name
            .strip()
            .replace(
                "'",
                ""
            )
        )

        dependencies.append(

            f"{table_name}.{field_name}"

        )

    return sorted(
        list(
            set(
                dependencies
            )
        )
    )
