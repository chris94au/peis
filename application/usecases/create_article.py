import uuid
from application.dtos import ArticleDTO
from application.interfaces import ArticleRepository
from application.exceptions import InvalidInputException
from domain.entities import Article

class CreateArticleUseCase:
    def __init__(self, repository: ArticleRepository):
        self.repository = repository

    def execute(self, dto: ArticleDTO) -> Article:
        if not dto.title or not dto.title.strip():
            raise InvalidInputException("Article title darf nicht leer sein.")

        article = Article(
            id=uuid.uuid4(),
            title=dto.title,
            content=dto.content,
            publicationDate=dto.publicationDate,
            sourceId=dto.sourceId
        )
        self.repository.create(article)
        return article
