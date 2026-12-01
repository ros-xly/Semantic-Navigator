def expand_measure_dependencies(
    lineage
):

    expanded = {}

    for item in lineage:

        measure = item[
            "measure"
        ]

        dependencies = item[
            "dependencies"
        ]

        fields = []

        for dependency in dependencies:

            dependency = (
                dependency.strip()
            )

            # =====================================
            # ONLY KEEP PHYSICAL FIELDS
            # =====================================

            if (
                "." not in dependency
            ):

                continue

            if (
                "(" in dependency
                or ")" in dependency
            ):

                continue

            fields.append(
                dependency
            )

        expanded[
            measure
        ] = sorted(
            list(
                set(
                    fields
                )
            )
        )

    return expanded