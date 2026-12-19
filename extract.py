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


# Labels of sections 15, 16 and 18 to 25. Section 17 (employment) sits in between:
# its title marks the end of section 16.
OPEN_QUESTION_LABELS = [
    ("Memberships and Activities",
     "15. Membership in professional societies and activities in civic, public or international affairs"),
    ("Publications", "16. Significant publications you have written"),
    (None, "17. EMPLOYMENT RECORD"),
    ("Preferred Field of Study", "18. Preferred field of study"),
    ("Practical Use of Experience", "19. Practical use you will make of your experience after the fellowship"),
    ("Preferred Countries", "20. Preferred country (ies) of destination"),
    ("Regions Objected To", "21. Would you object to serving in any region of the world? If so, indicate which"),
    ("Earliest Start Date", "22. Earliest date you could start if awarded a fellowship"),
    ("Unavailable Periods",
     "23. Is there any specific period you cannot be absent from your employment and/or home country?"),
    ("Previous Fellowships", "24. Fellowships or scholarships previously awarded, now held or applied for"),
    (None, "25. I certify"),
    ("Date Signed", "DATE (day, month, year)"),
    (None, "SIGNATURE OF CANDIDATE"),
]


def clean(text):
    """Put the text on one line, with single spaces."""
    return " ".join(text.split())


FOOTER_HEIGHT = 35  # points at the bottom of each page, ignored (page numbers)


def inside(obj, bbox):
    x0, top, x1, bottom = bbox
    return x0 <= obj["x0"] and obj["x1"] <= x1 and top <= obj["top"] and obj["bottom"] <= bottom


def read_page(page):
    """Return (position, text) pieces for one page, from top to bottom."""
    page = page.within_bbox((0, 0, page.width, page.height - FOOTER_HEIGHT))
    tables = page.find_tables()
    pieces = []

    # Tables: one piece per table, its boxes in reading order
    for table in tables:
        boxes = [box for row in table.extract() for box in row if box]  # merged boxes come back as None
        pieces.append((table.bbox[1], " ".join(boxes)))

    # Text outside the tables. pdfplumber skips tables made of a single box,
    # such as a section left alone at the bottom of a page.
    rest = page.filter(lambda obj: obj["object_type"] != "char"
                       or not any(inside(obj, table.bbox) for table in tables))
    for line in rest.extract_text_lines():
        pieces.append((line["top"], line["text"]))

    return sorted(pieces, key=lambda piece: piece[0])


def read_form(pdf_path):
    """Return all the text of the form, in reading order, on one line."""
    with pdfplumber.open(pdf_path) as pdf:
        pieces = [text for page in pdf.pages for _, text in read_page(page)]
    return clean(" ".join(pieces))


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


def restore_lists(text):
    """Put each item of a numbered list on its own line: '1. A 2. B' -> '1. A\n2. B'."""
    return re.sub(r" (?=\d{1,2}\. )", "\n", text)


def extract_open_questions(text):
    """Sections 15, 16 and 18 to 25: answers written in the candidate's own words."""
    answers = split_by_labels(text, [label for _, label in OPEN_QUESTION_LABELS])
    return {column: restore_lists(answers[label]) for column, label in OPEN_QUESTION_LABELS if column}


def extract(pdf_path):
    """Return everything extracted so far from one form."""
    text = read_form(pdf_path)
    candidate = {**extract_identity(text), **extract_open_questions(text), "Source File": Path(pdf_path).name}
    return {"Candidates": candidate}


if __name__ == "__main__":
    for column, value in extract(sys.argv[1])["Candidates"].items():
        print(f"{column:28} {value}")
