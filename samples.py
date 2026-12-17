"""Create sample nomination forms filled with fictional candidates.

The layout follows the 25 sections of the real form, so the extraction code
can be tested without any real personal data. For each form, a JSON file holds
the expected values, to check the extraction later.

    python samples.py              # 3 forms in samples/ (published)
    python samples.py 1000 data    # 1,000 forms in data/ (not published)
"""

import json
import random
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Flowable, KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

rl_config.invariant = 1  # same input, same PDF bytes (no timestamps)

# ---------------------------------------------------------------------------
# Fictional data
# ---------------------------------------------------------------------------

# Country, nationality, cities, mother tongue, phone code
COUNTRIES = [
    ("Kenya", "Kenyan", ["Nairobi", "Mombasa", "Kisumu"], "Swahili", "+254"),
    ("Brazil", "Brazilian", ["Sao Paulo", "Recife", "Curitiba"], "Portuguese", "+55"),
    ("India", "Indian", ["Pune", "Chennai", "Jaipur"], "Hindi", "+91"),
    ("Morocco", "Moroccan", ["Rabat", "Fes", "Agadir"], "Arabic", "+212"),
    ("Viet Nam", "Vietnamese", ["Hanoi", "Da Nang", "Hue"], "Vietnamese", "+84"),
    ("Mexico", "Mexican", ["Puebla", "Merida", "Oaxaca"], "Spanish", "+52"),
    ("Nigeria", "Nigerian", ["Lagos", "Ibadan", "Enugu"], "Yoruba", "+234"),
    ("Indonesia", "Indonesian", ["Bandung", "Surabaya", "Medan"], "Indonesian", "+62"),
    ("Senegal", "Senegalese", ["Dakar", "Thies", "Saint-Louis"], "Wolof", "+221"),
    ("Nepal", "Nepali", ["Kathmandu", "Pokhara", "Lalitpur"], "Nepali", "+977"),
    ("Tunisia", "Tunisian", ["Tunis", "Sfax", "Sousse"], "Arabic", "+216"),
    ("Colombia", "Colombian", ["Medellin", "Cali", "Cartagena"], "Spanish", "+57"),
    ("Ghana", "Ghanaian", ["Accra", "Kumasi", "Tamale"], "Twi", "+233"),
    ("Philippines", "Filipino", ["Cebu", "Davao", "Iloilo"], "Filipino", "+63"),
    ("Ukraine", "Ukrainian", ["Lviv", "Odesa", "Kharkiv"], "Ukrainian", "+380"),
    ("Mongolia", "Mongolian", ["Ulaanbaatar", "Darkhan", "Erdenet"], "Mongolian", "+976"),
]
FIRST_NAMES = {
    "Female": ["Amina", "Lucia", "Priya", "Mei", "Grace", "Leila", "Ana", "Nadia",
               "Sofia", "Fatou", "Ines", "Maya", "Olena", "Rosa", "Yasmin", "Zara"],
    "Male": ["Daniel", "Omar", "Ravi", "Minh", "Samuel", "Karim", "Diego", "Tariq",
             "Lucas", "Moussa", "Andrei", "Kofi", "Arjun", "Mateo", "Youssef", "Tenzin"],
}
LAST_NAMES = ["Okoro", "Silva", "Sharma", "Nguyen", "Mensah", "Haddad", "Torres", "Rahman",
              "Diallo", "Kovalenko", "Santos", "Mwangi", "Gurung", "Benali", "Reyes", "Batbayar"]
STREETS = ["Garden", "Market", "River", "Station", "Cedar", "Hill", "Lake", "Park"]
FIELDS = ["Internet Governance", "Digital Inclusion", "Cybersecurity Policy", "AI Governance",
          "Data Protection", "Open Data", "Digital Public Infrastructure", "Online Child Safety"]
UNIVERSITIES = ["National University of {city}", "{city} Institute of Technology",
                "University of {city}", "{city} School of Public Policy"]
DEGREES = [("Bachelor of Science", "Computer Science"), ("Bachelor of Arts", "Political Science"),
           ("Bachelor of Laws", "Law"), ("Master of Arts", "International Relations"),
           ("Master of Science", "Information Systems"), ("Master", "Public Administration"),
           ("Doctor of Philosophy", "Communication Studies")]
EMPLOYERS = [("Ministry of Digital Affairs", "Government"), ("National Telecom Regulator", "Regulation"),
             ("Open Web Foundation", "Non-profit"), ("City Data Lab", "Research"),
             ("Bright Networks Ltd", "Telecommunications"), ("Civic Tech Hub", "Civil society")]
POSTS = ["Policy Officer", "Research Assistant", "Project Coordinator", "Legal Adviser",
         "Data Analyst", "Programme Manager", "Consultant", "Deputy Director"]
DUTIES = ["Draft policy briefs on {field}.", "Coordinate national consultations with stakeholders.",
          "Analyse survey data and prepare reports.", "Organise workshops and training sessions.",
          "Represent the organisation at regional meetings.", "Review draft laws and regulations."]
LEVELS = ["Excellent", "Good", "Slight"]
SKILLS = ["Read", "Write", "Speak", "Understand"]
OTHER_LANGUAGES = ["English", "French", "Spanish", "Arabic", "Russian", "Chinese", "Portuguese"]


def make_candidate(number, rng):
    """Return one fictional candidate, with the same sheets and columns as columns.py."""
    country, nationality, cities, mother_tongue, code = rng.choice(COUNTRIES)
    sex = rng.choice(["Female", "Male"])
    first, last = rng.choice(FIRST_NAMES[sex]), rng.choice(LAST_NAMES)
    birth_year = rng.randint(1975, 2001)
    home, current = rng.choice(cities), rng.choice(cities)
    field = rng.choice(FIELDS)
    candidate_id = f"C{number:04d}"

    def phone():
        return f"{code} {rng.randint(100, 999)} {rng.randint(100000, 999999)}"

    def address(city):
        return f"{rng.randint(1, 250)} {rng.choice(STREETS)} Street, {city}, {country}"

    # Languages: the mother tongue is excellent; other languages vary
    languages = []
    for language in [mother_tongue] + rng.sample(OTHER_LANGUAGES, rng.randint(1, 3)):
        if language in [row["Language"] for row in languages]:
            continue
        levels = ["Excellent"] * 4 if language == mother_tongue else [rng.choice(LEVELS) for _ in SKILLS]
        languages.append({"Candidate ID": candidate_id, "Language": language, **dict(zip(SKILLS, levels))})

    # Education: most recent degree first
    education, year = [], birth_year + 18
    for degree, course in sorted(rng.sample(DEGREES, rng.randint(1, 3)), key=DEGREES.index):
        length = 4 if degree.startswith("Bachelor") else rng.randint(2, 4)
        city = rng.choice(cities)
        education.append({"Candidate ID": candidate_id,
                          "Institution": rng.choice(UNIVERSITIES).format(city=city),
                          "From": f"09/{year}", "To": f"06/{year + length}",
                          "Degree": degree, "Main Course of Study": course})
        year += length
    education.reverse()

    # Residence abroad: zero to two stays
    residence = []
    for _ in range(rng.randint(0, 2)):
        other = rng.choice([c for c in COUNTRIES if c[0] != country])
        start = rng.randint(birth_year + 18, 2022)
        years = rng.randint(1, 3)
        residence.append({"Candidate ID": candidate_id, "Year": f"{start}-{start + years}",
                          "Country": f"{other[0]}, {rng.choice(other[2])}",
                          "Length of Stay": f"{years} year{'s' if years > 1 else ''}"})

    # Employment: present post first, then previous posts
    employment, end = [], None  # end = (year, month) when the more recent post began, minus one month
    for _ in range(rng.randint(1, 4)):
        year = rng.randint(max(birth_year + 23, 2010), 2025) if end is None else end[0] - rng.randint(1, 4)
        if year < birth_year + 21:
            break
        month = rng.randint(1, 12)
        employer, business = rng.choice(EMPLOYERS)
        employment.append({"Candidate ID": candidate_id,
                           "From": f"{month:02d}/{year}",
                           "To": "Present" if end is None else f"{end[1]:02d}/{end[0]}",
                           "Post Title": rng.choice(POSTS), "Employer": employer,
                           "Type of Business": business,
                           "Employer Address": f"{rng.randint(1, 99)} Main Avenue, {rng.choice(cities)}, {country}",
                           "Supervisor": f"{rng.choice(FIRST_NAMES[rng.choice(['Female', 'Male'])])} {rng.choice(LAST_NAMES)}",
                           "Duty Station": country,
                           "Duties": "\n".join(f"{i}. {d.format(field=field.lower())}" for i, d in
                                               enumerate(rng.sample(DUTIES, rng.randint(1, 3)), 1))})
        end = (year, month - 1) if month > 1 else (year - 1, 12)

    destinations = rng.sample(["Geneva, Switzerland", "Nairobi, Kenya", "Vienna, Austria",
                               "Bangkok, Thailand", "New York, United States"], rng.randint(1, 3))
    candidate = {
        "Candidate ID": candidate_id,
        "Family Name": last,
        "First Name": first,
        "Date of Birth": f"{rng.randint(1, 28):02d}.{rng.randint(1, 12):02d}.{birth_year}",
        "Place of Birth": f"{home}, {country}",
        "Nationality": nationality,
        "Marital Status": rng.choice(["Single", "Married", "Divorced", "Widowed"]),
        "Sex": sex,
        "Permanent Address": address(home),
        "Permanent Telephone": phone(),
        "Present Address": address(current),
        "Present Telephone": rng.choice(["", phone()]),
        "Mobile Phone": phone(),
        "Email": f"{first}.{last}{rng.randint(1, 99)}@example.com".lower(),
        "Office Telephone": rng.choice(["", phone()]),
        "Office Fax": rng.choice(["", "", phone()]),
        "Emergency Contact": f"{rng.choice(FIRST_NAMES[rng.choice(['Female', 'Male'])])} {last}, Mobile: {phone()}",
        "Mother Tongue": mother_tongue,
        "Memberships and Activities": rng.choice(["None", f"Member of the {country} Internet Society chapter",
                                                  "Volunteer at a local digital literacy programme"]),
        "Publications": rng.choice(["None", f"1. Notes on {field} in {country}, 2021",
                                    f"1. {field}: a policy review, 2019\n2. Youth and the Internet in {country}, 2023"]),
        "Preferred Field of Study": field,
        "Practical Use of Experience": (
            f"After the fellowship, I plan to share what I learn about {field.lower()} with colleagues in {country}. "
            f"I want to help organise national discussions and contribute to policy recommendations."),
        "Preferred Countries": "\n".join(f"{i}. {d}" for i, d in enumerate(destinations, 1)),
        "Regions Objected To": rng.choice(["No", "No objection"]),
        "Earliest Start Date": rng.choice(["Immediately after selection", "01/03/2027", "As soon as my visa is ready"]),
        "Unavailable Periods": rng.choice(["No", "No specific period", "December, for family reasons"]),
        "Previous Fellowships": rng.choice(["None", f"National scholarship for my studies in {country}"]),
        "Date Signed": f"{rng.randint(1, 28):02d}.{rng.randint(1, 3):02d}.2026",
        "Source File": f"{candidate_id}.pdf",
    }
    return {"Candidates": candidate, "Languages": languages, "Education": education,
            "Residence Abroad": residence, "Employment": employment}


# ---------------------------------------------------------------------------
# PDF layout
# ---------------------------------------------------------------------------

LABEL = ParagraphStyle("label", fontName="Helvetica", fontSize=7.5, leading=9)
VALUE = ParagraphStyle("value", fontName="Helvetica-Bold", fontSize=9, leading=11)
TITLE = ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=14, alignment=1, spaceAfter=4)
WIDTH = A4[0] - 30 * mm


class CheckBox(Flowable):
    """A small square, crossed when checked, like on the real form."""

    def __init__(self, checked):
        super().__init__()
        self.checked, self.width, self.height, self.hAlign = checked, 3 * mm, 3 * mm, "CENTER"

    def draw(self):
        canvas = self.canv
        canvas.rect(0, 0, self.width, self.height)
        if self.checked:
            canvas.line(0, 0, self.width, self.height)
            canvas.line(0, self.height, self.width, 0)


def text(value, style=VALUE):
    return Paragraph(escape(value).replace("\n", "<br/>"), style)


def cell(label, value):
    """A form box: small label on top, answer below."""
    return [text(label, LABEL), text(value)]


def box(rows, widths, extra_style=()):
    table = Table(rows, colWidths=[WIDTH * w for w in widths])
    table.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.6, colors.black),
                               ("VALIGN", (0, 0), (-1, -1), "TOP"), *extra_style]))
    return table


def form_pages(data):
    c = data["Candidates"]
    story = [text("FELLOWSHIP NOMINATION FORM", TITLE),
             text("PERSONAL HISTORY  -  SAMPLE WITH FICTIONAL DATA", ParagraphStyle("s", parent=LABEL, alignment=1)),
             Spacer(1, 4 * mm)]

    story.append(box([
        [cell("1. Family Name (Surname)", c["Family Name"]), "", cell("First name", c["First Name"]), ""],
        [cell("2. Date of Birth (day/month/year)", c["Date of Birth"]), cell("3. Place of Birth", c["Place of Birth"]),
         cell("4. Nationality", c["Nationality"]),
         [*cell("5. Marital Status", c["Marital Status"]), *cell("6. Sex", c["Sex"])]],
        [cell("7. Permanent Address", f"{c['Permanent Address']}\nTelephone No. ({c['Permanent Telephone']})"),
         cell("8. Present Address", f"{c['Present Address']}\nTelephone No. ({c['Present Telephone']})\n"
                                    f"Mobile Phone No. ({c['Mobile Phone']})\nE-mail: {c['Email']}"), "",
         [*cell("9. Office Telephone No.", f"({c['Office Telephone']})"),
          *cell("10. Office Fax No.", f"({c['Office Fax']})")]],
        [cell("11. Name and address of person to be notified in case of emergency", c["Emergency Contact"]), "", "", ""],
    ], [0.25, 0.25, 0.25, 0.25], [("SPAN", (0, 0), (1, 0)), ("SPAN", (2, 0), (3, 0)),
                                  ("SPAN", (1, 2), (2, 2)), ("SPAN", (0, 3), (3, 3))]))

    # 12. Languages: one row per language, 3 boxes per skill
    header = [text(f"12. KNOWLEDGE OF LANGUAGES. Mother tongue: {c['Mother Tongue']}", LABEL)] + [""] * 12
    skills = [text("LANGUAGE", LABEL)] + [x for s in SKILLS for x in (text(s.upper(), LABEL), "", "")]
    levels = [""] + [text(level, ParagraphStyle("l", parent=LABEL, fontSize=5.5, leading=7)) for _ in SKILLS for level in LEVELS]
    rows = [header, skills, levels] + [
        [text(row["Language"])] + [CheckBox(row[s] == level) for s in SKILLS for level in LEVELS]
        for row in data["Languages"]]
    story.append(box(rows, [0.16] + [0.07] * 12,
                     [("SPAN", (0, 0), (-1, 0)), ("SPAN", (0, 1), (0, 2)),
                      *[("SPAN", (1 + 3 * i, 1), (3 + 3 * i, 1)) for i in range(4)],
                      ("ALIGN", (1, 1), (-1, -1), "CENTER"), ("VALIGN", (1, 3), (-1, -1), "MIDDLE")]))

    # 13. Education and 14. Residence abroad
    story.append(box([[text("13. EDUCATION. Give full details, with exact titles of degrees.", LABEL)] + [""] * 4,
                      [text(h, LABEL) for h in ["NAME, PLACE AND COUNTRY", "FROM (Month/Year)", "TO (Month/Year)",
                                                "DEGREES AND DISTINCTIONS", "MAIN COURSE OF STUDY"]]]
                     + [[text(r[k]) for k in ["Institution", "From", "To", "Degree", "Main Course of Study"]]
                        for r in data["Education"]],
                     [0.32, 0.12, 0.12, 0.22, 0.22], [("SPAN", (0, 0), (-1, 0))]))
    story.append(box([[text("14. Residence in foreign countries related to professional or study interests", LABEL), "", ""],
                      [text(h, LABEL) for h in ["YEAR", "COUNTRY", "LENGTH OF STAY"]]]
                     + [[text(r[k]) for k in ["Year", "Country", "Length of Stay"]] for r in data["Residence Abroad"]]
                     + ([[text("None"), "", ""]] if not data["Residence Abroad"] else []),
                     [0.25, 0.45, 0.30], [("SPAN", (0, 0), (-1, 0))]))

    story.append(box([[cell("15. Membership in professional societies and activities in civic, public or "
                            "international affairs", c["Memberships and Activities"])],
                      [cell("16. Significant publications you have written", c["Publications"])]], [1]))

    # 17. Employment: one box per post
    story.append(Spacer(1, 2 * mm))
    story.append(text("17. EMPLOYMENT RECORD. Starting with your present post, give complete information.", LABEL))
    for i, job in enumerate(data["Employment"]):
        title = "A. PRESENT POST" if i == 0 else f"{'BCDEFGH'[i - 1]}. PREVIOUS POST"
        story.append(KeepTogether(box([
            [text(title, LABEL), "", ""],
            [cell("FROM (MONTH/YEAR):", job["From"]), cell("TO (MONTH/YEAR):", job["To"]),
             cell("EXACT TITLE OF YOUR POST:", job["Post Title"])],
            [cell("NAME OF EMPLOYER:", job["Employer"]), "", cell("TYPE OF BUSINESS:", job["Type of Business"])],
            [cell("ADDRESS OF EMPLOYER:", job["Employer Address"]), "",
             [*cell("NAME OF SUPERVISOR:", job["Supervisor"]), *cell("DUTY STATION:", job["Duty Station"])]],
            [cell("DESCRIPTION OF YOUR DUTIES:", job["Duties"]), "", ""],
        ], [0.25, 0.25, 0.50], [("SPAN", (0, 0), (-1, 0)), ("SPAN", (0, 2), (1, 2)),
                                ("SPAN", (0, 3), (1, 3)), ("SPAN", (0, 4), (-1, 4))])))

    story.append(Spacer(1, 2 * mm))
    story.append(box([[cell(label, c[key])] for label, key in [
        ("18. Preferred field of study", "Preferred Field of Study"),
        ("19. Practical use you will make of your experience after the fellowship", "Practical Use of Experience"),
        ("20. Preferred country (ies) of destination", "Preferred Countries"),
        ("21. Would you object to serving in any region of the world? If so, indicate which", "Regions Objected To"),
        ("22. Earliest date you could start if awarded a fellowship", "Earliest Start Date"),
        ("23. Is there any specific period you cannot be absent from your employment and/or home country?",
         "Unavailable Periods"),
        ("24. Fellowships or scholarships previously awarded, now held or applied for", "Previous Fellowships"),
    ]], [1]))

    story.append(box([
        [text("25. I certify that my answers are true, complete and correct. If selected, I undertake to follow "
              "the rules of the fellowship programme.", LABEL), "", "", ""],
        [text("DATE (day, month, year)", LABEL), text(c["Date Signed"]), text("SIGNATURE OF CANDIDATE", LABEL),
         text(f"{c['First Name']} {c['Family Name']}", ParagraphStyle("sig", parent=VALUE, fontName="Helvetica-Oblique"))],
    ], [0.2, 0.3, 0.2, 0.3], [("SPAN", (0, 0), (-1, 0))]))
    return story


def footer(canvas, doc):
    canvas.setFont("Helvetica", 7)
    canvas.drawCentredString(A4[0] / 2, 8 * mm, f"Sample form with fictional data  -  page {doc.page}")


def write_form(data, folder):
    path = folder / data["Candidates"]["Source File"]
    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm,
                            topMargin=15 * mm, bottomMargin=15 * mm, title="Sample fellowship nomination form")
    doc.build(form_pages(data), onFirstPage=footer, onLaterPages=footer)
    path.with_suffix(".json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


if __name__ == "__main__":
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    folder = Path(sys.argv[2] if len(sys.argv) > 2 else "samples")
    folder.mkdir(exist_ok=True)
    rng = random.Random(42)  # fixed seed: the same candidates every time
    for number in range(1, count + 1):
        write_form(make_candidate(number, rng), folder)
    print(f"Created {count} forms in {folder}/")
