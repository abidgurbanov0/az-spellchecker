import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from morphological_analyzer import analyze
from spellchecker import load_dictionary, check_word


def test_morph_plural():
    result = analyze("kitablar")
    assert result.root_candidate == "kitab"
    assert "PLURAL" in result.tags


def test_morph_locative():
    result = analyze("şəhərdə")
    assert "LOCATIVE" in result.tags


def test_spellchecker_correct_word():
    d = load_dictionary()
    is_correct, _, matched = check_word("salam", d)
    assert is_correct
    assert matched == "surface"


def test_spellchecker_root_match():
    d = load_dictionary()
    # "evlərdə" (in the houses) -> should resolve via root "ev" after stripping
    is_correct, _, matched = check_word("evlərdə", d)
    assert is_correct


def test_spellchecker_typo_gets_suggestions():
    d = load_dictionary()
    is_correct, suggestions, _ = check_word("kitav", d)  # typo for kitab
    assert not is_correct
    assert "kitab" in suggestions


if __name__ == "__main__":
    test_morph_plural()
    test_morph_locative()
    test_spellchecker_correct_word()
    test_spellchecker_root_match()
    test_spellchecker_typo_gets_suggestions()
    print("All tests passed.")
