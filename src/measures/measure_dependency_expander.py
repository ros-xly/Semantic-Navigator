def expand_measure_dependencies(
    lineage
):

    lookup = {}

    for item in lineage:

        lookup[
            item["measure"]
        ] = item["dependencies"]

    expanded = {}

    def resolve_dependencies(
        dependency,
        lookup,
        visited=None
    ):

        if visited is None:

            visited = set()

        if dependency in visited:

            return []

        visited.add(
            dependency
        )

        if dependency not in lookup:

            return [
                dependency
            ]

        fields = []

        for child in lookup[
            dependency
        ]:

            fields.extend(

                resolve_dependencies(
                    child,
                    lookup,
                    visited
                )

            )

        return fields

    for measure, dependencies in (

        lookup.items()

    ):

        fields = []

        for dependency in dependencies:

            fields.extend(

                resolve_dependencies(
                    dependency,
                    lookup
                )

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