"""Excel columns for the fellowship nomination forms.

Each key in SHEETS is an Excel sheet, and each list holds its column titles.
The numbers in the comments are the section numbers on the form.

Run this file to create an empty workbook: python columns.py
"""

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

SHEETS = {
    # One row per candidate
    "Candidates": [
        "Candidate ID",
        "Family Name",  # 1
        "First Name",  # 1
        "Date of Birth",  # 2
        "Place of Birth",  # 3
        "Nationality",  # 4
        "Marital Status",  # 5
        "Sex",  # 6
        "Permanent Address",  # 7
        "Permanent Telephone",  # 7
        "Present Address",  # 8
        "Present Telephone",  # 8
        "Mobile Phone",  # 8
        "Email",  # 8
        "Office Telephone",  # 9
        "Office Fax",  # 10
        "Emergency Contact",  # 11
        "Mother Tongue",  # 12
        "Memberships and Activities",  # 15
        "Publications",  # 16
        "Preferred Field of Study",  # 18
        "Practical Use of Experience",  # 19
        "Preferred Countries",  # 20
        "Regions Objected To",  # 21
        "Earliest Start Date",  # 22
        "Unavailable Periods",  # 23
        "Previous Fellowships",  # 24
        "Date Signed",  # 25
        "Source File",
    ],
    # The sheets below can have several rows per candidate
    "Languages": [  # 12
        "Candidate ID",
        "Language",
        "Read",
        "Write",
        "Speak",
        "Understand",
    ],
    "Education": [  # 13
        "Candidate ID",
        "Institution",
        "From",
        "To",
        "Degree",
        "Main Course of Study",
    ],
    "Residence Abroad": [  # 14
        "Candidate ID",
        "Year",
        "Country",
        "Length of Stay",
    ],
    "Employment": [  # 17
        "Candidate ID",
        "From",
        "To",
        "Post Title",
        "Employer",
        "Type of Business",
        "Employer Address",
        "Supervisor",
        "Duty Station",
        "Duties",
    ],
    # Answers to check by hand, found by validate.py
    "Issues": [
        "Candidate ID",
        "Source File",
        "Sheet",
        "Excel Row",
        "Column",
        "Value",
        "Problem",
    ],
}


def create_workbook():
    """Return a workbook with every sheet and its column titles, but no data."""
    workbook = Workbook()
    workbook.remove(workbook.active)  # remove the default empty sheet

    for sheet_name, columns in SHEETS.items():
        sheet = workbook.create_sheet(sheet_name)
        sheet.append(columns)
        sheet.freeze_panes = "A2"  # keep the titles visible when scrolling
        for cell in sheet[1]:
            cell.font = Font(bold=True)
            sheet.column_dimensions[cell.column_letter].width = len(cell.value) + 4

    return workbook


if __name__ == "__main__":
    path = Path("output") / "template.xlsx"
    path.parent.mkdir(exist_ok=True)
    create_workbook().save(path)
    print(f"Created {path}")
