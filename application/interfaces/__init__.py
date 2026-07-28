from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from domain.entities import Source, Article, Claim, Evidence

class SourceRepository(ABC):
    @abstractmethod
    def create(self, source: Source) -> None:
        pass
        
    @abstractmethod
    def getById(self, id: UUID) -> Optional[Source]:
        pass
        
    @abstractmethod
    def getAll(self) -> List[Source]:
        pass
        
    @abstractmethod
    def update(self, source: Source) -> None:
        pass
        
    @abstractmethod
    def delete(self, id: UUID) -> None:
        pass

class ArticleRepository(ABC):
    @abstractmethod
    def create(self, article: Article) -> None:
        pass
        
    @abstractmethod
    def getById(self, id: UUID) -> Optional[Article]:
        pass
        
    @abstractmethod
    def getAll(self) -> List[Article]:
        pass
        
    @abstractmethod
    def findBySource(self, sourceId: UUID) -> List[Article]:
        pass

class ClaimRepository(ABC):
    @abstractmethod
    def create(self, claim: Claim) -> None:
        pass
        
    @abstractmethod
    def getById(self, id: UUID) -> Optional[Claim]:
        pass
        
    @abstractmethod
    def findByArticle(self, articleId: UUID) -> List[Claim]:
        pass

class EvidenceRepository(ABC):
    @abstractmethod
    def create(self, evidence: Evidence) -> None:
        pass
        
    @abstractmethod
    def getByClaim(self, claimId: UUID) -> List[Evidence]:
        pass
