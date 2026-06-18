import spacy

# Chargement paresseux des modèles
nlp_fr = None
nlp_en = None

def get_spacy_model(lang: str):
    global nlp_fr, nlp_en
    try:
        if lang == "fr":
            if nlp_fr is None:
                nlp_fr = spacy.load("fr_core_news_sm")
            return nlp_fr
        elif lang == "en":
            if nlp_en is None:
                nlp_en = spacy.load("en_core_web_sm")
            return nlp_en
    except OSError:
        pass
    return None

def preprocess(text: str, lang: str = "fr") -> str:
    """Nettoyage et normalisation du texte avec spaCy si disponible."""
    nlp = get_spacy_model(lang)
    if not nlp:
        # Fallback pour Arabe ou si spaCy échoue
        import re
        import unicodedata
        text = text.lower().strip()
        text = unicodedata.normalize("NFD", text)
        text = "".join(c for c in text if unicodedata.category(c) != "Mn")
        text = re.sub(r"[^\w\s\u0600-\u06FF]", " ", text)
        return re.sub(r"\s+", " ", text).strip()
    
    doc = nlp(text.lower())
    # Garder seulement les mots (pas de ponctuation)
    tokens = [token.lemma_ for token in doc if not token.is_punct and not token.is_space]
    return " ".join(tokens)

def extract_keywords(text: str, lang: str = "fr") -> list:
    """Extrait les mots significatifs avec spaCy (hors stop words)."""
    nlp = get_spacy_model(lang)
    if not nlp:
        # Fallback
        stopwords = {
            "fr": {"le","la","les","un","une","des","je","tu","il","elle","nous",
                   "vous","ils","est","sont","a","de","du","en","et","ou","que","qui"},
            "en": {"i","you","he","she","we","they","is","are","a","an","the",
                   "and","or","but","in","on","at","to","of","do","what","how"},
            "ar": {"في","من","إلى","على","هو","هي","هم","نحن","أنا","ما","هل","كيف"}
        }
        all_stops = stopwords.get(lang, set().union(*stopwords.values()))
        words = text.split()
        return [w for w in words if w not in all_stops and len(w) > 2]
    
    doc = nlp(text)
    return [token.lemma_ for token in doc if not token.is_stop and not token.is_punct and not token.is_space]