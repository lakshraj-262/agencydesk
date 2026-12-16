from pathlib import Path

from app.core.config import settings


def get_storage_directory() -> Path:
    directory = Path(settings.FILE_STORAGE_DIR).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def save_file(storage_key: str, content: bytes):
    directory = get_storage_directory()
    destination = directory / storage_key

    destination.write_bytes(content)

    return destination


def read_file(storage_key: str) -> bytes:
    directory = get_storage_directory()
    destination = (directory / storage_key).resolve()

    if destination.parent != directory:
        raise ValueError("Invalid storage key")

    return destination.read_bytes()


def delete_file(storage_key: str):
    directory = get_storage_directory()
    destination = (directory / storage_key).resolve()

    if destination.parent == directory and destination.exists():
        destination.unlink()