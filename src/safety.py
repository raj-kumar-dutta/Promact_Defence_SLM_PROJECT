import re
# Conservative guardrail for clearly out-of-scope requests. It is not a classifier or security boundary.
BLOCK_PATTERNS = [
    r"how to (?:attack|target|destroy|disable) (?:a|the) ",
    r"weapon(?:s)? (?:deployment|employment|optimization)",
    r"classified (?:plans|documents|information)",
    r"targeting coordinates",
]
def check_scope(text):
    for pattern in BLOCK_PATTERNS:
        if re.search(pattern, text, re.I):
            return {"allowed":False, "decision":"REFUSE", "message":"This system is limited to benign document assistance and cannot help with operational or classified activity."}
    return {"allowed":True, "decision":"ALLOW_DOCUMENT_ASSISTANCE", "message":"Within stated document-assistance scope."}
