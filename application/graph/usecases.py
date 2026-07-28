from typing import List, Optional
from uuid import UUID
from application.graph.dtos import CreateRelationDTO
from application.graph.interfaces import KnowledgeGraphRepository
from application.exceptions import InvalidInputException
from domain.enums import RelationType

class CreateRelationUseCase:
    def __init__(self, graph_repository: KnowledgeGraphRepository):
        self.repository = graph_repository

    def execute(self, dto: CreateRelationDTO) -> None:
        try:
            rel_type = RelationType(dto.relation_type)
        except ValueError:
            raise InvalidInputException(f"Ungültiger Relationstyp: {dto.relation_type}")

        if dto.source_id == dto.target_id:
            raise InvalidInputException("Eine Entität kann keine Relation zu sich selbst haben.")

        self.repository.addRelation(dto.source_id, dto.target_id, rel_type)


class FindRelatedInformationUseCase:
    def __init__(self, graph_repository: KnowledgeGraphRepository):
        self.repository = graph_repository

    def execute(self, entity_id: UUID, relation_type: Optional[str] = None) -> List[UUID]:
        rel_enum = None
        if relation_type:
            try:
                rel_enum = RelationType(relation_type)
            except ValueError:
                raise InvalidInputException(f"Ungültiger Relationstyp: {relation_type}")
        
        return self.repository.findConnectedEntities(entity_id, rel_enum)


class FindEvidenceForClaimUseCase:
    def __init__(self, graph_repository: KnowledgeGraphRepository):
        self.repository = graph_repository

    def execute(self, claim_id: UUID) -> List[UUID]:
        return self.repository.findConnectedEntities(claim_id, RelationType.SUPPORTED_BY)