"""Clean the extracted answers and list the ones that look wrong.

Cleaning only changes the format: 07.12.1982 becomes 1982-12-07. An answer that
looks wrong, such as the date 02/205, is never corrected: it is kept as written
and added to the list of issues, so that a person can check it.

    python validate.py samples/C0001.pdf
"""

import copy
import re
import sys
from datetime import date, datetime

from extract import SKILLS, extract

REQUIRED = ["Family Name", "First Name", "Date of Birth", "Nationality", "Email", "Mother Tongue", "Date Signed"]
PHONES = ["Permanent Telephone", "Present Telephone", "Mobile Phone", "Office Telephone", "Office Fax"]
DAY_FORMATS = ["%d.%m.%Y", "%d/%m/%Y", "%d-%m-%Y"]
MONTH_FORMATS = ["%m/%Y", "%m.%Y", "%m-%Y"]


def parse(value, formats):
    """Return the date written in `value`, or None if it matches no format."""
    for date_format in formats:
        try:
            return datetime.strptime(value, date_format).date()
        except ValueError:
            pass
    return None


def check_candidate(candidate, add):
    """Clean and check the main sheet."""
    for column in REQUIRED:
        if not candidate[column]:
            add("Candidates", 1, column, "", "Missing answer")

    for column in ["Date of Birth", "Date Signed"]:
        value = candidate[column]
        if not value:
            continue
        day = parse(value, DAY_FORMATS)
        if day is None:
            add("Candidates", 1, column, value, "Not a valid date")
            continue
        candidate[column] = day.isoformat()
        if day > date.today():
            add("Candidates", 1, column, value, "Date in the future")
        elif column == "Date of Birth" and not 18 <= (date.today() - day).days / 365.25 <= 100:
            add("Candidates", 1, column, value, "Unlikely age (under 18 or over 100)")

    candidate["Email"] = candidate["Email"].lower()
    if candidate["Email"] and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s.]+", candidate["Email"]):
        add("Candidates", 1, "Email", candidate["Email"], "Not a valid e-mail address")

    for column in PHONES:
        value = candidate[column]
        digits = re.sub(r"[\s().-]", "", value)
        if value and not re.fullmatch(r"\+?\d{7,15}", digits):
            add("Candidates", 1, column, value, "Not a valid phone number")


def check_languages(languages, add):
    """Each skill needs exactly one checked level."""
    for number, row in enumerate(languages, 1):
        for skill in SKILLS:
            if not row[skill]:
                add("Languages", number, skill, "", "No box checked")
            elif "," in row[skill]:
                add("Languages", number, skill, row[skill], "Several boxes checked")


def check_periods(sheet, rows, add):
    """Clean and check the From and To months of education and employment."""
    for number, row in enumerate(rows, 1):
        months = {}
        for column in ["From", "To"]:
            value = row[column]
            if column == "To" and value.lower() == "present":
                continue
            months[column] = parse(value, MONTH_FORMATS)
            if not value:
                add(sheet, number, column, "", "Missing answer")
            elif months[column] is None:
                add(sheet, number, column, value, "Not a valid month/year")
            else:
                row[column] = months[column].strftime("%Y-%m")
        if months.get("From") and months.get("To") and months["To"] < months["From"]:
            add(sheet, number, "To", row["To"], "Ends before it starts")


def validate(data):
    """Return (cleaned data, issues). The original data is not modified."""
    data = copy.deepcopy(data)
    issues = []

    def add(sheet, row, column, value, problem):
        issues.append({"Source File": data["Candidates"]["Source File"], "Sheet": sheet, "Row": row,
                       "Column": column, "Value": value, "Problem": problem})

    check_candidate(data["Candidates"], add)
    check_languages(data["Languages"], add)
    check_periods("Education", data["Education"], add)
    check_periods("Employment", data["Employment"], add)
    return data, issues


if __name__ == "__main__":
    _, found = validate(extract(sys.argv[1]))
    print(f"{len(found)} issue(s) found")
    for issue in found:
        print(f"- {issue['Sheet']}, row {issue['Row']}, {issue['Column']}: {issue['Problem']} ({issue['Value'] or 'empty'})")
