from pathlib import Path


def get_latest_excel():
    """Return the most recently modified workbook in the outputs folder."""

    output_folder = Path(
        "outputs"
    )

    files = list(
        output_folder.glob(
            "*.xlsx"
        )
    )

    if not files:

        raise Exception(
            "No Excel files found."
        )

    files.sort(
        key=lambda x: x.stat().st_mtime,
        reverse=True
    )

    return files[0]