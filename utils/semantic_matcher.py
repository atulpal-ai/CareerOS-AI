"""Semantic similarity with lazy transformer loading and deterministic TF-IDF fallback."""
from __future__ import annotations
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

_MODEL=None
_MODEL_NAME=os.getenv('SEMANTIC_MODEL','all-MiniLM-L6-v2')

def _load_model():
    global _MODEL
    if _MODEL is None:
        try:
            from sentence_transformers import SentenceTransformer
            _MODEL=SentenceTransformer(_MODEL_NAME)
        except Exception:
            _MODEL=False
    return _MODEL

def calculate_semantic_similarity(resume_text,jd_text):
    model=_load_model()
    if model:
        emb=model.encode([resume_text,jd_text])
        score=float(cosine_similarity([emb[0]],[emb[1]])[0][0])
    else:
        vec=TfidfVectorizer(stop_words='english',ngram_range=(1,2),max_features=8000)
        mat=vec.fit_transform([resume_text,jd_text]); score=float(cosine_similarity(mat[0],mat[1])[0][0])
    return round(max(0.0,min(1.0,score))*100,2)
