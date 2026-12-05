import re
from .acronyms import expand_acronyms
from .summarizer import summarize_extractive, words, STOP
from .safety import check_scope

def grounding_flags(summary, source):
    source_words = set(words(source))
    flags=[]
    for sentence in re.split(r"(?<=[.!?])\\s+", summary):
        missing = sorted({w for w in words(sentence) if len(w)>6 and w not in STOP and w not in source_words})
        if missing: flags.append("Review possible unsupported terms: " + ", ".join(missing[:10]))
    return flags

def analyze(source, model=None):
    safety = check_scope(source)
    if not safety["allowed"]:
        return {"safety":safety, "acronyms":[], "summary":"", "summary_method":"refusal", "grounding_flags":[]}
    if model is not None:
        try:
            summary, method = model.summarize(source), "local_huggingface_model_greedy_generation"
        except Exception:
            summary, method = summarize_extractive(source), "extractive_fallback_after_local_model_error"
    else:
        summary, method = summarize_extractive(source), "extractive_frequency_baseline"
    return {"safety":safety, "acronyms":expand_acronyms(source), "summary":summary,
            "summary_method":method, "grounding_flags":grounding_flags(summary,source),
            "limitations":["Acronym glossary is small and candidate expansions need human review.",
            "Grounding flags are lexical heuristics, not a validated factuality metric.",
            "Extractive baseline can omit facts; local generation may hallucinate.",
            "Scanned PDFs/OCR and robust table reconstruction are not included."]}
