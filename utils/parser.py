import re


_SEPS = ["+", " и ", ",", " с ", "&"]
_PREFIXES = ("смешать", "смешай", "соединить", "соедини", "комбо", "комбинировать")


def parse_combo(text):
    if not text:
        return None
    s = text.strip().lower()

    for pref in _PREFIXES:
        if s.startswith(pref):
            s = s[len(pref):].strip()
            break

    for sep in _SEPS:
        if sep in s:
            parts = [p.strip() for p in s.split(sep) if p.strip()]
            if len(parts) >= 2:
                return parts[0], parts[1]

    toks = re.split(r"\s+", s)
    toks = [t for t in toks if t]
    if len(toks) == 2:
        return toks[0], toks[1]

    return None


def looks_like_combo_attempt(text):
    if not text:
        return False
    s = text.strip().lower()
    for sep in _SEPS:
        if sep in s:
            return True
    if any(s.startswith(p) for p in _PREFIXES):
        return True
    toks = re.split(r"\s+", s)
    if len(toks) == 2 and all(2 <= len(t) <= 20 for t in toks):
        return True
    return False
