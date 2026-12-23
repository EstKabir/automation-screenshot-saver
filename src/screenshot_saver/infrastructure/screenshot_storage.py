import re
from pathlib import Path


_SCREENSHOT_NAME = re.compile(r"^([0-9]{6,})(?:_[^/\x00]+)?\.png$")


def validate_directory(directory: Path) -> None:
    if not directory.is_dir():
        raise ValueError("Selecione uma pasta existente.")


def validate_suffix(suffix: str) -> None:
    if "/" in suffix or "\x00" in suffix:
        raise ValueError("O sufixo não pode conter '/' ou o caractere nulo.")


def screenshot_paths(directory: Path) -> list[Path]:
    validate_directory(directory)
    screenshots = []
    for entry in directory.iterdir():
        match = _SCREENSHOT_NAME.fullmatch(entry.name)
        if entry.is_file() and match:
            screenshots.append((int(match.group(1)), entry.name, entry))
    return [entry for _, _, entry in sorted(screenshots)]


def next_number(directory: Path) -> int:
    validate_directory(directory)
    numbers = (
        int(match.group(1))
        for entry in directory.iterdir()
        if entry.is_file() and (match := _SCREENSHOT_NAME.fullmatch(entry.name))
    )
    return max(numbers, default=0) + 1


def save_png(directory: Path, image: bytes, suffix: str = "") -> Path:
    validate_suffix(suffix)
    number = next_number(directory)
    name_suffix = f"_{suffix}" if suffix else ""
    while True:
        destination = directory / f"{number:06d}{name_suffix}.png"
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
