import base64


def read_file_as_base64(file_path: str) -> str:
    """
    Reads a file and returns its content encoded in base64.

    Args:
        file_path (str): The path to the file.
    """
    with open(file_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def bytes_to_base64(data: bytes) -> str:
    return base64.b64encode(data).decode("utf-8")


def read_file(file_path: str) -> bytes:
    """
    Reads a file and returns its content as bytes.

    Args:
        file_path (str): The path to the file.
    """
    with open(file_path, "rb") as f:
        return f.read()
