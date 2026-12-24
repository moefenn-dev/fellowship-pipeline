"""Measure the accuracy of the whole pipeline on new fictional forms.

Creates forms, adds a mistake to one form out of ten, runs the pipeline, then
compares every Excel box with the expected value and checks that each mistake,
and nothing else, is listed in the Issues sheet.

    python evaluate.py          # 1,000 forms
    python evaluate.py 100      # quicker
"""

import random
import sys
import tempfile
import time
from pathlib import Path

from openpyxl import load_workbook

from columns import SHEETS
from pipeline import run
from samples import make_candidate, write_form
from validate import validate

SEED = 2026  # not the seed of samples.py: these candidates were not used to write the code

# (sheet, column, wrong value)
MISTAKES = [
    ("Candidates", "Nationality", ""),
    ("Candidates", "Date of Birth", "31.02.1990"),
    ("Candidates", "Email", "name.example.com"),
    ("Candidates", "Mobile Phone", "12"),
    ("Languages", "Speak", ""),
    ("Education", "From", "13/2010"),
    ("Education", "To", "06/1950"),
    ("Employment", "From", "02/205"),
]


def evaluate(count, folder):
    rng = random.Random(SEED)
    expected = {name: [] for name in SHEETS}
    expected_issues = []

    for number in range(1, count + 1):
        data = make_candidate(number, rng)
        if number % 10 == 0:
            sheet, column, wrong = MISTAKES[number // 10 % len(MISTAKES)]
            row = data[sheet] if sheet == "Candidates" else data[sheet][0]
            row[column] = wrong
            expected_issues.append((row["Candidate ID"], sheet, column))
        write_form(data, folder)
        for name, content in validate(data)[0].items():
            rows = [content] if isinstance(content, dict) else content
            expected[name] += [[row[column] for column in SHEETS[name]] for row in rows]

    output = folder / "result.xlsx"
    start = time.perf_counter()
    _, not_read, _ = run(folder, output)
    seconds = time.perf_counter() - start

    workbook = load_workbook(output, read_only=True)
    found = {name: [["" if value is None else value for value in row]
                    for row in workbook[name].iter_rows(min_row=2, values_only=True)] for name in SHEETS}
    workbook.close()

    boxes = correct = 0
    for name in SHEETS:
        if name == "Issues":
            continue
        if len(found[name]) != len(expected[name]):
            print(f"{name}: {len(found[name])} rows instead of {len(expected[name])}")
        boxes += sum(len(row) for row in expected[name])
        correct += sum(a == b for f, e in zip(found[name], expected[name]) for a, b in zip(f, e))

    # Issues columns: Candidate ID, Source File, Sheet, Excel Row, Column, Value, Problem
    found_issues = [(row[0], row[2], row[4]) for row in found["Issues"]]
    missed = set(expected_issues) - set(found_issues)
    false_alarms = set(found_issues) - set(expected_issues)

    print(f"Forms:              {count} ({not_read} not read), in {seconds:.0f} seconds")
    print(f"Correct boxes:      {correct} of {boxes} ({correct / boxes:.2%})")
    print(f"Mistakes reported:  {len(expected_issues) - len(missed)} of {len(expected_issues)}")
    print(f"False alarms:       {len(false_alarms)}")
    for issue in sorted(missed):
        print("  missed:", *issue)
    for issue in sorted(false_alarms):
        print("  false alarm:", *issue)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temporary:
        evaluate(int(sys.argv[1]) if len(sys.argv) > 1 else 1000, Path(temporary))
