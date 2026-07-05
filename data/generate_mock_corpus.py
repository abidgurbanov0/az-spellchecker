"""
Generates synthetic (correct -> erroneous) sentence pairs for training/evaluating
a grammar-error-correction model, GECToR-style.

Since real annotated Azerbaijani learner-error corpora are not publicly available
at scale, this script injects common, linguistically-motivated error types into
clean sentences:
  - diacritic drop (ə->e, ı->i, ö->o, ü->u, ç->c, ş->s, ğ->g)
  - suffix confusion (wrong case/possessive suffix)
  - character swap (adjacent transposition, common typo)
  - word omission

Run: python data/generate_mock_corpus.py
Output: data/mock_corpus.csv (columns: correct, erroneous, error_type)
"""

import csv
import random

random.seed(42)

CLEAN_SENTENCES = [
    "Mən hər gün kitab oxuyuram.",
    "Bu şəhərdə çox gözəl parklar var.",
    "Uşaqlar məktəbə gedirlər.",
    "Ana axşam yemək bişirir.",
    "Dostum mənə kömək etdi.",
    "Bu il hava çox isti keçdi.",
    "Müəllim dərsi izah etdi.",
    "Tələbələr imtahana hazırlaşırlar.",
    "Atam hər səhər işə gedir.",
    "Biz sabah bazara gedəcəyik.",
    "Onlar universitetdə oxuyurlar.",
    "Bu kitab çox maraqlıdır.",
    "Şəhərin küçələri təmizdir.",
    "Qardaşım futbol oynamağı sevir.",
    "Bacım musiqi dinləməyi xoşlayır.",
    "Yay tətilində dənizə getdik.",
    "Payızda yarpaqlar saralır.",
    "Qışda çox qar yağır.",
    "Bahar gəldikdə güllər açır.",
    "Bu gün hava günəşlidir.",
]

DIACRITIC_MAP = {"ə": "e", "ı": "i", "ö": "o", "ü": "u", "ç": "c", "ş": "s", "ğ": "g"}


def drop_diacritics(sentence: str) -> str:
    out = sentence
    for src, dst in DIACRITIC_MAP.items():
        out = out.replace(src, dst)
    return out


def swap_adjacent_chars(sentence: str) -> str:
    words = sentence.split()
    idx = random.randrange(len(words))
    w = words[idx]
    if len(w) > 3:
        i = random.randrange(1, len(w) - 1)
        w = w[:i] + w[i + 1] + w[i] + w[i + 2 :]
    words[idx] = w
    return " ".join(words)


def drop_word(sentence: str) -> str:
    words = sentence.split()
    if len(words) > 4:
        idx = random.randrange(1, len(words) - 1)
        del words[idx]
    return " ".join(words)


def suffix_confusion(sentence: str) -> str:
    # crude simulation: swap locative "-də/-da" for dative "-yə/-ya" or similar
    replacements = [("də ", "yə "), ("da ", "ya "), ("lər ", "lar "), ("lar ", "lər ")]
    out = sentence
    for src, dst in replacements:
        if src in out:
            out = out.replace(src, dst, 1)
            break
    return out


ERROR_FUNCS = {
    "diacritic_drop": drop_diacritics,
    "char_swap": swap_adjacent_chars,
    "word_omission": drop_word,
    "suffix_confusion": suffix_confusion,
}


def main():
    rows = []
    for sentence in CLEAN_SENTENCES:
        for error_type, func in ERROR_FUNCS.items():
            erroneous = func(sentence)
            if erroneous != sentence:
                rows.append(
                    {"correct": sentence, "erroneous": erroneous, "error_type": error_type}
                )

    with open("data/mock_corpus.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["correct", "erroneous", "error_type"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} synthetic error-correction pairs to data/mock_corpus.csv")


if __name__ == "__main__":
    main()
