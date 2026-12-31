"""Fold text for matching while keeping a map back to the original offsets."""
import unicodedata

# Letters from other scripts that look like Latin letters. Applied only inside words that
# also contain Latin letters, so genuine Cyrillic or Greek text is left alone.
HOMOGLYPHS = dict(zip("аеорсухѕіјԁһкмтвгпսοαερικνυτ", "aeopcyxsijdhkmtbrnuoaepikvut"))
PUNCT = {"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-"}


def fold(text):
    """Return (folded, offsets); offsets[i] is the original index of folded[i]."""
    out, offsets = [], []
    for i, ch in enumerate(text):
        for c in unicodedata.normalize("NFKD", ch):
            if unicodedata.category(c) in ("Mn", "Cf"):  # accents, zero-width characters
                continue
            for low in PUNCT.get(c, c).lower():
                out.append(low)
                offsets.append(i)
    i = 0
    while i < len(out):
        if not out[i].isalpha():
            i += 1
            continue
        j = i
        while j < len(out) and out[j].isalpha():
            j += 1
        if any("a" <= c <= "z" for c in out[i:j]):
            out[i:j] = [HOMOGLYPHS.get(c, c) for c in out[i:j]]
        i = j
    return "".join(out), offsets
