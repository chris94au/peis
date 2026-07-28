from sqlalchemy import Column, String
from infrastructure.database.models import Base

class RelationModel(Base):
    __tablename__ = "graph_relations"

    id = Column(String, primary_key=True)
    source_id = Column(String, index=True, nullable=False)
    target_id = Column(String, index=True, nullable=False)
    relation_type = Column(String, nullable=False)