import math
import os
import re
from collections import Counter

import numpy as np

MODEL_NAME = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
STOP = {"the", "and", "for", "with", "of", "to", "in", "a", "an", "on", "using", "from", "is", "are", "by", "as"}

_model = None
_model_failed = False


def _load_model():
    global _model, _model_failed
    if _model is not None or _model_failed:
        return _model
    try:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(MODEL_NAME)
    except Exception:
        _model_failed = True
    return _model


def backend_name():
    return "sentence-transformers" if _load_model() is not None else "bag-of-words"


def _tokens(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP and len(w) > 2]


def _bow_matrix(texts):
    docs = [Counter(_tokens(t)) for t in texts]
    vocab = {w: i for i, w in enumerate(sorted({w for d in docs for w in d}))}
    n = len(docs)
    df = Counter(w for d in docs for w in d)
    mat = np.zeros((n, len(vocab)), dtype=np.float32)
    for r, d in enumerate(docs):
        for w, c in d.items():
            idf = math.log((1 + n) / (1 + df[w])) + 1
            mat[r, vocab[w]] = (1 + math.log(c)) * idf
    return mat, vocab


def _bow_encode(texts, vocab, df_texts):
    n = len(df_texts)
    df = Counter(w for t in df_texts for w in set(_tokens(t)))
    mat = np.zeros((len(texts), len(vocab)), dtype=np.float32)
    for r, t in enumerate(texts):
        for w, c in Counter(_tokens(t)).items():
            if w in vocab:
                idf = math.log((1 + n) / (1 + df[w])) + 1
                mat[r, vocab[w]] = (1 + math.log(c)) * idf
    return mat


def _normalise(mat):
    norms = np.linalg.norm(mat, axis=1, keepdims=True)
    norms[norms == 0] = 1
    return mat / norms


def similarity(queries, documents):
    model = _load_model()
    if model is not None:
        q = model.encode(queries, normalize_embeddings=True)
        d = model.encode(documents, normalize_embeddings=True)
        return np.asarray(q) @ np.asarray(d).T
    doc_mat, vocab = _bow_matrix(documents)
    q_mat = _bow_encode(queries, vocab, documents)
    return _normalise(q_mat) @ _normalise(doc_mat).T
