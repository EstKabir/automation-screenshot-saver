import re
from pathlib import Path


_SCREENSHOT_NAME = re.compile(r"^([0-9]{6,})\.png$")


def validate_directory(directory: Path) -> None:
    if not directory.is_dir():
        raise ValueError("Selecione uma pasta existente.")


def next_number(directory: Path) -> int:
    validate_directory(directory)
    numbers = (
        int(match.group(1))
        for entry in directory.iterdir()
        if entry.is_file() and (match := _SCREENSHOT_NAME.fullmatch(entry.name))
    )
    return max(numbers, default=0) + 1


def save_png(directory: Path, image: bytes) -> Path:
    number = next_number(directory)
    while True:
        destination = directory / f"{number:06d}.png"
        try:
            file = destination.open("xb")
        except FileExistsError:
            number += 1
            continue
        try:
            with file:
                file.write(image)
        except OSError:
            destination.unlink(missing_ok=True)
            raise
        return destination
