import tempfile
import zipfile
from pathlib import Path

from ..infrastructure.screenshot_storage import validate_directory


EXPORT_FILENAME = "screenshot-saver-export.zip"


def export_directory_to_zip(directory: Path) -> Path:
    validate_directory(directory)
    destination = directory / EXPORT_FILENAME
    with tempfile.NamedTemporaryFile(
        dir=directory, prefix=".screenshot-saver-export-", suffix=".zip", delete=False
    ) as temporary_file:
        temporary_path = Path(temporary_file.name)

    try:
        with zipfile.ZipFile(
            temporary_path, "w", compression=zipfile.ZIP_DEFLATED
        ) as archive:
            for entry in directory.rglob("*"):
                if entry == destination or entry == temporary_path:
                    continue
                relative_path = entry.relative_to(directory).as_posix()
                if entry.is_dir():
                    archive.writestr(f"{relative_path}/", "")
                elif entry.is_file():
                    archive.write(entry, relative_path)
        temporary_path.replace(destination)
    finally:
        temporary_path.unlink(missing_ok=True)

    return destination
