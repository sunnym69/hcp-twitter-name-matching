"""
PURPOSE OF THIS FILE
---------------------
Turns two names into a 0-100 similarity score.

We use rapidfuzz's token_set_ratio instead of a plain string ratio
because your names commonly have extra/missing middle names
("James Michael Mclaren" vs "James McLaren") -- a plain ratio
penalizes the missing token heavily, but token_set_ratio compares
the SETS of words and gives full credit when one name's words are a
subset of the other's. That's what "no exact match, but still
sensitive" needs.

We also normalize both names before comparing:
  - lowercase everything
  - strip accents/diacritics (unidecode) so "Felińska" and "Felinska"
    aren't penalized for an accent difference
  - collapse hyphens and extra whitespace so "Hassan-Smith" and
    "Hassan Smith" score the same
"""

from rapidfuzz import fuzz
from unidecode import unidecode
import re


def normalize_name(name: str) -> str:
    """Lowercase, strip accents, and flatten punctuation/whitespace."""
    if not name:
        return ""
    name = unidecode(name)          # "Felińska" -> "Felinska"
    name = name.lower()
    name = re.sub(r"[-_/]", " ", name)   # hyphens/underscores -> space
    name = re.sub(r"[^a-z0-9\s]", "", name)  # drop remaining punctuation
    name = re.sub(r"\s+", " ", name).strip()
    return name


def name_match_score(full_name: str, candidate_name: str) -> float:
    """
    Return a 0-100 score for how well candidate_name matches full_name.
    Returns 0.0 if either input is empty (nothing to compare).
    """
    a = normalize_name(full_name)
    b = normalize_name(candidate_name)
    if not a or not b:
        return 0.0
    return fuzz.token_set_ratio(a, b)
