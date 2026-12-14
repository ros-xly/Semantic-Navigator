def validate_model_path(
    model_path
):
    """Require at least one top-level TMDL file in the supplied model folder."""

    tmdl_files = list(
        model_path.glob(
            "*.tmdl"
        )
    )

    if len(
        tmdl_files
    ) == 0:

        raise Exception(
            "No TMDL files found."
        )

    return True