from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from uuid import UUID

@dataclass
class SourceDTO:
    name: str
    url: str
    type: str
    description: str

@dataclass
class ArticleDTO:
    title: str
    content: str
    publicationDate: datetime
    sourceId: UUID

@dataclass
class ClaimDTO:
    statement: str
    claimType: str
    status: str

@dataclass
class EvidenceDTO:
    claimId: UUID
    type: str
    reference: str
    strength: str
