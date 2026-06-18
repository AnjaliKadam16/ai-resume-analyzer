"""NLTK and spaCy text processing."""

import re
from typing import List, Set

import nltk

_nltk_ready = False
_spacy_nlp = None


def ensure_nltk_data() -> None:
    global _nltk_ready
    if _nltk_ready:
        return
    packages = ["punkt", "punkt_tab", "stopwords", "wordnet", "averaged_perceptron_tagger"]
    for pkg in packages:
        try:
            nltk.data.find(f"tokenizers/{pkg}" if pkg.startswith("punkt") else f"corpora/{pkg}")
        except LookupError:
            nltk.download(pkg, quiet=True)
    _nltk_ready = True


def tokenize(text: str) -> List[str]:
    ensure_nltk_data()
    from nltk.tokenize import word_tokenize

    return word_tokenize(text.lower())


def remove_stopwords(tokens: List[str]) -> List[str]:
    ensure_nltk_data()
    from nltk.corpus import stopwords

    stops = set(stopwords.words("english"))
    return [t for t in tokens if t.isalnum() and t not in stops and len(t) > 2]


def extract_noun_phrases_spacy(text: str) -> Set[str]:
    """Optional spaCy noun chunks for extra skill candidates."""
    global _spacy_nlp
    try:
        import spacy
    except ImportError:
        return set()

    if _spacy_nlp is None:
        try:
            _spacy_nlp = spacy.load("en_core_web_sm")
        except OSError:
            return set()

    doc = _spacy_nlp(text[:100000])
    phrases = set()
    for chunk in doc.noun_chunks:
        phrase = chunk.text.lower().strip()
        if 2 <= len(phrase) <= 40 and re.match(r"^[a-z0-9\s\-+#.]+$", phrase):
            phrases.add(phrase)
    return phrases


def preprocess_for_similarity(text: str) -> str:
    tokens = remove_stopwords(tokenize(text))
    return " ".join(tokens)
