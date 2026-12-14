def classify_measure(
    measure_name,
    expression
):
    """Infer a coarse measure type from its name and DAX text using keyword rules."""

    measure_name = (
        measure_name.lower()
    )

    expression = (
        expression.lower()
    )

    # =====================
    # Percentages
    # =====================

    if "%" in measure_name:

        return "Percentage"

    if "percent" in measure_name:

        return "Percentage"

    if (
        "divide("
        in expression
    ):

        return "Percentage"

    # =====================
    # Ratios
    # =====================

    if "ratio" in measure_name:

        return "Ratio"

    if "/" in expression:

        return "Ratio"

    # =====================
    # Counts
    # =====================

    if (
        "distinctcount("
        in expression
    ):

        return "Count"

    if (
        "count("
        in expression
    ):

        return "Count"

    # =====================
    # Averages
    # =====================

    if (
        "averagex("
        in expression
    ):

        return "Average"

    if (
        "average("
        in expression
    ):

        return "Average"

    # =====================
    # Sums
    # =====================

    if (
        "sumx("
        in expression
    ):

        return "Sum"

    if (
        "sum("
        in expression
    ):

        return "Sum"

    # =====================
    # KPI Detection
    # =====================

    if (
        "calculate("
        in expression
    ):

        return "KPI"

    if (
        "occupancy"
        in measure_name
    ):

        return "KPI"

    if (
        "rate"
        in measure_name
    ):

        return "KPI"

    if (
        "performance"
        in measure_name
    ):

        return "KPI"

    return "KPI"