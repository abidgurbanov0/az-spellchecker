"""
A simplified, rule-based morphological analyzer for Azerbaijani, inspired by the
MorAz project. Azerbaijani is agglutinative: words are built by stacking suffixes
onto a root (case, possessive, plural, tense, etc.). Full MorAz uses a finite-state
transducer with a large suffix lattice; this module implements a lightweight
longest-suffix-stripping approximation, useful for:
  1. Reducing an inflected word to a candidate root for dictionary lookup
  2. Providing coarse morphological tags for downstream error-correction features

This is a prototype, not a replacement for a full FST-based analyzer.
"""

from dataclasses import dataclass, field

# Ordered roughly outer -> inner is NOT required here; we strip greedily from the
# end, longest suffix first, and allow multiple suffixes to be peeled off.
SUFFIXES = [
    # plural
    ("lar", "PLURAL"),
    ("lər", "PLURAL"),
    # case suffixes (locative, dative, ablative, accusative, genitive)
    ("də", "LOCATIVE"),
    ("da", "LOCATIVE"),
    ("dən", "ABLATIVE"),
    ("dan", "ABLATIVE"),
    ("yə", "DATIVE"),
    ("ya", "DATIVE"),
    ("nı", "ACCUSATIVE"),
    ("ni", "ACCUSATIVE"),
    ("nu", "ACCUSATIVE"),
    ("nü", "ACCUSATIVE"),
    ("ın", "GENITIVE"),
    ("in", "GENITIVE"),
    ("un", "GENITIVE"),
    ("ün", "GENITIVE"),
    # possessive
    ("ım", "POSS_1SG"),
    ("im", "POSS_1SG"),
    ("un", "POSS_2SG"),
    ("ın", "POSS_2SG"),
    ("ı", "POSS_3SG"),
    ("si", "POSS_3SG"),
    ("imiz", "POSS_1PL"),
    ("ımız", "POSS_1PL"),
    # common verb endings
    ("yır", "PRESENT"),
    ("yir", "PRESENT"),
    ("acaq", "FUTURE"),
    ("əcək", "FUTURE"),
    ("dı", "PAST"),
    ("di", "PAST"),
    ("du", "PAST"),
    ("dü", "PAST"),
]

# Sort longest-first so we try to peel the biggest matching suffix each pass
_SUFFIXES_SORTED = sorted(SUFFIXES, key=lambda x: -len(x[0]))


@dataclass
class MorphAnalysis:
    surface_form: str
    root_candidate: str
    tags: list = field(default_factory=list)


def analyze(word: str, min_root_len: int = 2, max_passes: int = 3) -> MorphAnalysis:
    """
    Greedily strip known suffixes from `word`, returning the most-stripped
    root candidate and the sequence of morphological tags applied.
    """
    current = word
    tags = []

    for _ in range(max_passes):
        stripped_this_pass = False
        for suffix, tag in _SUFFIXES_SORTED:
            if current.endswith(suffix) and len(current) - len(suffix) >= min_root_len:
                current = current[: -len(suffix)]
                tags.append(tag)
                stripped_this_pass = True
                break
        if not stripped_this_pass:
            break

    return MorphAnalysis(surface_form=word, root_candidate=current, tags=tags)


def candidate_roots(word: str) -> list:
    """Return the full word plus the analyzed root, for dictionary lookup fallback."""
    analysis = analyze(word)
    candidates = [word]
    if analysis.root_candidate != word:
        candidates.append(analysis.root_candidate)
    return candidates
