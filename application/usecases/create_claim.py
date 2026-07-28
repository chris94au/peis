import uuid
from application.dtos import ClaimDTO
from application.interfaces import ClaimRepository
from application.exceptions import InvalidInputException
from domain.entities import Claim
from domain.enums import ClaimType, ClaimStatus

class CreateClaimUseCase:
    def __init__(self, repository: ClaimRepository):
        self.repository = repository

    def execute(self, dto: ClaimDTO) -> Claim:
        if not dto.statement or not dto.statement.strip():
            raise InvalidInputException("Claim statement darf nicht leer sein.")

        try:
            c_type = ClaimType(dto.claimType)
            c_status = ClaimStatus(dto.status)
        except ValueError:
            raise InvalidInputException("Ungültiger claimType oder status.")

        claim = Claim(
            id=uuid.uuid4(),
            statement=dto.statement,
            claimType=c_type,
            status=c_status
        )
        self.repository.create(claim)
        return claim
