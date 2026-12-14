import traceback


def handle_error(
    error
):
    """Print a processing error and its traceback to standard output."""

    print(
        "\nPROCESSING FAILED\n"
    )

    print(
        str(error)
    )

    print(
        "\nFULL TRACEBACK\n"
    )

    traceback.print_exc()