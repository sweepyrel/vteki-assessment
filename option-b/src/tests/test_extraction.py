import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SRC_DIR))

from extraction import extract_deadline


def test_extract_within_24_hours():
    assert extract_deadline(
        "Security incidents must be reported within 24 hours."
    ) == "within 24 hours"


def test_extract_working_days_before():
    assert extract_deadline(
        "Employees must submit requests at least three working days before the intended date."
    ) == "at least three working days before"


def test_extract_once_every_six_months():
    assert extract_deadline(
        "Employees should review materials once every six months."
    ) == "once every six months"


def test_extract_at_least_annually():
    assert extract_deadline(
        "Managers must review vendor performance at least annually."
    ) == "at least annually"


def test_extract_immediately():
    assert extract_deadline(
        "Suspected breaches must be reported immediately."
    ) == "immediately"