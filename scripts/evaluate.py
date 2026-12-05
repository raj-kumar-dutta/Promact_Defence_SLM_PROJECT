"""Run deterministic software-level checks over the bundled synthetic 100-item test set."""
import csv, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.acronyms import expand_acronyms
p=Path(__file__).resolve().parents[1]/"data"/"test_set_100.csv"
rows=list(csv.DictReader(p.open(encoding="utf-8")))
correct=0
for row in rows:
    found=expand_acronyms(row["input_text"])
    match=any(x["term"].lower()==row["expected_acronym"].lower() and x["expansion"]==row["expected_expansion"] for x in found)
    correct += int(match)
print(f"Rows: {len(rows)}")
print(f"Glossary exact-match accuracy on synthetic templated set: {correct/len(rows):.3f}")
print("WARNING: This synthetic repeated-template score is a smoke test, not a real-world benchmark.")
