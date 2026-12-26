#!/usr/bin/env python3
"""Polish-aware catalogue search: diacritic folding, light stemming and synonyms.

Shared by ``scripts/cli.py search`` and ``scripts/build_registry.py`` (which
exports the same synonym groups and stemming suffixes in ``registry.json`` so
that the website search can reuse them). Standard library only.

The stemmer is deliberately light: it removes the longest matching inflectional
ending while keeping a stem of at least ``MIN_STEM`` characters, so
"mieszkanie", "mieszkania" and "mieszkaniach" all become "mieszkan".
Synonym groups map everyday words ("oszustwo", "przelew") onto vocabulary
the skill manifests already use ("phishing", "rachunek").
"""

import re
import unicodedata
from typing import Any, Dict, List, Set

MIN_STEM = 4

_FOLD = str.maketrans({"ł": "l", "Ł": "l"})

# Endings are written already folded (no diacritics) and tried longest first.
SUFFIXES = sorted({
    "iach", "iami", "iego", "iemu", "iem", "iej", "iow", "iowi",
    "owiach", "owych", "owymi", "owego", "owemu", "ami", "ach", "owie", "owi",
    "owa", "owe", "owy", "ego", "emu", "ich", "ych", "imi", "ymi", "iom",
    "om", "ow", "em", "ie", "ia", "iu", "ii", "ji", "ej", "a", "e", "i", "o",
    "u", "y",
}, key=lambda s: (-len(s), s))

# Question words and fillers that should not match skills on their own.
STOPWORDS = {
    "a", "albo", "ale", "chce", "co", "czy", "dla", "do", "gdzie", "i", "ile", "jak", "jaka",
    "jaki", "jakie", "jest", "kiedy", "kto", "lub", "mam", "mi", "mnie", "moj", "moja", "moje",
    "na", "nad", "o", "od", "po", "pod", "pokaz", "przed", "przez", "sie", "sprawdz", "to",
    "w", "we", "z", "za", "ze", "znajdz",
}

# Each group lists interchangeable user words. A query word that matches any
# member (after normalisation) also searches for every other member.
SYNONYM_GROUPS: List[List[str]] = [
    ["oszustwo", "oszust", "scam", "phishing", "wyłudzenie", "podejrzany link", "fałszywa strona", "sms", "dopłata"],
    ["przelew", "płatność", "zapłata", "rachunek", "konto bankowe", "iban", "numer konta", "split payment"],
    ["kontrahent", "firma", "spółka", "przedsiębiorca", "dostawca", "klient"],
    ["mieszkanie", "lokal", "nieruchomość", "dom", "apartament", "deweloper"],
    ["cena", "koszt", "kwota", "ile kosztuje", "wycena"],
    ["paczka", "przesyłka", "kurier", "paczkomat", "inpost"],
    ["pogoda", "temperatura", "deszcz", "wiatr", "prognoza", "burza", "upał", "mróz"],
    ["smog", "powietrze", "pył", "pm10", "pm2.5", "zanieczyszczenie"],
    ["lekarz", "przychodnia", "szpital", "kolejka", "nfz", "wizyta", "badanie", "specjalista"],
    ["lek", "lekarstwo", "tabletki", "ulotka", "apteka", "farmaceuta"],
    ["ustawa", "przepis", "prawo", "kodeks", "artykuł", "dziennik ustaw", "rozporządzenie"],
    ["sejm", "poseł", "posłanka", "głosowanie", "parlament", "projekt ustawy"],
    ["kurs", "waluta", "euro", "eur", "dolar", "usd", "frank", "nbp"],
    ["odsetki", "opóźnienie", "zaległość", "dług", "windykacja", "przeterminowana faktura", "stopa referencyjna"],
    ["termin", "deadline", "dzień roboczy", "święto", "kalendarz", "do kiedy"],
    ["podatek", "pit", "cit", "vat", "zus", "urząd skarbowy"],
    ["faktura", "fv", "rozliczenie", "księgowość"],
    ["przetarg", "zamówienie publiczne", "bzp", "oferta przetargowa"],
    ["praca", "oferta pracy", "wynagrodzenie", "pensja", "zarobki", "rekrutacja"],
    ["film", "serial", "kino", "ocena", "recenzja", "vod", "netflix"],
    ["autobus", "tramwaj", "przystanek", "odjazd", "komunikacja miejska", "rozkład jazdy"],
    ["prąd", "energia", "elektryczność", "taryfa", "kwh"],
    ["działka", "grunt", "ewidencja gruntów", "kataster", "geoportal"],
    ["adres", "ulica", "współrzędne", "gps", "geokodowanie", "lokalizacja"],
    ["żywność", "jedzenie", "produkt", "skład", "kalorie", "kod kreskowy", "ean"],
    ["wycofanie", "ostrzeżenie", "gis", "partia produktu", "skażenie"],
    ["gmina", "powiat", "województwo", "statystyka", "gus", "ludność", "mieszkańcy"],
    ["dane", "zbiór danych", "open data", "otwarte dane", "csv", "api"],
    ["zarząd", "reprezentacja", "prokurent", "podpis", "pełnomocnik", "krs"],
]


def normalize(text: str) -> str:
    """Lowercase, fold Polish diacritics and keep only word characters."""
    text = unicodedata.normalize("NFKD", text.translate(_FOLD).lower())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return re.sub(r"[^\w\s.-]+", " ", text).replace("_", " ").strip()


def stem(word: str) -> str:
    """Remove the longest inflectional ending, keeping at least MIN_STEM chars."""
    word = normalize(word)
    for suffix in SUFFIXES:
        if word.endswith(suffix) and len(word) - len(suffix) >= MIN_STEM:
            return word[: -len(suffix)]
    return word


def words(text: str) -> List[str]:
    return [w.strip(".-") for w in normalize(text).split() if len(w.strip(".-")) > 1]


def stems(text: str) -> Set[str]:
    return {stem(w) for w in words(text)}


def _phrase_stems(phrase: str) -> str:
    return " ".join(stem(w) for w in words(phrase))


_GROUP_STEMS: List[List[str]] = [[_phrase_stems(term) for term in group] for group in SYNONYM_GROUPS]


def expand(query: str) -> List[str]:
    """Return synonym phrases (as stem sequences) reached from the query."""
    query_seq = " " + _phrase_stems(query) + " "
    extra: List[str] = []
    for group in _GROUP_STEMS:
        if any(term and (" " + term + " ") in query_seq for term in group):
            extra.extend(t for t in group if t and t not in extra)
    return extra


def _contains_phrase(field: Set[str], field_text: str, phrase: str) -> bool:
    parts = phrase.split()
    if len(parts) == 1:
        return parts[0] in field or any(s.startswith(parts[0]) for s in field if len(parts[0]) >= 5)
    return (" " + phrase + " ") in (" " + field_text + " ")


# A lone synonym hit in a description (8 points) is too weak to list a skill.
MIN_SCORE = 10
WEIGHTS = {"name": 40, "tags": 30, "display_name": 25, "category": 15, "source": 10, "description": 8}


def score_skill(query: str, skill_name: str, manifest: Dict[str, Any]) -> int:
    """Relevance of one skill. Direct query words weigh 3x more than synonyms."""
    query_words = [stem(w) for w in words(query) if w not in STOPWORDS]
    if not query_words and not expand(query):
        return 0
    fields = {
        "name": skill_name.replace("-", " "),
        "tags": manifest.get("tags", []),
        "display_name": manifest.get("display_name", ""),
        "category": manifest.get("category", ""),
        "source": manifest.get("source", ""),
        "description": manifest.get("description", ""),
    }
    indexed = {}
    for key, value in fields.items():
        if isinstance(value, (list, tuple)):
            value = " ".join(str(v) for v in value)
        seq = " ".join(stem(w) for w in words(str(value or "")))
        indexed[key] = (set(seq.split()), seq)

    score = 0
    normalized_query = normalize(query)
    if normalized_query and normalized_query == normalize(skill_name):
        score += 200
    for phrase, weight in [(w, 3) for w in query_words] + [(p, 1) for p in expand(query)]:
        for key, (field, seq) in indexed.items():
            if _contains_phrase(field, seq, phrase):
                score += WEIGHTS[key] * weight
    return score


def search(query: str, manifests: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Rank skills; drop weak matches (below MIN_SCORE or a sixth of the best)."""
    scored = [(score_skill(query, name, m), name) for name, m in manifests.items()]
    scored = [item for item in scored if item[0] >= MIN_SCORE]
    if not scored:
        return []
    best = max(s for s, _ in scored)
    ranked = sorted((item for item in scored if item[0] * 6 >= best), key=lambda x: (-x[0], x[1]))
    return [manifests[name] for _, name in ranked]


def registry_search_metadata() -> Dict[str, Any]:
    """Portable description of the search behaviour for registry consumers."""
    return {
        "normalization": "lowercase; fold Polish diacritics (ą→a, ł→l, ż→z …); drop punctuation",
        "min_stem_length": MIN_STEM,
        "suffixes": SUFFIXES,
        "synonyms": SYNONYM_GROUPS,
    }

