def get_model_name(
    model_path
):
    """Infer the model name from the grandparent directory of the TMDL folder."""

    return (
        model_path
        .parent
        .parent
        .name
    )