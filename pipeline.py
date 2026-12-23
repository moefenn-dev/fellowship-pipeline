"""Transcribe a folder of nomination forms (PDF) into one Excel workbook.

    python pipeline.py samples                      # creates output/fellowships.xlsx
    python pipeline.py my_forms output/june.xlsx    # another folder and file name
"""

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Alignment

from columns import SHEETS, create_workbook
from extract import extract
from validate import validate


def process_form(pdf_path):
    """Read and check one form. Return (data, issues, error); data is None if the form cannot be read."""
    try:
        return *validate(extract(pdf_path)), None
    except Exception as error:  # one bad file must not stop the other forms
        return None, [], f"{type(error).__name__}: {error}"


def add_row(sheet, values):
    """Write one row of text. Return its row number in the sheet."""
    number = sheet.max_row + 1
    for column, value in enumerate(values, 1):
        cell = sheet.cell(number, column)
        if isinstance(value, str):
            cell.value = ILLEGAL_CHARACTERS_RE.sub("", value)
            cell.data_type = "s"  # always text: an answer starting with "=" is not a formula
        else:
            cell.value = value
        cell.alignment = Alignment(vertical="top", wrap_text=True)
    return number


def run(folder, output):
    """Process every PDF of the folder. Return (forms read, forms not read, issues)."""
    pdfs = sorted(path for path in Path(folder).iterdir() if path.suffix.lower() == ".pdf")
    if not pdfs:
        raise SystemExit(f"No PDF found in {folder}")

    workbook = create_workbook()
    unread = issue_count = 0

    # Several forms are read at the same time; the results come back in order
    with ProcessPoolExecutor() as pool:
        for number, (pdf, result) in enumerate(zip(pdfs, pool.map(process_form, pdfs)), 1):
            data, issues, error = result
            candidate_id = f"C{number:04d}"

            if error:
                unread += 1
                add_row(workbook["Issues"], [candidate_id, pdf.name, "", "", "", "", f"Form not read. {error}"])
                continue

            excel_rows = {}  # (sheet, row of this candidate) -> row in the Excel sheet
            for sheet_name, content in data.items():
                rows = [content] if isinstance(content, dict) else content
                for position, row in enumerate(rows, 1):
                    row["Candidate ID"] = candidate_id
                    values = [row[column] for column in SHEETS[sheet_name]]
                    excel_rows[sheet_name, position] = add_row(workbook[sheet_name], values)

            for issue in issues:
                issue_count += 1
                add_row(workbook["Issues"], [candidate_id, pdf.name, issue["Sheet"],
                                             excel_rows[issue["Sheet"], issue["Row"]],
                                             issue["Column"], issue["Value"], issue["Problem"]])

    for sheet in workbook:
        sheet.auto_filter.ref = sheet.dimensions
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        workbook.save(output)
    except PermissionError:
        raise SystemExit(f"Cannot write {output}. If it is open in Excel, close it and try again.")
    return len(pdfs) - unread, unread, issue_count


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python pipeline.py FOLDER [OUTPUT.xlsx]")
    target = sys.argv[2] if len(sys.argv) > 2 else "output/fellowships.xlsx"
    read, not_read, to_check = run(sys.argv[1], target)
    print(f"{read} form(s) transcribed, {not_read} not read, {to_check} answer(s) to check")
    print(f"Created {target}")
