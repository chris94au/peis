from abc import ABC, abstractmethod
from typing import List, Optional, Tuple
from uuid import UUID
from datetime import datetime
from domain.entities import Article

class ArticleSearchRepository(ABC):
    @abstractmethod
    def searchByText(self, query: str) -> List[Article]:
        pass

    @abstractmethod
    def searchByTopic(self, topic: str) -> List[Article]:
        pass

    @abstractmethod
    def searchByDateRange(self, start_date: Optional[datetime], end_date: Optional[datetime]) -> List[Article]:
        pass

class EmbeddingGenerator(ABC):
    @abstractmethod
    def generate(self, text: str) -> List[float]:
        pass

class VectorRepository(ABC):
    @abstractmethod
    def saveEmbedding(self, entity_id: UUID, embedding: List[float]) -> None:
        pass

    @abstractmethod
    def similaritySearch(self, embedding: List[float], limit: int = 5) -> List[Tuple[UUID, float]]:
        pass