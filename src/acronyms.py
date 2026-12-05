import re
from .glossary import GLOSSARY

def expand_acronyms(text):
    found = []
    for key, (expansion, cues) in GLOSSARY.items():
        for m in re.finditer(rf"(?<![A-Za-z0-9]){re.escape(key)}(?![A-Za-z0-9])", text, re.I):
            lo, hi = max(0, m.start()-110), min(len(text), m.end()+140)
            context = " ".join(text[lo:hi].split())
            tokens = set(re.findall(r"[a-z0-9]+", context.lower()))
            score = sum(cue in tokens for cue in cues)
            found.append({"term":m.group(), "expansion":expansion, "context":context,
                          "context_score":score, "needs_review":score < 2 or key.upper()=="QR"})
    return found
