"""Extract textual Table[Field] dependencies from DAX expressions."""

import re


def extract_dependencies(
    expression
):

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
