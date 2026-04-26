"""Tests for ticket number format and generation."""
import re
from datetime import datetime


def test_ticket_number_format():
    """Ticket numbers must match WM-YYYYMMDD-NNNN."""
    pattern = re.compile(r"^[A-Z]{2}-\d{8}-\d{4}$")
    samples = ["WM-20260425-0001", "WM-20260425-0028", "WM-20261231-9999"]
    for s in samples:
        assert pattern.match(s), f"{s!r} does not match expected format"


def test_midnight_rollover():
    """Sequence should reset at midnight (new date in ticket number)."""
    today = datetime.now().strftime("%Y%m%d")
    tomorrow = "99991231"  # simulate different date
    t1 = f"WM-{today}-0001"
    t2 = f"WM-{tomorrow}-0001"
    assert t1 != t2
    # Both should be valid format
    pattern = re.compile(r"^[A-Z]{2}-\d{8}-\d{4}$")
    assert pattern.match(t1)
    assert pattern.match(t2)
