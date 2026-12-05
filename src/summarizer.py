import re
from collections import Counter
STOP = set("""a an the and or but if then of to in on at by for from with into is are was were be been
being this that these those it its as we our their they can could should would may might will not have has
had do does did which who what when where why how also such""".split())

def sentences(text):
    clean = re.sub(r"\\s+", " ", text).strip()
    return [x.strip() for x in re.split(r"(?<=[.!?])\\s+(?=[A-Z0-9\\[]) ", clean) if len(x.strip()) > 25]

def words(text):
    return re.findall(r"[a-zA-Z][a-zA-Z0-9'-]*", text.lower())

def summarize_extractive(text, limit=6):
    ss = sentences(text)
    if not ss: return "No summary could be generated from the extracted text."
    freq = Counter(w for w in words(text) if w not in STOP and len(w)>2)
    ranked = []
    for i, s in enumerate(ss):
        terms = [w for w in words(s) if w not in STOP and len(w)>2]
        score = sum(freq[w] for w in terms) / max(1, len(terms))
        score += 0.1 * (1 - i/max(1,len(ss)))
        ranked.append((score, i, s))
    selected = sorted(sorted(ranked, reverse=True)[:limit], key=lambda x:x[1])
    return " ".join(x[2] for x in selected)
