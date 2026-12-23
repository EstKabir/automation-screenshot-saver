from pathlib import Path

import mss
import mss.tools

from ..domain.area import Area
from ..infrastructure.screenshot_storage import save_png


def capture_to_directory(area: Area, directory: Path, suffix: str = "") -> Path:
    with mss.mss() as screen:
        monitor = screen.monitors[0]
        bounds = Area(monitor["left"], monitor["top"], monitor["width"], monitor["height"])
        if not area.fits_within(bounds):
            raise ValueError("A área selecionada está fora da tela.")
        image = screen.grab(area.as_monitor())
        png = mss.tools.to_png(image.rgb, image.size)
    return save_png(directory, png, suffix)
