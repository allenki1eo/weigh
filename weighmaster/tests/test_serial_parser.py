"""Tests for XK3190-DS1 frame parsing."""
import pytest
from weighmaster.hardware.scale_reader import ScaleReader


@pytest.fixture
def reader():
    return ScaleReader.__new__(ScaleReader)


def test_stable_frame(reader):
    raw = b"WG0034260.00kgA\r"
    weight, stable, status = reader.parse_frame(raw)
    assert weight == 34260.0
    assert stable is True
    assert status == "stable"


def test_unstable_frame(reader):
    raw = b"WU0034260.00kgA\r"
    weight, stable, status = reader.parse_frame(raw)
    assert stable is False
    assert status == "unstable"


def test_overload_frame(reader):
    weight, stable, status = reader.parse_frame(b"OL\r")
    assert status == "overload"
    assert stable is False


def test_underload_frame(reader):
    weight, stable, status = reader.parse_frame(b"UL\r")
    assert status == "underload"


def test_zero_weight(reader):
    raw = b"WG0000000.00kgA\r"
    weight, stable, status = reader.parse_frame(raw)
    assert weight == 0.0


def test_bad_frame_raises(reader):
    with pytest.raises(ValueError):
        reader.parse_frame(b"BADDATA\r")
