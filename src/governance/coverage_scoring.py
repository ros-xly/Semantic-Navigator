def score_field_coverage(
    tables
):
    """Return the percentage of columns with a non-empty definition, rounded to 2 decimals."""

    total_fields = 0
    documented_fields = 0

    for table in tables:

        for column in table.columns:

            total_fields += 1

            if column.definition:

                documented_fields += 1

    if total_fields == 0:

        return 0

    return round(
        (
            documented_fields
            / total_fields
        ) * 100,
        2
    )
