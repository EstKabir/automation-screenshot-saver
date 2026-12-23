from PySide6.QtCore import QSettings

from src.screenshot_saver.settings import Settings


def test_directory_persists(tmp_path, monkeypatch):
    class LocalSettings:
        Status = QSettings.Status

        def __new__(cls, *args):
            return QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)

    monkeypatch.setattr(
        "src.screenshot_saver.settings.QSettings",
        LocalSettings,
    )
    Settings().set_directory(tmp_path)
    assert Settings().last_directory() == str(tmp_path)
