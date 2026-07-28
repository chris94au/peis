from abc import ABC, abstractmethod
from typing import List, Optional, Tuple
from uuid import UUID
from domain.enums import RelationType
from application.graph.dtos import NodeDTO, EdgeDTO, RelationDTO

class KnowledgeGraphRepository(ABC):
    @abstractmethod
    def addRelation(self, source_id: UUID, target_id: UUID, relation_type: RelationType) -> None:
        pass

    @abstractmethod
    def getRelations(self, entity_id: UUID, relation_type: Optional[RelationType] = None) -> List[RelationDTO]:
        pass

    @abstractmethod
    def findConnectedEntities(self, entity_id: UUID, relation_type: Optional[RelationType] = None) -> List[UUID]:
        pass

    @abstractmethod
    def getGraphData(self) -> Tuple[List[NodeDTO], List[EdgeDTO]]:
        """Bereitet Datenstruktur für spätere UI-Visualisierung vor."""
        pass