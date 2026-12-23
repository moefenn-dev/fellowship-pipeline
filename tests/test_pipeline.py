"""Check the Excel workbook created from a folder of forms."""

import json
import shutil
from pathlib import Path

import pytest
from openpyxl import load_workbook

from columns import SHEETS
from pipeline import run
from samples import write_form
from validate import validate


def sheet_rows(workbook, name):
    """Return the rows of a sheet as dictionaries. Excel gives None for an empty box."""
    titles, *rows = workbook[name].iter_rows(values_only=True)
    return [dict(zip(titles, ["" if value is None else value for value in row])) for row in rows]


def test_samples_to_excel(tmp_path):
    output = tmp_path / "result.xlsx"
    assert run("samples", output) == (3, 0, 0)
    workbook = load_workbook(output)
    assert workbook.sheetnames == list(SHEETS)

    forms = [validate(json.loads(path.read_text(encoding="utf-8")))[0]
             for path in sorted(Path("samples").glob("*.json"))]
    assert sheet_rows(workbook, "Candidates") == [form["Candidates"] for form in forms]
    for name in ["Languages", "Education", "Residence Abroad", "Employment"]:
        assert sheet_rows(workbook, name) == [row for form in forms for row in form[name]]


def test_problems_are_reported(tmp_path):
    """An unreadable PDF does not stop the others, and issues point to the right Excel row."""
    folder = tmp_path / "forms"
    folder.mkdir()
    shutil.copy("samples/C0001.pdf", folder / "a.pdf")
    (folder / "b.pdf").write_bytes(b"this is not a PDF")
    data = json.loads(Path("samples/C0003.json").read_text(encoding="utf-8"))
    data["Employment"][0]["To"] = "02/205"
    data["Candidates"]["Preferred Field of Study"] = "=1+1"
    data["Candidates"]["Source File"] = "c.pdf"
    write_form(data, folder)

    output = tmp_path / "result.xlsx"
    assert run(folder, output) == (2, 1, 1)
    workbook = load_workbook(output)
    not_read, wrong_date = sheet_rows(workbook, "Issues")
    assert not_read["Source File"] == "b.pdf" and not_read["Problem"].startswith("Form not read")
    assert (wrong_date["Candidate ID"], wrong_date["Value"]) == ("C0003", "02/205")

    column = SHEETS["Employment"].index("To") + 1
    assert workbook["Employment"].cell(wrong_date["Excel Row"], column).value == "02/205"
    field = workbook["Candidates"].cell(3, SHEETS["Candidates"].index("Preferred Field of Study") + 1)
    assert (field.value, field.data_type) == ("=1+1", "s")  # text, not a formula


def test_empty_folder(tmp_path):
    with pytest.raises(SystemExit, match="No PDF found"):
        run(tmp_path, tmp_path / "result.xlsx")
