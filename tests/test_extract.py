"""Check the extraction against the expected values saved with each sample form."""

import json
from pathlib import Path

import pytest

from extract import extract

SAMPLES = sorted(Path("samples").glob("*.pdf"))
IDENTITY_COLUMNS = [
    "Family Name", "First Name", "Date of Birth", "Place of Birth", "Nationality",
    "Marital Status", "Sex", "Permanent Address", "Permanent Telephone", "Present Address",
    "Present Telephone", "Mobile Phone", "Email", "Office Telephone", "Office Fax",
    "Emergency Contact", "Source File",
]


@pytest.mark.parametrize("pdf", SAMPLES, ids=lambda path: path.name)
def test_identity(pdf):
    expected = json.loads(pdf.with_suffix(".json").read_text(encoding="utf-8"))["Candidates"]
    found = extract(pdf)["Candidates"]
    for column in IDENTITY_COLUMNS:
        assert found[column] == expected[column], column
