import pytest

from src.screenshot_saver.domain.area import Area


def test_area_validates_dimensions():
    with pytest.raises(ValueError):
        Area(0, 0, 0, 10)
    with pytest.raises(ValueError):
        Area(0, 0, 10, -1)


def test_area_with_negative_coordinates_fits_virtual_screen():
    bounds = Area(-1920, 0, 3840, 1080)
    assert Area(-100, 10, 200, 300).fits_within(bounds)
    assert not Area(-1921, 10, 200, 300).fits_within(bounds)
    assert not Area(1900, 10, 100, 300).fits_within(bounds)
