def build_concept_tree(
    expanded_dependencies
):
    """Flatten measure-to-field dependencies into measure/field pairs."""

    concepts = []

    for measure, fields in (
        expanded_dependencies.items()
    ):

        for field in fields:

            concepts.append(

                (
                    measure,
                    field
                )

            )

    return concepts