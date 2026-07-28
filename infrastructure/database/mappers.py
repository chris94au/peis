# infrastructure/database/mappers.py
from uuid import UUID
from domain.entities import Source, Article, Claim, Evidence
from infrastructure.database.models import SourceModel, ArticleModel, ClaimModel, EvidenceModel

class SourceMapper:
    @staticmethod
    def to_domain(model: SourceModel) -> Source:
        if not model:
            return None
        return Source(
            id=UUID(model.id),
            name=model.name,
            url=model.url,
            type=model.type,
            description=model.description
        )

    @staticmethod
    def to_model(entity: Source) -> SourceModel:
        return SourceModel(
            id=str(entity.id),
            name=entity.name,
            url=entity.url,
            type=entity.type,
            description=entity.description
        )

class ArticleMapper:
    @staticmethod
    def to_domain(model: ArticleModel) -> Article:
        if not model:
            return None
        return Article(
            id=UUID(model.id),
            title=model.title,
            content=model.content,
            publicationDate=model.publicationDate,
            sourceId=UUID(model.sourceId)
        )

    @staticmethod
    def to_model(entity: Article) -> ArticleModel:
        return ArticleModel(
            id=str(entity.id),
            title=entity.title,
            content=entity.content,
            publicationDate=entity.publicationDate,
            sourceId=str(entity.sourceId)
        )

class ClaimMapper:
    @staticmethod
    def to_domain(model: ClaimModel) -> Claim:
        if not model:
            return None
        return Claim(
            id=UUID(model.id),
            statement=model.statement,
            claimType=model.claimType,
            status=model.status
        )

    @staticmethod
    def to_model(entity: Claim) -> ClaimModel:
        return ClaimModel(
            id=str(entity.id),
            statement=entity.statement,
            claimType=entity.claimType,
            status=entity.status
        )

class EvidenceMapper:
    @staticmethod
    def to_domain(model: EvidenceModel) -> Evidence:
        if not model:
            return None
        return Evidence(
            id=UUID(model.id),
            claimId=UUID(model.claimId),
            type=model.type,
            reference=model.reference,
            strength=model.strength
        )

    @staticmethod
    def to_model(entity: Evidence) -> EvidenceModel:
        return EvidenceModel(
            id=str(entity.id),
            claimId=str(entity.claimId),
            type=entity.type,
            reference=entity.reference,
            strength=entity.strength
        )