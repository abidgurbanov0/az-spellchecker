"""
Rule-based Azerbaijani spellchecker (Phase 1 of the roadmap).

Pipeline:
  1. Tokenize input text
  2. For each word, check the word itself and its MorAz-analyzed root against
     the dictionary
  3. If neither is found, suggest corrections via Levenshtein distance against
     the dictionary (and re-attach the stripped suffix to the top suggestion)

This phase handles spelling; grammar/agreement errors are addressed in Phase 3
(see gector_stub.py) where a sequence-tagging model is the intended approach.
"""

import re
from pathlib import Path

import Levenshtein

from morphological_analyzer import analyze, candidate_roots

DICT_PATH = Path(__file__).parent.parent / "data" / "az_dictionary.txt"


def load_dictionary(path=DICT_PATH):
    with open(path, encoding="utf-8") as f:
        return {line.strip().lower() for line in f if line.strip()}


def tokenize(text: str):
    return re.findall(r"[\wəıöüçşğƏİÖÜÇŞĞ]+|[.,!?;:]", text, flags=re.UNICODE)


def suggest(word: str, dictionary: set, max_suggestions: int = 3):
    word_l = word.lower()
    scored = sorted(
        dictionary, key=lambda w: Levenshtein.distance(word_l, w)
    )[:max_suggestions]
    return scored


def check_word(word: str, dictionary: set):
    """
    Returns (is_correct, suggestions, matched_form)
    matched_form is 'surface' if the raw word matched, 'root' if only the
    morphologically-stripped root matched, or None if no match.
    """
    if not word.isalpha():
        return True, [], None

    word_l = word.lower()
    if word_l in dictionary:
        return True, [], "surface"

    for root in candidate_roots(word_l)[1:]:  # skip surface, already checked
        if root in dictionary:
            return True, [], "root"

    return False, suggest(word_l, dictionary), None


def check_text(text: str, dictionary: set):
    results = []
    for token in tokenize(text):
        is_correct, suggestions, matched_form = check_word(token, dictionary)
        results.append(
            {
                "word": token,
                "is_correct": is_correct,
                "suggestions": suggestions,
                "matched_form": matched_form,
                "morph": analyze(token.lower()).tags if token.isalpha() else [],
            }
        )
    return results


def main():
    dictionary = load_dictionary()
    samples = [
        "Men her gun kitab oxuyuram.",   # diacritics dropped
        "Uşaqlar məktəbe gedirlər.",     # suffix confusion
        "Bu şəhrdə çox gözəl parklar var.",
    ]
    for text in samples:
        print(f"\nInput: {text}")
        for r in check_text(text, dictionary):
            if r["word"].isalpha() and not r["is_correct"]:
                print(f"  ✗ {r['word']!r} -> suggestions: {r['suggestions']}")
            elif r["word"].isalpha():
                tag_str = f" [{', '.join(r['morph'])}]" if r["morph"] else ""
                print(f"  ✓ {r['word']!r} ({r['matched_form']}){tag_str}")


if __name__ == "__main__":
    main()
