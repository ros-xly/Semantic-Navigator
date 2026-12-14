def calculate_health_score(
    field_score,
    measure_score,
    ontology_score
):
    """Return the arithmetic mean of field, measure, and ontology inputs, rounded to 2 decimals."""

    return round(
        (
            field_score
            + measure_score
            + ontology_score
        )
        / 3,
        2
    )