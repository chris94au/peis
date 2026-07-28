from dataclasses import dataclass
from datetime import datetime
from uuid import UUID
from typing import Optional

from .enums import ClaimType, ClaimStatus

@dataclass
class Source:
    id: UUID
    name: str
    url: str
    type: str
    description: str
    # Später erweiterbar: reliabilityScore, transparencyScore, biasNotes

@dataclass
class Article:
    id: UUID
    title: str
    content: str
    publicationDate: datetime
    sourceId: UUID

@dataclass
class Claim:
    id: UUID
    statement: str
    claimType: ClaimType
    status: ClaimStatus

@dataclass
class Evidence:
    id: UUID
    claimId: UUID
    type: str
    reference: str
    strength: str

@dataclass
class Topic:
    id: UUID
    name: str