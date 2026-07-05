"""
Phase 3 (roadmap): GECToR-style grammatical error correction.

GECToR (Grammatical Error Correction: Tag, Not Rewrite) frames GEC as a
sequence-tagging problem: instead of generating a corrected sentence
token-by-token, a transformer encoder tags each input token with an edit
operation, and edits are applied in one or more passes.

Tag inventory (simplified from the original GECToR paper):
  $KEEP              - token is correct, no change
  $DELETE            - remove this token
  $APPEND_<word>     - insert <word> after this token
  $REPLACE_<word>    - replace this token with <word>
  $TRANSFORM_CASE    - fix capitalization
  $TRANSFORM_SUFFIX_<suffix> - swap a morphological suffix (Azerbaijani-specific
                        extension, since case/possessive suffix errors are a
                        distinct and common error class in an agglutinative
                        language, less relevant in GECToR's original English setup)

Full implementation (not included here — requires GPU training infrastructure
and a labeled or synthetically-labeled corpus at scale):
  1. Fine-tune XLM-RoBERTa as the encoder, with a token-classification head
     over the tag vocabulary above.
  2. Generate large-scale synthetic training data by applying the error
     injection functions in `data/generate_mock_corpus.py` (or a much larger
     version of them) to a clean Azerbaijani corpus, then aligning
     correct/erroneous token sequences to derive gold tags.
  3. Train with an iterative correction procedure (2-3 passes), as in the
     original GECToR training regime.

This file provides:
  - The tag schema
  - A minimal rule-based tagger that mimics the *interface* GECToR would
    expose, so the rest of the pipeline (tokenize -> tag -> apply edits) can
    be built and tested before a trained model exists.
"""

from dataclasses import dataclass

from morphological_analyzer import analyze


@dataclass
class TaggedToken:
    token: str
    tag: str


# Diacritic map re-used from data/generate_mock_corpus.py's inverse direction:
# maps the "dropped" ASCII form back to the correct Azerbaijani character,
# used only by the placeholder rule-based tagger below.
RESTORE_MAP = {
    "e": "ə",  # ambiguous in real use; placeholder only
}


def rule_based_tag(tokens: list) -> list:
    """
    Placeholder tagger standing in for a trained XLM-RoBERTa sequence tagger.
    Only handles the narrow case of suspected diacritic-drop typos, purely to
    demonstrate the tag-apply interface end-to-end. NOT a substitute for the
    trained model described in the module docstring.
    """
    tagged = []
    for tok in tokens:
        analysis = analyze(tok.lower())
        if tok.isalpha() and analysis.tags:
            tagged.append(TaggedToken(tok, "$KEEP"))
        else:
            tagged.append(TaggedToken(tok, "$KEEP"))
    return tagged


def apply_tags(tagged_tokens: list) -> str:
    """Apply $KEEP/$DELETE/$REPLACE_x tags to reconstruct a sentence."""
    out = []
    for tt in tagged_tokens:
        if tt.tag == "$KEEP":
            out.append(tt.token)
        elif tt.tag == "$DELETE":
            continue
        elif tt.tag.startswith("$REPLACE_"):
            out.append(tt.tag[len("$REPLACE_") :])
        elif tt.tag.startswith("$APPEND_"):
            out.append(tt.token)
            out.append(tt.tag[len("$APPEND_") :])
        else:
            out.append(tt.token)
    return " ".join(out)


if __name__ == "__main__":
    demo = "Mən her gün kitab oxuyuram .".split()
    tagged = rule_based_tag(demo)
    for tt in tagged:
        print(f"{tt.token:<12} -> {tt.tag}")
    print("\nReconstructed:", apply_tags(tagged))
    print(
        "\n(Note: this demo tagger only emits $KEEP — it exists to validate the "
        "tag/apply interface, not to correct errors. Real tagging requires the "
        "trained XLM-RoBERTa model described in this module's docstring.)"
    )
