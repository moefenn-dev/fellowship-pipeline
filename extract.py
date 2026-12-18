"""Read a nomination form (PDF) and extract its answers.

The form is made of tables. Each box starts with a printed label, such as
"4. Nationality", followed by the candidate's answer. The code finds the labels
and keeps the text between one label and the next.

    python extract.py samples/C0001.pdf
"""

import re
import sys
from pathlib import Path

import pdfplumber

# Labels of sections 1 to 11, in the order they appear on the form.
# None means the text is read but split later (sections 7 and 8).
IDENTITY_LABELS = [
    ("Family Name", "1. Family Name (Surname)"),
    ("First Name", "First name"),
    ("Date of Birth", "2. Date of Birth (day/month/year)"),
    ("Place of Birth", "3. Place of Birth"),
    ("Nationality", "4. Nationality"),
    ("Marital Status", "5. Marital Status"),
    ("Sex", "6. Sex"),
    (None, "7. Permanent Address"),
    (None, "8. Present Address"),
    ("Office Telephone", "9. Office Telephone No."),
    ("Office Fax", "10. Office Fax No."),
    ("Emergency Contact", "11. Name and address of person to be notified in case of emergency"),
    (None, "12. KNOWLEDGE OF LANGUAGES"),  # end of the identity part
]


def clean(text):
    """Put the text on one line, with single spaces."""
    return " ".join(text.split())


def read_form(pdf_path):
    """Return the text of every table box in the form, in reading order, on one line."""
    boxes = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            for table in page.extract_tables():
                for row in table:
                    boxes.extend(box for box in row if box)  # merged boxes come back as None
    return clean(" ".join(boxes))


def split_by_labels(text, labels):
    """Return {label: the text between this label and the next one}."""
    positions = []
    start = 0
    for label in labels:
        found = text.find(label, start)
        if found == -1:
            raise ValueError(f"Label not found: {label!r}")
        positions.append((label, found))
        start = found + len(label)

    answers = {}
    for (label, found), (_, next_found) in zip(positions, positions[1:]):
        answers[label] = text[found + len(label):next_found].strip()
    return answers


def phone(text):
    """'(+212 505 774079)' -> '+212 505 774079', and '()' -> ''."""
    return text.strip().strip("()").strip()


def between(text, before, after=None):
    """Return the part of text between two markers (or until the end)."""
    pattern = re.escape(before) + r"(.*?)" + (re.escape(after) if after else "$")
    match = re.search(pattern, text)
    return match.group(1).strip() if match else ""


def extract_identity(text):
    """Sections 1 to 11: identity and contact details."""
    answers = split_by_labels(text, [label for _, label in IDENTITY_LABELS])
    result = {column: answers[label] for column, label in IDENTITY_LABELS if column}

    result["Office Telephone"] = phone(result["Office Telephone"])
    result["Office Fax"] = phone(result["Office Fax"])

    # 7. Permanent address, then "Telephone No. (...)"
    permanent = answers["7. Permanent Address"]
    result["Permanent Address"] = between(permanent, "", "Telephone No.")
    result["Permanent Telephone"] = phone(between(permanent, "Telephone No."))

    # 8. Present address, then telephone, mobile and e-mail
    present = answers["8. Present Address"]
    result["Present Address"] = between(present, "", "Telephone No.")
    result["Present Telephone"] = phone(between(present, "Telephone No.", "Mobile Phone No."))
    result["Mobile Phone"] = phone(between(present, "Mobile Phone No.", "E-mail:"))
    result["Email"] = between(present, "E-mail:")
    return result


def extract(pdf_path):
    """Return everything extracted so far from one form."""
    text = read_form(pdf_path)
    return {"Candidates": {**extract_identity(text), "Source File": Path(pdf_path).name}}


if __name__ == "__main__":
    for column, value in extract(sys.argv[1])["Candidates"].items():
        print(f"{column:20} {value}")
