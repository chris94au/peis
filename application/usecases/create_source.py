import uuid
from application.dtos import SourceDTO
from application.interfaces import SourceRepository
from application.exceptions import InvalidInputException
from domain.entities import Source

class CreateSourceUseCase:
    def __init__(self, repository: SourceRepository):
        self.repository = repository

    def execute(self, dto: SourceDTO) -> Source:
        if not dto.name or not dto.name.strip():
            raise InvalidInputException("Source name darf nicht leer sein.")

        source = Source(
            id=uuid.uuid4(),
            name=dto.name,
            url=dto.url,
            type=dto.type,
            description=dto.description
        )
        self.repository.create(source)
        return source
