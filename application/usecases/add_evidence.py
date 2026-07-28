import uuid
from application.dtos import EvidenceDTO
from application.interfaces import EvidenceRepository, ClaimRepository
from application.exceptions import InvalidInputException, EntityNotFoundException
from domain.entities import Evidence

class AddEvidenceUseCase:
    def __init__(self, evidence_repository: EvidenceRepository, claim_repository: ClaimRepository):
        self.evidence_repository = evidence_repository
        self.claim_repository = claim_repository

    def execute(self, dto: EvidenceDTO) -> Evidence:
        if not dto.reference or not dto.reference.strip():
            raise InvalidInputException("Evidence reference darf nicht leer sein.")

        # Validierung, ob der verknüpfte Claim existiert
        claim = self.claim_repository.getById(dto.claimId)
        if not claim:
            raise EntityNotFoundException(f"Claim mit ID {dto.claimId} existiert nicht.")

        evidence = Evidence(
            id=uuid.uuid4(),
            claimId=dto.claimId,
            type=dto.type,
            reference=dto.reference,
            strength=dto.strength
        )
        self.evidence_repository.create(evidence)
        return evidence
