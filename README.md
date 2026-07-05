# Azerbaijani Spell & Grammar Checker (Prototype)

A rule-based Azerbaijani spellchecker with a GECToR-inspired roadmap toward full
grammatical error correction, built around a lightweight morphological analyzer.

> **Note on data:** the dictionary (`data/az_dictionary.txt`, ~150 words) and the
> error-correction corpus (`data/generate_mock_corpus.py`) are intentionally small
> mock/synthetic resources for demonstrating the pipeline end-to-end. A production
> system needs a full-form lexicon (100k+ entries) and a much larger, ideally
> human-annotated, learner-error corpus.

## Why this is hard for Azerbaijani

Azerbaijani is **agglutinative**: grammatical information (case, possession,
number, tense) is expressed by stacking suffixes onto a root, e.g.:

```
ev          (house)
evlər       (houses)            -> ev + lər (plural)
evlərdə     (in the houses)     -> ev + lər + də (plural + locative)
evlərimdə   (in my houses)      -> ev + lər + im + də (plural + poss.1sg + locative)
```

A dictionary lookup alone fails on most real text, since inflected forms vastly
outnumber dictionary entries. This project's core idea is to strip suffixes down
to a root candidate *before* checking the dictionary.

## Architecture (3-phase roadmap)

| Phase | Component | Status |
|---|---|---|
| 1 | Dictionary + Levenshtein-distance spellchecker | ✅ Implemented |
| 2 | MorAz-inspired morphological analyzer (suffix stripping) | ✅ Implemented (simplified) |
| 3 | GECToR-style sequence tagging with XLM-RoBERTa for grammar errors | 🚧 Architecture stub only |

### Phase 1+2 — `src/spellchecker.py` + `src/morphological_analyzer.py`

For each word:
1. Check the raw surface form against the dictionary.
2. If not found, run it through the morphological analyzer (`analyze()`), which
   greedily strips known suffixes (plural, case, possessive, common verb endings)
   and checks the resulting root.
3. If still not found, suggest the closest dictionary words by Levenshtein
   distance.

This mirrors the real [MorAz](https://github.com/) approach of using a
finite-state-style suffix analysis to normalize inflected forms — simplified
here to greedy longest-suffix stripping rather than a full FST lattice.

### Phase 3 — `src/gector_stub.py`

[GECToR](https://arxiv.org/abs/2005.12592) ("Grammatical Error Correction: Tag,
Not Rewrite") treats correction as **sequence tagging** rather than
sequence-to-sequence generation: a transformer encoder assigns an edit tag
($KEEP, $DELETE, $REPLACE_x, $APPEND_x, ...) to every token, and edits are
applied directly — no decoder needed, which makes it much faster than
generative GEC.

This repo includes:
- The tag schema, extended with an Azerbaijani-specific
  `$TRANSFORM_SUFFIX_x` tag for suffix-agreement errors (e.g. wrong case
  ending), which don't have a strong analogue in GECToR's original English tag set
- A minimal rule-based tagger that only emits `$KEEP`, so the
  tag → apply-edits pipeline can be tested end-to-end
- The full training plan in the module docstring (fine-tune XLM-RoBERTa,
  generate large-scale synthetic training data via error injection, iterative
  correction passes)

Training the actual tagger is out of scope here — it needs GPU infrastructure
and a much larger corpus — but the interface is in place to plug a trained
model into once available.

## Synthetic error injection — `data/generate_mock_corpus.py`

Generates (correct, erroneous) sentence pairs by injecting four common error
types into clean sentences:
- **Diacritic drop** — `ə/ı/ö/ü/ç/ş/ğ` replaced with their ASCII look-alikes
  (a very common typing error when a keyboard lacks Azerbaijani characters)
- **Character swap** — adjacent-letter transposition (generic typo)
- **Word omission** — a word dropped from the sentence
- **Suffix confusion** — one case/plural suffix swapped for a similar one

This mimics the standard GEC approach of bootstrapping training data through
synthetic error injection when annotated learner corpora are scarce.

## Project structure

```
├── data/
│   ├── az_dictionary.txt          # mock dictionary (~150 words)
│   ├── generate_mock_corpus.py    # synthetic error-injection generator
│   └── mock_corpus.csv            # generated correct/erroneous pairs
├── src/
│   ├── morphological_analyzer.py  # suffix-stripping analyzer (MorAz-inspired)
│   ├── spellchecker.py            # dictionary + Levenshtein spellchecker
│   └── gector_stub.py             # GECToR tag schema + interface stub
├── tests/
│   └── test_spellchecker.py
└── requirements.txt
```

## Setup

```bash
pip install -r requirements.txt
python data/generate_mock_corpus.py
PYTHONPATH=src python src/spellchecker.py
PYTHONPATH=src python src/gector_stub.py
python tests/test_spellchecker.py
```

## Known limitations (mock prototype)

- The 150-word dictionary will flag many valid common words (e.g. `bu`, `çox`,
  `var`) as errors simply because they're not in the list — this disappears
  with a real full-form lexicon.
- Suffix stripping is a greedy heuristic, not a true finite-state morphological
  parser, so it can occasionally over- or under-strip on ambiguous forms.
- Phase 3 has no trained model; it validates the tagging interface only.

## Roadmap

- [ ] Replace the mock dictionary with a full-form Azerbaijani lexicon
- [ ] Replace greedy suffix stripping with a proper FST-based analyzer
- [ ] Collect or synthesize a large-scale error-correction corpus
- [ ] Fine-tune XLM-RoBERTa as a GECToR-style tagger
- [ ] Evaluate against a held-out set of real learner/native-speaker errors

## License

MIT
