from types import SimpleNamespace

import pytest

from src.screenshot_saver.services import capture_service as capture
from src.screenshot_saver.domain.area import Area


class FakeScreen:
    monitors = [{"left": -100, "top": 0, "width": 200, "height": 100}]

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def grab(self, monitor):
        self.grabbed = monitor
        return SimpleNamespace(rgb=b"pixels", size=(10, 20))


def test_capture_passes_coordinates_and_saves_png(tmp_path, monkeypatch):
    screen = FakeScreen()
    monkeypatch.setattr(capture.mss, "mss", lambda: screen)
    monkeypatch.setattr(capture.mss.tools, "to_png", lambda pixels, size: b"png")

    destination = capture.capture_to_directory(Area(-10, 0, 10, 20), tmp_path, "teste do arquivo")

    assert screen.grabbed == {"left": -10, "top": 0, "width": 10, "height": 20}
    assert destination.name == "000001_teste do arquivo.png"
    assert destination.read_bytes() == b"png"


def test_capture_rejects_area_outside_screen(tmp_path, monkeypatch):
    monkeypatch.setattr(capture.mss, "mss", FakeScreen)
    with pytest.raises(ValueError, match="fora da tela"):
        capture.capture_to_directory(Area(-101, 0, 10, 20), tmp_path)
    assert list(tmp_path.iterdir()) == []
