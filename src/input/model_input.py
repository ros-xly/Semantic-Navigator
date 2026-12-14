from pathlib import Path


def get_model_path():
    """Prompt for a local TMDL folder and return the entered path."""

    path = input(
        "\nEnter path to semantic model tables folder:\n"
    )

    return Path(
        path
    )