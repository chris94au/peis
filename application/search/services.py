from typing import List, Optional, Tuple
from datetime import datetime
from domain.entities import Article
from application.search.interfaces import ArticleSearchRepository, VectorRepository, EmbeddingGenerator
from application.exceptions import InvalidInputException

class ArticleSearchService:
    def __init__(
        self, 
        search_repository: ArticleSearchRepository, 
        vector_repository: Optional[VectorRepository] = None, 
        embedding_generator: Optional[EmbeddingGenerator] = None
    ):
        self.search_repository = search_repository
        self.vector_repository = vector_repository
        self.embedding_generator = embedding_generator

    def searchByText(self, query: str) -> List[Article]:
        if not query or not query.strip():
            return []
        return self.search_repository.searchByText(query.strip())

    def searchByTopic(self, topic: str) -> List[Article]:
        if not topic or not topic.strip():
            return []
        return self.search_repository.searchByTopic(topic.strip())

    def searchByDateRange(self, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> List[Article]:
        if start_date and end_date and start_date > end_date:
            raise InvalidInputException("Startdatum darf nicht nach dem Enddatum liegen.")
        return self.search_repository.searchByDateRange(start_date, end_date)

    def searchSemantic(self, query: str, limit: int = 5) -> List[Tuple[Article, float]]:
        if not self.embedding_generator or not self.vector_repository:
            raise RuntimeError("Semantische Suche ist nicht konfiguriert.")
        if not query or not query.strip():
            return []
        
        embedding = self.embedding_generator.generate(query)
        matches = self.vector_repository.similaritySearch(embedding, limit=limit)
        
        results = []
        for entity_id, score in matches:
            article = self.search_repository.getById(entity_id) if hasattr(self.search_repository, 'getById') else None
            if article:
                results.append((article, score))
        return results