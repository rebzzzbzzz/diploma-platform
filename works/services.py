from sentence_transformers import SentenceTransformer
import numpy as np
from django.db import models

_model = None

def get_model():
    global _model
    if _model is None:
        print("⏳ Загрузка нейросети... (это происходит один раз)")
        _model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')
        print("✅ Нейросеть загружена!")
    return _model

def compute_embedding(text: str) -> list[float]:
    vec = get_model().encode(text, convert_to_numpy=True)
    return vec.tolist()

def cosine_similarity(a, b):
    a, b = np.array(a), np.array(b)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))

def get_similar_works(work, top_n=3):
    if not work.embedding:
        return []
    qs = work.__class__.objects.exclude(id=work.id)
    scored = []
    for w in qs:
        if w.embedding:
            scored.append((w, cosine_similarity(work.embedding, w.embedding)))
    scored.sort(key=lambda x: x[1], reverse=True)
    return [w for w, _ in scored[:top_n]]

def get_personal_recommendations(user, top_n=4):
    """Рекомендации на основе лайков пользователя: усредняем эмбеддинги
    понравившихся работ и ищем ближайшие к этому 'профилю вкуса'."""
    liked = list(user.work_likes.select_related('work'))
    if not liked:
        # Если лайков нет — показываем популярные
        from .models import Work
        return Work.objects.annotate(
            likes_count=models.Count('likes')
        ).order_by('-likes_count')[:top_n]

    # Средний вектор (профиль интересов)
    vectors = [w.work.embedding for w in liked if w.work.embedding]
    if not vectors:
        return []
    avg = np.mean(np.array(vectors), axis=0)

    from .models import Work
    candidates = Work.objects.exclude(likes__user=user).exclude(author=user)
    scored = []
    for w in candidates:
        if w.embedding:
            scored.append((w, cosine_similarity(avg.tolist(), w.embedding)))
    scored.sort(key=lambda x: x[1], reverse=True)
    return [w for w, _ in scored[:top_n]]