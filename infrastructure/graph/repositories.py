import uuid
from typing import List, Optional, Tuple
from uuid import UUID
from sqlalchemy.orm import sessionmaker
from application.graph.interfaces import KnowledgeGraphRepository
from application.graph.dtos import RelationDTO, NodeDTO, EdgeDTO
from domain.enums import RelationType
from infrastructure.graph.models import RelationModel

class SqliteKnowledgeGraphRepository(KnowledgeGraphRepository):
    def __init__(self, session_factory: sessionmaker):
        self.session_factory = session_factory

    def addRelation(self, source_id: UUID, target_id: UUID, relation_type: RelationType) -> None:
        session = self.session_factory()
        try:
            existing = session.query(RelationModel).filter_by(
                source_id=str(source_id),
                target_id=str(target_id),
                relation_type=relation_type.value
            ).first()
            if existing:
                return

            model = RelationModel(
                id=str(uuid.uuid4()),
                source_id=str(source_id),
                target_id=str(target_id),
                relation_type=relation_type.value
            )
            session.add(model)
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def getRelations(self, entity_id: UUID, relation_type: Optional[RelationType] = None) -> List[RelationDTO]:
        session = self.session_factory()
        try:
            query = session.query(RelationModel).filter(
                (RelationModel.source_id == str(entity_id)) | (RelationModel.target_id == str(entity_id))
            )
            if relation_type:
                query = query.filter_by(relation_type=relation_type.value)
            
            models = query.all()
            return [
                RelationDTO(
                    source_id=UUID(m.source_id),
                    target_id=UUID(m.target_id),
                    relation_type=m.relation_type
                )
                for m in models
            ]
        finally:
            session.close()

    def findConnectedEntities(self, entity_id: UUID, relation_type: Optional[RelationType] = None) -> List[UUID]:
        session = self.session_factory()
        try:
            query = session.query(RelationModel).filter_by(source_id=str(entity_id))
            if relation_type:
                query = query.filter_by(relation_type=relation_type.value)
            
            models = query.all()
            return [UUID(m.target_id) for m in models]
        finally:
            session.close()

    def getGraphData(self) -> Tuple[List[NodeDTO], List[EdgeDTO]]:
        session = self.session_factory()
        try:
            models = session.query(RelationModel).all()
            edges = []
            node_ids = set()
            for m in models:
                edges.append(EdgeDTO(
                    source=m.source_id,
                    target=m.target_id,
                    relationType=m.relation_type
                ))
                node_ids.add(m.source_id)
                node_ids.add(m.target_id)
            
            nodes = [
                NodeDTO(id=nid, type="ENTITY", label=f"Entity {nid[:8]}")
                for nid in node_ids
            ]
            return nodes, edges
        finally:
            session.close()