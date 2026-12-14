from pathlib import Path


def save_uploaded_files(
    uploaded_files
):
    """Write Streamlit upload objects to the shared temp_upload folder."""

    upload_folder = Path(
        "temp_upload"
    )

    upload_folder.mkdir(
        exist_ok=True
    )

    for file in uploaded_files:

        save_path = (
            upload_folder
            / file.name
        )

        with open(
            save_path,
            "wb"
        ) as output:

            output.write(
                file.getbuffer()
            )

    return upload_folder