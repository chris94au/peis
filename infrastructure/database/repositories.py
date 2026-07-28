# infrastructure/database/repositories.py
from typing import List, Optional
from uuid import UUID
from sqlalchemy.orm import sessionmaker
from application.interfaces import SourceRepository, ArticleRepository, ClaimRepository, EvidenceRepository
from domain.entities import Source, Article, Claim, Evidence
from infrastructure.database.models import SourceModel, ArticleModel, ClaimModel, EvidenceModel, article_claims
from infrastructure.database.mappers import SourceMapper, ArticleMapper, ClaimMapper, EvidenceMapper

class SqliteSourceRepository(SourceRepository):
    def __init__(self, session_factory: sessionmaker):
        self.session_factory = session_factory

    def create(self, source: Source) -> None:
        with self.session_factory() as session:
            model = SourceMapper.to_model(source)
            session.add(model)
            session.commit()

    def getById(self, id: UUID) -> Optional[Source]:
        with self.session_factory() as session:
            model = session.query(SourceModel).filter_by(id=str(id)).first()
            return SourceMapper.to_domain(model)

    def getAll(self) -> List[Source]:
        with self.session_factory() as session:
            models = session.query(SourceModel).all()
            return [SourceMapper.to_domain(m) for m in models]

    def update(self, source: Source) -> None:
        with self.session_factory() as session:
            model = session.query(SourceModel).filter_by(id=str(source.id)).first()
            if model:
                model.name = source.name
                model.url = source.url
                model.type = source.type
                model.description = source.description
                session.commit()

    def delete(self, id: UUID) -> None:
        with self.session_factory() as session:
            model = session.query(SourceModel).filter_by(id=str(id)).first()
            if model:
                session.delete(model)
                session.commit()

class SqliteArticleRepository(ArticleRepository):
    def __init__(self, session_factory: sessionmaker):
        self.session_factory = session_factory

    def create(self, article: Article) -> None:
        with self.session_factory() as session:
            model = ArticleMapper.to_model(article)
            session.add(model)
            session.commit()

    def getById(self, id: UUID) -> Optional[Article]:
        with self.session_factory() as session:
            model = session.query(ArticleModel).filter_by(id=str(id)).first()
            return ArticleMapper.to_domain(model)

    def getAll(self) -> List[Article]:
        with self.session_factory() as session:
            models = session.query(ArticleModel).all()
            return [ArticleMapper.to_domain(m) for m in models]

    def findBySource(self, sourceId: UUID) -> List[Article]:
        with self.session_factory() as session:
            models = session.query(ArticleModel).filter_by(sourceId=str(sourceId)).all()
            return [ArticleMapper.to_domain(m) for m in models]

class SqliteClaimRepository(ClaimRepository):
    def __init__(self, session_factory: sessionmaker):
        self.session_factory = session_factory

    def create(self, claim: Claim) -> None:
        with self.session_factory() as session:
            model = ClaimMapper.to_model(claim)
            session.add(model)
            session.commit()

    def getById(self, id: UUID) -> Optional[Claim]:
        with self.session_factory() as session:
            model = session.query(ClaimModel).filter_by(id=str(id)).first()
            return ClaimMapper.to_domain(model)

    def findByArticle(self, articleId: UUID) -> List[Claim]:
        with self.session_factory() as session:
            # Nutzt die Assoziationstabelle
            models = session.query(ClaimModel).join(article_claims).filter(
                article_claims.c.article_id == str(articleId)
            ).all()
            return [ClaimMapper.to_domain(m) for m in models]

class SqliteEvidenceRepository(EvidenceRepository):
    def __init__(self, session_factory: sessionmaker):
        self.session_factory = session_factory

    def create(self, evidence: Evidence) -> None:
        with self.session_factory() as session:
            model = EvidenceMapper.to_model(evidence)
            session.add(model)
            session.commit()

    def getByClaim(self, claimId: UUID) -> List[Evidence]:
        with self.session_factory() as session:
            models = session.query(EvidenceModel).filter_by(claimId=str(claimId)).all()
            return [EvidenceMapper.to_domain(m) for m in models]