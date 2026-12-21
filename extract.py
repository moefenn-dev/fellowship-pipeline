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
    """Return the rows of one page, from top to bottom. A row is a list of box texts."""
    page = page.within_bbox((0, 0, page.width, page.height - FOOTER_HEIGHT))
    tables = page.find_tables()
    pieces = []  # (position on the page, rows)

    for table in tables:
        rows = [[clean(box) for box in row if box] for row in table.extract()]  # merged boxes come back as None
        pieces.append((table.bbox[1], [row for row in rows if row]))

    # Text outside the tables. pdfplumber skips tables made of a single box,
    # such as a section left alone at the bottom of a page.
    rest = page.filter(lambda obj: obj["object_type"] != "char"
                       or not any(inside(obj, table.bbox) for table in tables))
    for line in rest.extract_text_lines():
        pieces.append((line["top"], [[clean(line["text"])]]))

    pieces.sort(key=lambda piece: piece[0])
    return [row for _, rows in pieces for row in rows]


def read_rows(pdf_path):
    """Return all the rows of the form, page after page."""
    with pdfplumber.open(pdf_path) as pdf:
        return [row for page in pdf.pages for row in read_page(page)]


def as_text(rows):
    """Put all the rows on one line, to search for labels."""
    return clean(" ".join(box for row in rows for box in row))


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


def table_rows(rows, header, end):
    """Return the rows after the row that starts with `header`, until a row that starts with `end`."""
    start = next(i for i, row in enumerate(rows) if row[0].startswith(header)) + 1
    stop = next(i for i in range(start, len(rows)) if rows[i][0].startswith(end))
    return rows[start:stop]


def extract_education(rows, candidate_id):
    """Section 13: one row per degree."""
    columns = ["Institution", "From", "To", "Degree", "Main Course of Study"]
    return [{"Candidate ID": candidate_id, **dict(zip(columns, row))}
            for row in table_rows(rows, "NAME, PLACE AND COUNTRY", "14.")]


def extract_residence(rows, candidate_id):
    """Section 14: one row per stay abroad. A single 'None' box means no stay."""
    columns = ["Year", "Country", "Length of Stay"]
    return [{"Candidate ID": candidate_id, **dict(zip(columns, row))}
            for row in table_rows(rows, "YEAR", "15.") if len(row) == len(columns)]


# Labels inside each post of section 17, in order
POST_LABELS = [
    ("From", "FROM (MONTH/YEAR):"),
    ("To", "TO (MONTH/YEAR):"),
    ("Post Title", "EXACT TITLE OF YOUR POST:"),
    ("Employer", "NAME OF EMPLOYER:"),
    ("Type of Business", "TYPE OF BUSINESS:"),
    ("Employer Address", "ADDRESS OF EMPLOYER:"),
    ("Supervisor", "NAME OF SUPERVISOR:"),
    ("Duty Station", "DUTY STATION:"),
    ("Duties", "DESCRIPTION OF YOUR DUTIES:"),
]


def extract_employment(text, candidate_id):
    """Section 17: one row per post ("A. PRESENT POST", "B. PREVIOUS POST", ...)."""
    section = between(text, "17. EMPLOYMENT RECORD", "18. Preferred field of study")
    posts = re.split(r"\b[A-H]\. (?:PRESENT|PREVIOUS) POST\b", section)[1:]  # [0] is the section title
    employment = []
    for post in posts:
        answers = split_by_labels(post + " END", [label for _, label in POST_LABELS] + ["END"])
        row = {"Candidate ID": candidate_id}
        row.update({column: answers[label] for column, label in POST_LABELS})
        row["Duties"] = restore_lists(row["Duties"])
        employment.append(row)
    return employment


SKILLS = ["Read", "Write", "Speak", "Understand"]
LEVELS = ["Excellent", "Good", "Slight"]


def center(obj):
    return (obj["x0"] + obj["x1"]) / 2, (obj["top"] + obj["bottom"]) / 2


def is_crossed(box, lines):
    """A box is checked when a diagonal line is drawn inside it."""
    return any(abs(line["x1"] - line["x0"]) > 1 and abs(line["bottom"] - line["top"]) > 1
               and inside(line, (box["x0"] - 1, box["top"] - 1, box["x1"] + 1, box["bottom"] + 1))
               for line in lines)


def extract_languages(pdf_path, candidate_id):
    """Section 12: one row per language, with the checked level for each skill.

    Checkboxes are drawings, not text. The code finds the small squares,
    checks whether they are crossed, and uses their position: the column
    gives the skill and level, the row gives the language.
    """
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            words = page.extract_words()
            starts = [w for w in words if w["text"] == "KNOWLEDGE"]
            if not starts:
                continue
            top = starts[0]["bottom"]
            bottom = min((w["top"] for w in words if w["text"] == "13." and w["top"] > top), default=page.height)

            # The 12 level titles give the 12 columns, from left to right
            titles = sorted((w for w in words if w["text"] in LEVELS and top < w["top"] < bottom),
                            key=lambda w: w["x0"])
            if len(titles) != len(SKILLS) * len(LEVELS):
                raise ValueError(f"Expected 12 level titles in section 12, found {len(titles)}")
            columns = [(center(title)[0], skill, title["text"])
                       for title, skill in zip(titles, [s for s in SKILLS for _ in LEVELS])]
            first_column = titles[0]["x0"]

            # Small squares under the titles, grouped by line
            squares = [box for box in page.rects
                       if abs(box["width"] - box["height"]) < 1 and 5 < box["width"] < 15
                       and titles[0]["bottom"] < box["top"] < bottom]
            lines = {}
            for box in squares:
                lines.setdefault(round(box["top"]), []).append(box)

            languages = []
            for line_top, boxes in sorted(lines.items()):
                middle = center(boxes[0])[1]
                name = " ".join(w["text"] for w in words
                                if w["x1"] < first_column and w["top"] < middle < w["bottom"])
                if not name:
                    continue  # empty line on the form
                row = {"Candidate ID": candidate_id, "Language": name, **{skill: [] for skill in SKILLS}}
                for box in boxes:
                    if is_crossed(box, page.lines):
                        x = center(box)[0]
                        _, skill, level = min(columns, key=lambda column: abs(column[0] - x))
                        row[skill].append(level)
                # One level per skill; several crosses are kept, to be flagged later
                row.update({skill: ", ".join(row[skill]) for skill in SKILLS})
                languages.append(row)
            return languages
    raise ValueError("Section 12 (languages) not found")


def extract(pdf_path):
    """Return everything extracted so far from one form, sheet by sheet."""
    rows = read_rows(pdf_path)
    text = as_text(rows)
    candidate_id = Path(pdf_path).stem  # the file name, until the Excel export numbers the candidates
    candidate = {**extract_identity(text), **extract_open_questions(text), "Source File": Path(pdf_path).name}
    candidate["Mother Tongue"] = between(text, "Mother tongue:", "LANGUAGE")
    return {
        "Candidates": candidate,
        "Languages": extract_languages(pdf_path, candidate_id),
        "Education": extract_education(rows, candidate_id),
        "Residence Abroad": extract_residence(rows, candidate_id),
        "Employment": extract_employment(text, candidate_id),
    }


if __name__ == "__main__":
    for sheet, data in extract(sys.argv[1]).items():
        print(f"\n=== {sheet}")
        for row in [data] if isinstance(data, dict) else data:
            for column, value in row.items():
                print(f"{column:28} {value}")
            print()
