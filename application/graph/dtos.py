from dataclasses import dataclass
from uuid import UUID

@dataclass
class RelationDTO:
    source_id: UUID
    target_id: UUID
    relation_type: str

@dataclass
class NodeDTO:
    id: str
    type: str
    label: str

@dataclass
class EdgeDTO:
    source: str
    target: str
    relationType: str

@dataclass
class CreateRelationDTO:
    source_id: UUID
    target_id: UUID
    relation_type: str