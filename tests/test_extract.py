"""Check the extraction against the expected values saved with each sample form."""

import json
from pathlib import Path

import pytest

from columns import SHEETS
from extract import extract

SAMPLES = sorted(Path("samples").glob("*.pdf"))
NOT_EXTRACTED_YET = {"Candidate ID", "Mother Tongue"}


def expected_values(pdf):
    return json.loads(pdf.with_suffix(".json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("pdf", SAMPLES, ids=lambda path: path.name)
def test_candidate_columns(pdf):
    expected = expected_values(pdf)["Candidates"]
    found = extract(pdf)["Candidates"]
    assert set(found) == set(SHEETS["Candidates"]) - NOT_EXTRACTED_YET
    for column, value in found.items():
        assert value == expected[column], column
