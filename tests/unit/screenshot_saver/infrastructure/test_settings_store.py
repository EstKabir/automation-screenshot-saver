from PySide6.QtCore import QRect, QSettings

from src.screenshot_saver.infrastructure.settings_store import Settings


def test_directory_persists(tmp_path, monkeypatch):
    class LocalSettings:
        Status = QSettings.Status

        def __new__(cls, *args):
            return QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)

    monkeypatch.setattr(
        "src.screenshot_saver.infrastructure.settings_store.QSettings",
        LocalSettings,
    )
    Settings().set_directory(tmp_path)
    assert Settings().last_directory() == str(tmp_path)


def test_last_suffix_persists(tmp_path, monkeypatch):
    class LocalSettings:
        Status = QSettings.Status

        def __new__(cls, *args):
            return QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)

    monkeypatch.setattr(
        "src.screenshot_saver.infrastructure.settings_store.QSettings",
        LocalSettings,
    )
    Settings().set_last_suffix("último sufixo")

    assert Settings().last_suffix() == "último sufixo"


def test_selection_geometry_persists(tmp_path, monkeypatch):
    class LocalSettings:
        Status = QSettings.Status

        def __new__(cls, *args):
            return QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)

    monkeypatch.setattr(
        "src.screenshot_saver.infrastructure.settings_store.QSettings",
        LocalSettings,
    )
    geometry = QRect(123, 234, 456, 345)

    Settings().set_selection_geometry(geometry)

    assert Settings().last_selection_geometry() == geometry
