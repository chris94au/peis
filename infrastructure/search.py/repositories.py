from typing import List, Optional, Tuple
from uuid import UUID
from datetime import datetime
from sqlalchemy.orm import sessionmaker
from sqlalchemy import Column, String, Text
import json
import math

from application.search.interfaces import ArticleSearchRepository, VectorRepository
from domain.entities import Article
from infrastructure.database.models import ArticleModel, Base
from infrastructure.database.mappers import ArticleMapper

class EmbeddingModel(Base):
    __tablename__ = 'embeddings'
    entity_id = Column(String(36), primary_key=True)
    vector_json = Column(Text, nullable=False)

class SqliteArticleSearchRepository(ArticleSearchRepository):
    def __init__(self, session_factory: sessionmaker):
        self.session_factory = session_factory

    def searchByText(self, query: str) -> List[Article]:
        with self.session_factory() as session:
            search_term = f"%{query}%"
            models = session.query(ArticleModel).filter(
                (ArticleModel.title.ilike(search_term)) | 
                (ArticleModel.content.ilike(search_term))
            ).all()
            return [ArticleMapper.to_domain(m) for m in models]

    def searchByTopic(self, topic: str) -> List[Article]:
        return self.searchByText(topic)

    def searchByDateRange(self, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> List[Article]:
        with self.session_factory() as session:
            query = session.query(ArticleModel)
            if start_date:
                query = query.filter(ArticleModel.publicationDate >= start_date)
            if end_date:
                query = query.filter(ArticleModel.publicationDate <= end_date)
            models = query.all()
            return [ArticleMapper.to_domain(m) for m in models]

    def getById(self, id: UUID) -> Optional[Article]:
        with self.session_factory() as session:
            model = session.query(ArticleModel).filter_by(id=str(id)).first()
            return ArticleMapper.to_domain(model)

class SqliteVectorRepository(VectorRepository):
    def __init__(self, session_factory: sessionmaker):
        self.session_factory = session_factory

    def saveEmbedding(self, entity_id: UUID, embedding: List[float]) -> None:
        with self.session_factory() as session:
            existing = session.query(EmbeddingModel).filter_by(entity_id=str(entity_id)).first()
            vec_json = json.dumps(embedding)
            if existing:
                existing.vector_json = vec_json
            else:
                model = EmbeddingModel(entity_id=str(entity_id), vector_json=vec_json)
                session.add(model)
            session.commit()

    def similaritySearch(self, embedding: List[float], limit: int = 5) -> List[Tuple[UUID, float]]:
        with self.session_factory() as session:
            records = session.query(EmbeddingModel).all()
            scores = []
            for record in records:
                stored_vec = json.loads(record.vector_json)
                score = self._cosine_similarity(embedding, stored_vec)
                scores.append((UUID(record.entity_id), score))
            
            scores.sort(key=lambda x: x[1], reverse=True)
            return scores[:limit]

    def _cosine_similarity(self, v1: List[float], v2: List[float]) -> float:
        if not v1 or not v2 or len(v1) != len(v2):
            return 0.0
        dot = sum(a * b for a, b in zip(v1, v2))
        norm1 = math.sqrt(sum(a * a for a in v1))
        norm2 = math.sqrt(sum(b * b for b in v2))
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)