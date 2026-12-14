def print_ontology_summary(
    ontology
):
    """Print each process and its assigned tables."""

    print(
        "\nBUSINESS ONTOLOGY\n"
    )

    for process, tables in (

        ontology.items()

    ):

        print(
            f"\n{process}"
        )

        for table in tables:

            print(
                f"  - {table}"
            )