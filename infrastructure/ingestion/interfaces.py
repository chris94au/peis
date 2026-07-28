# infrastructure/ingestion/interfaces.py
from abc import ABC, abstractmethod
from typing import List
from uuid import UUID
from application.dtos import ArticleDTO

class ArticleSourceReader(ABC):
    @abstractmethod
    def fetch(self, url: str) -> str:
        """Ruft Rohdaten (XML, HTML, etc.) von einer Quelle ab."""
        pass

class ArticleParser(ABC):
    @abstractmethod
    def parse(self, raw_data: str, source_id: UUID) -> List[ArticleDTO]:
        """Konvertiert Rohdaten in standardisierte DTOs."""
        pass