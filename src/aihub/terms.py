import re

TOKEN_RE = re.compile(r"\w+", re.UNICODE)
MAX_TERMS = 24


def build_match_query(text: str) -> str | None:
    terms: list[str] = []
    seen: set[str] = set()
    for tok in TOKEN_RE.findall(text or ""):
        tok = tok.lower()
        if len(tok) < 2 or tok in seen:
            continue
        seen.add(tok)
        terms.append('"' + tok.replace('"', '""') + '"*')
        if len(terms) >= MAX_TERMS:
            break
    if not terms:
        return None
    return " OR ".join(terms)
