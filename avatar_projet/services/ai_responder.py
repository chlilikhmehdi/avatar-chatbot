import json
import os
import torch
from sentence_transformers import SentenceTransformer, util
from services.text_processor import preprocess

# Chargement base de connaissances
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_KB_PATH = os.path.join(_BASE_DIR, "data", "knowledge_base.json")

with open(_KB_PATH, "r", encoding="utf-8") as f:
    KNOWLEDGE_BASE = json.load(f)

# Chargement paresseux du modèle
model = None
kb_embeddings = {}
kb_questions = {}

def get_model():
    global model
    if model is None:
        try:
            # Modèle léger multilingue
            model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
            # Pré-calculer les embeddings pour chaque langue
            for lang in ["fr", "en", "ar"]:
                kb = KNOWLEDGE_BASE.get(lang, {})
                questions = [q for q in kb.keys() if q != "default"]
                if questions:
                    kb_questions[lang] = questions
                    kb_embeddings[lang] = model.encode(questions, convert_to_tensor=True)
        except Exception as e:
            print(f"Erreur chargement modèle transformers: {e}")
            model = False # Marquer comme échoué
    return model

def get_response(text: str, lang: str) -> str:
    """
    Recherche par similarité sémantique avec Sentence-Transformers.
    """
    clean = preprocess(text, lang)
    kb = KNOWLEDGE_BASE.get(lang, KNOWLEDGE_BASE["fr"])
    
    current_model = get_model()
    
    # Fallback si transformers échoue (pas de réseau pour le download)
    if not current_model:
        from services.text_processor import extract_keywords
        keywords = extract_keywords(clean, lang)
        best_match, best_score = None, 0
        for key, response in kb.items():
            if key == "default": continue
            score = sum(1 for kw in keywords if kw in key or key in kw)
            if key in clean: score += 3
            if score > best_score:
                best_score = score
                best_match = response
        if best_score > 0 and best_match: return best_match
        return kb.get("default", "Je n'ai pas compris.")
        
    # Recherche sémantique
    query_embedding = current_model.encode(clean, convert_to_tensor=True)
    
    if lang in kb_embeddings:
        corpus_embeddings = kb_embeddings[lang]
        questions = kb_questions[lang]
        
        # Calculer similarité cosinus
        cos_scores = util.cos_sim(query_embedding, corpus_embeddings)[0]
        best_idx = torch.argmax(cos_scores).item()
        best_score = cos_scores[best_idx].item()
        
        # Seuil de confiance
        if best_score > 0.4:
            best_question = questions[best_idx]
            return kb[best_question]
            
    return kb.get("default", "Je n'ai pas compris.")