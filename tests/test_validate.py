"""Check that good forms pass and that each kind of mistake is reported."""

import json
from pathlib import Path

import pytest

from extract import extract
from samples import write_form
from validate import validate

SAMPLES = sorted(Path("samples").glob("*.pdf"))


@pytest.fixture
def data():
    return json.loads(Path("samples/C0001.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("pdf", SAMPLES, ids=lambda path: path.name)
def test_good_forms_have_no_issues(pdf):
    assert validate(extract(pdf))[1] == []


def test_formats_are_cleaned(data):
    data["Candidates"]["Date of Birth"] = "07.12.1982"
    data["Education"][0]["From"] = "09/2007"
    cleaned, _ = validate(data)
    assert cleaned["Candidates"]["Date of Birth"] == "1982-12-07"
    assert cleaned["Education"][0]["From"] == "2007-09"
    assert data["Candidates"]["Date of Birth"] == "07.12.1982"  # the original is untouched


@pytest.mark.parametrize("sheet, column, value, problem", [
    ("Candidates", "Family Name", "", "Missing answer"),
    ("Candidates", "Date of Birth", "31.02.1990", "Not a valid date"),
    ("Candidates", "Date of Birth", "01.01.2020", "Unlikely age (under 18 or over 100)"),
    ("Candidates", "Date Signed", "01.01.2999", "Date in the future"),
    ("Candidates", "Email", "sofia.example.com", "Not a valid e-mail address"),
    ("Candidates", "Mobile Phone", "12", "Not a valid phone number"),
    ("Languages", "Read", "", "No box checked"),
    ("Languages", "Read", "Excellent, Good", "Several boxes checked"),
    ("Education", "To", "06/209", "Not a valid month/year"),
    ("Education", "To", "06/1999", "Ends before it starts"),
    ("Employment", "From", "13/2012", "Not a valid month/year"),
])
def test_mistakes_are_reported(data, sheet, column, value, problem):
    row = data[sheet] if sheet == "Candidates" else data[sheet][0]
    row[column] = value
    cleaned, issues = validate(data)
    assert [(i["Sheet"], i["Column"], i["Problem"]) for i in issues] == [(sheet, column, problem)]
    if problem.startswith("Not a valid"):  # kept as written, never corrected
        assert (cleaned[sheet] if sheet == "Candidates" else cleaned[sheet][0])[column] == value


def test_mistake_in_a_pdf(data, tmp_path):
    """From the PDF to the issue, with a three-digit year."""
    data["Employment"][0]["To"] = "02/205"
    _, issues = validate(extract(write_form(data, tmp_path)))
    assert [(i["Column"], i["Value"]) for i in issues] == [("To", "02/205")]
