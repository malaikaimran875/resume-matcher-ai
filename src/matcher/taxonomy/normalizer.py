"""Extract canonical skills from free text using a JSON alias taxonomy."""
import json
import re
from functools import lru_cache
from pathlib import Path

TAXONOMY_PATH = Path(__file__).resolve().parents[3] / "data" / "taxonomy.json"

# A skill must not be glued to a word character or to +, #, .
LEFT = r"(?<![A-Za-z0-9_+#.])"
# A trailing "." is allowed only as punctuation ("I use Python."), not "node.js".
RIGHT = r"(?![A-Za-z0-9_+#]|\.[A-Za-z0-9_])"

# Short names that are also ordinary text get stricter, case-sensitive rules.
STRICT = {
    # "Go" / "GO", but not "go hiking", "Go-to-market" or "Go above and beyond".
    "go": r"(?<![-&'’])(?-i:Go|GO)(?![-&'’])"
          r"(?!\s+(?i:to|above|beyond|ahead|the\s+extra)\b)",
    # Capital "R", but not "R&D", "R-rated" or the initial in "R. Khan".
    "r": r"(?<![-&'’])(?-i:R)(?![-&'’])(?!\.\s*[A-Z])",
}

DASHES = str.maketrans({c: "-" for c in "\u2010\u2011\u2012\u2013"})


@lru_cache(maxsize=1)
def _compile():
    """Build one regex, longest alias first, so "React Native" beats "React"."""
    taxonomy = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
    lookup = {}
    for skill, aliases in taxonomy.items():
        for alias in aliases:
            key = alias.lower()
            if lookup.setdefault(key, skill) != skill:
                raise ValueError(f"Alias {alias!r} maps to two skills")

    parts = []
    for alias in sorted(lookup, key=len, reverse=True):
        body = STRICT.get(alias) or r"\s+".join(map(re.escape, alias.split()))
        parts.append(body)
    pattern = re.compile(f"{LEFT}(?:{'|'.join(parts)}){RIGHT}", re.IGNORECASE)
    return pattern, lookup


def extract_skills(text: str) -> dict:
    """Return unique, sorted canonical skills and the raw aliases matched."""
    if not isinstance(text, str):
        raise TypeError("text must be a str")

    pattern, lookup = _compile()
    skills, raw = set(), set()
    for match in pattern.finditer(text.translate(DASHES)):
        start, end = match.span()
        raw.add(text[start:end])  # translate() keeps positions unchanged
        skills.add(lookup[" ".join(match.group().lower().split())])

    return {"canonical_skills": sorted(skills), "matched_aliases": sorted(raw)}
