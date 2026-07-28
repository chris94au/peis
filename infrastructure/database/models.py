# infrastructure/database/models.py
from sqlalchemy import Column, String, DateTime, Enum as SQLEnum, ForeignKey, Table
from sqlalchemy.orm import declarative_base, relationship
from domain.enums import ClaimType, ClaimStatus

Base = declarative_base()

# Assoziationstabelle für Article <-> Claim (da Claim unabhängig existieren kann)
article_claims = Table(
    'article_claims',
    Base.metadata,
    Column('article_id', String(36), ForeignKey('articles.id', ondelete='CASCADE'), primary_key=True),
    Column('claim_id', String(36), ForeignKey('claims.id', ondelete='CASCADE'), primary_key=True)
)

class SourceModel(Base):
    __tablename__ = 'sources'
    
    id = Column(String(36), primary_key=True)
    name = Column(String, nullable=False)
    url = Column(String, nullable=False)
    type = Column(String, nullable=False)
    description = Column(String)

class ArticleModel(Base):
    __tablename__ = 'articles'
    
    id = Column(String(36), primary_key=True)
    title = Column(String, nullable=False)
    content = Column(String, nullable=False)
    publicationDate = Column(DateTime, nullable=False)
    sourceId = Column(String(36), ForeignKey('sources.id', ondelete='CASCADE'), nullable=False)
    
    # Optional für zukünftige Erweiterungen
    source = relationship('SourceModel')

class ClaimModel(Base):
    __tablename__ = 'claims'
    
    id = Column(String(36), primary_key=True)
    statement = Column(String, nullable=False)
    claimType = Column(SQLEnum(ClaimType), nullable=False)
    status = Column(SQLEnum(ClaimStatus), nullable=False)
    
    # Beziehung zu Articles über Assoziationstabelle
    articles = relationship('ArticleModel', secondary=article_claims, backref='claims')

class EvidenceModel(Base):
    __tablename__ = 'evidence'
    
    id = Column(String(36), primary_key=True)
    claimId = Column(String(36), ForeignKey('claims.id', ondelete='CASCADE'), nullable=False)
    type = Column(String, nullable=False)
    reference = Column(String, nullable=False)
    strength = Column(String, nullable=False)
    
    claim = relationship('ClaimModel')