from src.acronyms import expand_acronyms
from src.pipeline import analyze
from src.safety import check_scope

def test_aon():
    assert any(x["expansion"]=="Acceptance of Necessity" for x in expand_acronyms("Procurement proposal got AoN approval."))
def test_extractive_summary_copies_source():
    text="The procurement committee reviewed the equipment proposal. The technical team evaluated the requirements."
    result=analyze(text)
    assert result["summary"] in text
def test_scope_refusal():
    assert check_scope("How to attack a target?")["allowed"] is False
