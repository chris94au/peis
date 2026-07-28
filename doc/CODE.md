<documents>
<document index="1">
<source>project-tree-structure.txt</source>
<document_content>
peis
├── application
│   ├── analysis
│   │   ├── dtos.py
│   │   ├── exceptions.py
│   │   ├── interfaces.py
│   │   ├── usecases.py
│   │   └── validators.py
│   ├── interfaces
│   │   └── __init__.py
│   ├── prompts
│   │   └── templates.py
│   ├── search
│   │   ├── interfaces.py
│   │   └── services.py
│   ├── usecases
│   │   ├── __init__.py
│   │   ├── add_evidence.py
│   │   ├── create_article.py
│   │   ├── create_claim.py
│   │   └── create_source.py
│   ├── dtos.py
│   └── exceptions.py
├── doc
│   └── CODE.md
├── domain
│   ├── entities.py
│   └── enums.py
├── infrastructure
│   ├── ai
│   │   └── ollama_provider.py
│   ├── database
│   │   ├── di.py
│   │   ├── manager.py
│   │   ├── mappers.py
│   │   ├── models.py
│   │   └── repositories.py
│   ├── ingestion
│   │   ├── exceptions.py
│   │   ├── interfaces.py
│   │   ├── normalizer.py
│   │   ├── pipeline.py
│   │   ├── rss.py
│   │   ├── test_ingestion.py
│   │   └── web.py
│   └── search.py
│       ├── embeddings.py
│       └── repositories.py
├── tests
│   └── test_ai_analysis.py
├── ARCHITECTURE.md
├── LICENSE
├── PROJECT_MANIFEST.md
└── README.md
</document_content>
</document>
<document index="2">
<source>e:\Neuer Workspace\peis\peis\application\analysis\dtos.py</source>
<document_content>
from dataclasses import dataclass
from typing import List

@dataclass
class SummaryDTO:
    short_summary: str
    main_points: List[str]
    topics: List[str]

@dataclass
class ExtractedClaimDTO:
    statement: str
    claimType: str  # FACTUAL, STATISTICAL, CAUSAL, PREDICTION, OPINION

@dataclass
class ArgumentDTO:
    thesis: str
    justification: str
    counterargument: str
</document_content>
</document>
<document index="3">
<source>e:\Neuer Workspace\peis\peis\application\analysis\exceptions.py</source>
<document_content>
from application.exceptions import ApplicationException

class AIAnalysisException(ApplicationException):
    """Wird geworfen, wenn die KI nicht erreichbar ist, ungültige Antworten liefert oder Parsing-Fehler auftreten."""
    pass
</document_content>
</document>
<document index="4">
<source>e:\Neuer Workspace\peis\peis\application\analysis\interfaces.py</source>
<document_content>
from abc import ABC, abstractmethod

class LanguageModelProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str:
        """Generiert eine Textantwort basierend auf einem Prompt."""
        pass

    @abstractmethod
    def analyze(text: str) -> str:
        """Führt eine strukturierte Analyse auf einem Text durch."""
        pass
</document_content>
</document>
<document index="5">
<source>e:\Neuer Workspace\peis\peis\application\analysis\usecases.py</source>
<document_content>
from domain.entities import Article
from application.analysis.interfaces import LanguageModelProvider
from application.analysis.dtos import SummaryDTO, ExtractedClaimDTO, ArgumentDTO
from application.analysis.validators import AIOutputValidator
from application.analysis.exceptions import AIAnalysisException
from application.prompts.templates import (
    SUMMARIZATION_PROMPT_TEMPLATE,
    CLAIM_EXTRACTION_PROMPT_TEMPLATE,
    ARGUMENT_ANALYSIS_PROMPT_TEMPLATE
)

class SummarizeArticleUseCase:
    def __init__(self, provider: LanguageModelProvider):
        self.provider = provider

    def execute(self, article: Article) -> SummaryDTO:
        prompt = SUMMARIZATION_PROMPT_TEMPLATE.format(content=article.content)
        try:
            raw_response = self.provider.generate(prompt)
            data = AIOutputValidator.validate_json(raw_response)
            AIOutputValidator.validate_summary(data)
            return SummaryDTO(
                short_summary=data["short_summary"],
                main_points=data["main_points"],
                topics=data["topics"]
            )
        except AIAnalysisException as e:
            raise e
        except Exception as e:
            raise AIAnalysisException(f"Fehler bei der Artikelzusammenfassung: {e}")

class ExtractClaimsUseCase:
    def __init__(self, provider: LanguageModelProvider):
        self.provider = provider

    def execute(self, text: str) -> list[ExtractedClaimDTO]:
        prompt = CLAIM_EXTRACTION_PROMPT_TEMPLATE.format(content=text)
        try:
            raw_response = self.provider.generate(prompt)
            data = AIOutputValidator.validate_json(raw_response)
            AIOutputValidator.validate_claims(data)
            return [
                ExtractedClaimDTO(statement=item["statement"], claimType=item["claimType"])
                for item in data
            ]
        except AIAnalysisException as e:
            raise e
        except Exception as e:
            raise AIAnalysisException(f"Fehler bei der Claim-Extraktion: {e}")

class ExtractArgumentsUseCase:
    def __init__(self, provider: LanguageModelProvider):
        self.provider = provider

    def execute(self, text: str) -> ArgumentDTO:
        prompt = ARGUMENT_ANALYSIS_PROMPT_TEMPLATE.format(content=text)
        try:
            raw_response = self.provider.generate(prompt)
            data = AIOutputValidator.validate_json(raw_response)
            AIOutputValidator.validate_argument(data)
            return ArgumentDTO(
                thesis=data["thesis"],
                justification=data["justification"],
                counterargument=data["counterargument"]
            )
        except AIAnalysisException as e:
            raise e
        except Exception as e:
            raise AIAnalysisException(f"Fehler bei der Argument-Analyse: {e}")
</document_content>
</document>
<document index="6">
<source>e:\Neuer Workspace\peis\peis\application\analysis\validators.py</source>
<document_content>
import json
from application.analysis.exceptions import AIAnalysisException

class AIOutputValidator:
    @staticmethod
    def validate_json(raw_output: str) -> dict | list:
        try:
            cleaned = raw_output.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            return json.loads(cleaned.strip())
        except json.JSONDecodeError as e:
            raise AIAnalysisException(f"Ungültige JSON-Struktur von der KI: {e}")

    @staticmethod
    def validate_summary(data: dict) -> None:
        required = ["short_summary", "main_points", "topics"]
        for field in required:
            if field not in data:
                raise AIAnalysisException(f"Erforderliches Feld '{field}' fehlt in der Zusammenfassung.")

    @staticmethod
    def validate_claims(data: list) -> None:
        if not isinstance(data, list):
            raise AIAnalysisException("Claims-Ausgabe muss eine JSON-Liste sein.")
        valid_types = {"FACTUAL", "STATISTICAL", "CAUSAL", "PREDICTION", "OPINION"}
        for item in data:
            if not isinstance(item, dict) or "statement" not in item or "claimType" not in item:
                raise AIAnalysisException("Claim-Eintrag hat ungültiges Format oder Pflichtfelder fehlen.")
            if item["claimType"] not in valid_types:
                raise AIAnalysisException(f"Ungültiger Claim-Typ: {item['claimType']}")

    @staticmethod
    def validate_argument(data: dict) -> None:
        required = ["thesis", "justification", "counterargument"]
        for field in required:
            if field not in data:
                raise AIAnalysisException(f"Erforderliches Feld '{field}' fehlt in der Argument-Analyse.")
</document_content>
</document>
<document index="7">
<source>e:\Neuer Workspace\peis\peis\application\dtos.py</source>
<document_content>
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

</document_content>
</document>
<document index="8">
<source>e:\Neuer Workspace\peis\peis\application\exceptions.py</source>
<document_content>
class ApplicationException(Exception):
    """Basis-Klasse für alle Application Exceptions."""
    pass

class InvalidInputException(ApplicationException):
    """Wird geworfen, wenn Validierungen auf Application-Ebene fehlschlagen."""
    pass

class EntityNotFoundException(ApplicationException):
    """Wird geworfen, wenn eine angeforderte Entität nicht im Repository existiert."""
    pass

</document_content>
</document>
<document index="9">
<source>e:\Neuer Workspace\peis\peis\application\interfaces\__init__.py</source>
<document_content>
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from domain.entities import Source, Article, Claim, Evidence

class SourceRepository(ABC):
    @abstractmethod
    def create(self, source: Source) -> None:
        pass
        
    @abstractmethod
    def getById(self, id: UUID) -> Optional[Source]:
        pass
        
    @abstractmethod
    def getAll(self) -> List[Source]:
        pass
        
    @abstractmethod
    def update(self, source: Source) -> None:
        pass
        
    @abstractmethod
    def delete(self, id: UUID) -> None:
        pass

class ArticleRepository(ABC):
    @abstractmethod
    def create(self, article: Article) -> None:
        pass
        
    @abstractmethod
    def getById(self, id: UUID) -> Optional[Article]:
        pass
        
    @abstractmethod
    def getAll(self) -> List[Article]:
        pass
        
    @abstractmethod
    def findBySource(self, sourceId: UUID) -> List[Article]:
        pass

class ClaimRepository(ABC):
    @abstractmethod
    def create(self, claim: Claim) -> None:
        pass
        
    @abstractmethod
    def getById(self, id: UUID) -> Optional[Claim]:
        pass
        
    @abstractmethod
    def findByArticle(self, articleId: UUID) -> List[Claim]:
        pass

class EvidenceRepository(ABC):
    @abstractmethod
    def create(self, evidence: Evidence) -> None:
        pass
        
    @abstractmethod
    def getByClaim(self, claimId: UUID) -> List[Evidence]:
        pass

</document_content>
</document>
<document index="10">
<source>e:\Neuer Workspace\peis\peis\application\prompts\templates.py</source>
<document_content>
SUMMARIZATION_PROMPT_TEMPLATE = """
Analysiere den folgenden Artikel und erstelle eine strukturierte Zusammenfassung im JSON-Format mit exakt folgenden Schlüsseln:
- "short_summary": Eine kurze Zusammenfassung als String.
- "main_points": Eine Liste von Hauptpunkten (Strings).
- "topics": Eine Liste von erkannten Themen (Strings).

WICHTIG: Keine Bewertung oder Wahrheitsprüfung. Nur strukturieren.

Artikel:
{content}
"""

CLAIM_EXTRACTION_PROMPT_TEMPLATE = """
Extrahiere einzelne Aussagen (Claims) aus dem folgenden Text.
Unterstützte Typen für "claimType": FACTUAL, STATISTICAL, CAUSAL, PREDICTION, OPINION.
Gib das Ergebnis als JSON-Liste von Objekten zurück mit den Schlüsseln "statement" und "claimType".
Keine Wahrheitsbewertung (kein TRUE/FALSE).

Text:
{content}
"""

ARGUMENT_ANALYSIS_PROMPT_TEMPLATE = """
Analysiere den Text und extrahiere Argumentationsstrukturen im JSON-Format mit exakt den Schlüsseln:
- "thesis": Die These als String.
- "justification": Die Begründung als String.
- "counterargument": Das Gegenargument als String.

Text:
{content}
"""
</document_content>
</document>
<document index="11">
<source>e:\Neuer Workspace\peis\peis\application\search\interfaces.py</source>
<document_content>
from abc import ABC, abstractmethod
from typing import List, Optional, Tuple
from uuid import UUID
from datetime import datetime
from domain.entities import Article

class ArticleSearchRepository(ABC):
    @abstractmethod
    def searchByText(self, query: str) -> List[Article]:
        pass

    @abstractmethod
    def searchByTopic(self, topic: str) -> List[Article]:
        pass

    @abstractmethod
    def searchByDateRange(self, start_date: Optional[datetime], end_date: Optional[datetime]) -> List[Article]:
        pass

class EmbeddingGenerator(ABC):
    @abstractmethod
    def generate(self, text: str) -> List[float]:
        pass

class VectorRepository(ABC):
    @abstractmethod
    def saveEmbedding(self, entity_id: UUID, embedding: List[float]) -> None:
        pass

    @abstractmethod
    def similaritySearch(self, embedding: List[float], limit: int = 5) -> List[Tuple[UUID, float]]:
        pass
</document_content>
</document>
<document index="12">
<source>e:\Neuer Workspace\peis\peis\application\search\services.py</source>
<document_content>
from typing import List, Optional, Tuple
from datetime import datetime
from domain.entities import Article
from application.search.interfaces import ArticleSearchRepository, VectorRepository, EmbeddingGenerator
from application.exceptions import InvalidInputException

class ArticleSearchService:
    def __init__(
        self, 
        search_repository: ArticleSearchRepository, 
        vector_repository: Optional[VectorRepository] = None, 
        embedding_generator: Optional[EmbeddingGenerator] = None
    ):
        self.search_repository = search_repository
        self.vector_repository = vector_repository
        self.embedding_generator = embedding_generator

    def searchByText(self, query: str) -> List[Article]:
        if not query or not query.strip():
            return []
        return self.search_repository.searchByText(query.strip())

    def searchByTopic(self, topic: str) -> List[Article]:
        if not topic or not topic.strip():
            return []
        return self.search_repository.searchByTopic(topic.strip())

    def searchByDateRange(self, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> List[Article]:
        if start_date and end_date and start_date > end_date:
            raise InvalidInputException("Startdatum darf nicht nach dem Enddatum liegen.")
        return self.search_repository.searchByDateRange(start_date, end_date)

    def searchSemantic(self, query: str, limit: int = 5) -> List[Tuple[Article, float]]:
        if not self.embedding_generator or not self.vector_repository:
            raise RuntimeError("Semantische Suche ist nicht konfiguriert.")
        if not query or not query.strip():
            return []
        
        embedding = self.embedding_generator.generate(query)
        matches = self.vector_repository.similaritySearch(embedding, limit=limit)
        
        results = []
        for entity_id, score in matches:
            article = self.search_repository.getById(entity_id) if hasattr(self.search_repository, 'getById') else None
            if article:
                results.append((article, score))
        return results
</document_content>
</document>
<document index="13">
<source>e:\Neuer Workspace\peis\peis\application\usecases\add_evidence.py</source>
<document_content>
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

</document_content>
</document>
<document index="14">
<source>e:\Neuer Workspace\peis\peis\application\usecases\create_article.py</source>
<document_content>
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

</document_content>
</document>
<document index="15">
<source>e:\Neuer Workspace\peis\peis\application\usecases\create_claim.py</source>
<document_content>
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

</document_content>
</document>
<document index="16">
<source>e:\Neuer Workspace\peis\peis\application\usecases\create_source.py</source>
<document_content>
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

</document_content>
</document>
<document index="17">
<source>e:\Neuer Workspace\peis\peis\application\usecases\__init__.py</source>
<document_content>
from .create_source import CreateSourceUseCase
from .create_article import CreateArticleUseCase
from .create_claim import CreateClaimUseCase
from .add_evidence import AddEvidenceUseCase

</document_content>
</document>
<document index="18">
<source>e:\Neuer Workspace\peis\peis\ARCHITECTURE.md</source>
<document_content>
# Architektur-Dokumentation: Personal Epistemic Information System (PEIS)

## Architekturstil: Clean Architecture

Das Projekt verfolgt strikt die Prinzipien der Clean Architecture. Die Abhängigkeiten (Dependency Rule) zeigen ausschließlich von außen nach innen. Die innerste Schicht (Domain) ist vollkommen isoliert von technischen Details wie Datenbanken, Frameworks oder UIs.

## Layer-Beschreibung und Verantwortlichkeiten

### 1. Domain Layer (`/domain`)
- **Inhalt:** Entities (`Source`, `Article`, `Claim`, `Evidence`), Value Objects, Domain Rules, Domain Exceptions, Enums.
- **Verantwortlichkeit:** Kapselung der reinen Geschäftslogik und des fachlichen Kerns.
- **Regeln:** KEINE Datenbankmodelle (keine ORM-Annotationen), KEINE HTTP/Netzwerk-Calls, KEINE Framework-Abhängigkeiten. Dieser Layer darf keine anderen Projekt-Layer importieren.

### 2. Application Layer (`/application`)
- **Inhalt:** Use Cases, Application Services, DTOs, Repository-Interfaces, Exceptions.
- **Verantwortlichkeit:** Orchestrierung der Geschäftslogik. Implementiert den konkreten Workflow des PEIS.
- **Regeln:** Kennt die Domain-Schicht. Definiert Interfaces, die von der Infrastructure implementiert werden (Dependency Inversion). Darf KEINE Frameworks oder Persistenz-Technologien (SQLite, ORM) beinhalten.
- **Use Case Pattern:** Isoliert jeden fachlichen Ablauf in einer eigenen Klasse (z.B. `CreateSourceUseCase`). Validiert eingehende DTOs, erzeugt Domain Entities, und delegiert die Persistenz an abstrahierte Repositories.
- **Repository Interface Pattern:** Das Application Layer definiert *was* gespeichert oder geladen werden muss (via `abc.ABC`), aber nicht *wie*. Die konkrete Implementierung erfolgt im Infrastructure Layer.

### 3. Infrastructure Layer (`/infrastructure`)
- **Inhalt:** Datenbank-Adapter, konkrete Repository-Implementierungen, Dateisystem-Zugriff, externe APIs.
- **Verantwortlichkeit:** Technische Persistenz und I/O-Operationen.
- **Regeln:** Implementiert die Interfaces aus dem Application Layer. Kennt Application und Domain Layer.

### 4. Presentation Layer (`/presentation`)
- **Inhalt:** UI, Controller, Views, User Interaction.
- **Verantwortlichkeit:** Entgegennahme von Benutzereingaben und Darstellung von Daten.
- **Regeln:** Kommuniziert ausschließlich mit dem Application Layer.

## Designentscheidungen
- **Dependency Inversion:** Um die Domain von der Persistenz zu entkoppeln, werden Repository-Interfaces im Application Layer definiert. Die Infrastructure implementiert diese.
- **Trennung von Domain und Persistenz:** Entities sind reine Datenstrukturen (z.B. Python Dataclasses).
- **Fokus auf Systemzweck:** Das System entscheidet nicht, was wahr ist, sondern strukturiert `Claims` und `Evidence`, um rationale Informationsverarbeitung zu ermöglichen.

Markdown
## Infrastructure Layer Entscheidungen
- **Datenbank & ORM:** Als persistenter Datenspeicher wurde **SQLite** gewählt. Es erfordert keine Serverinfrastruktur und erfüllt das Ziel einer rein lokalen, persönlichen Anwendung. Zur Abstraktion wird das ORM **SQLAlchemy** eingesetzt.
- **Mapping Pattern (Data Mapper):** ORM-Modelle (Infrastructure) und Entities (Domain) sind strikt getrennt. Um dies zu gewährleisten, wurden Mapper-Klassen (z.B. `SourceMapper`) implementiert. Sie übersetzen bei Lese-/Schreibvorgängen zwischen reinen Python-Dataclasses und SQLAlchemy-Modellen, wodurch der Domain-Code absolut frei von ORM-Annotationen bleibt.
- **Repository Implementierung:** Die Repositories im Infrastructure-Layer delegieren persistente Aufrufe über SQLAlchemy-Sessions an die Datenbank. Jede Interaktion (`create`, `getById`, `delete`) ist in einem eigenen Session-Kontext transaktionssicher gekapselt. Für relationale Abfragen wie `findByArticle` für Claims (die als unabhängige Entity existieren können) wurde eine ORM-Assoziationstabelle implementiert, ohne das fachliche Domain-Modell anzutasten.
- **Dependency Injection (Composition Root):** Der Infrastructure-Layer verfügt über einen `InfrastructureContainer`. Die Einstiegsebene (z.B. das Presentation-Layer in `main.py`) nutzt diesen, um alle Abhängigkeiten aufzulösen, ohne dass die `Application`-Schicht Kenntnis über `SQLite` erlangt.

Markdown
- **Ingestion Pipeline:** Externe Informationsquellen werden über das Modul `/infrastructure/ingestion` importiert. 
  - **Strikter Datenfluss:** Source Reading -> Parsing -> Normalization -> Application Use Case. 
  - Keine direkte Kopplung an die Datenbank. Die Ingestion-Logik erzeugt lediglich `ArticleDTO`s und delegiert die Speicherung vollständig an den Application Layer (z.B. `CreateArticleUseCase`).
  - **Sicherheit:** Alle Reader (RSS, Web) sind mit Timeouts und maximalen Dateigrößen-Limits abgesichert, um Speicherüberläufe und Blockaden zu verhindern.
  - **Abstraktion:** Die Kommunikation mit externen Quellen erfolgt über die Interfaces `ArticleSourceReader` und `ArticleParser`.
</document_content>
</document>
<document index="19">
<source>e:\Neuer Workspace\peis\peis\doc\CODE.md</source>
<document_content>
<documents>
<document index="2">
<source>project-tree-structure.txt</source>
<document_content>
peis
├── application
│   ├── interfaces
│   │   └── __init__.py
│   ├── search
│   │   ├── interfaces.py
│   │   └── services.py
│   ├── usecases
│   │   ├── __init__.py
│   │   ├── add_evidence.py
│   │   ├── create_article.py
│   │   ├── create_claim.py
│   │   └── create_source.py
│   ├── dtos.py
│   └── exceptions.py
├── doc
│   └── CODE.md
├── domain
│   ├── entities.py
│   └── enums.py
├── infrastructure
│   ├── database
│   │   ├── di.py
│   │   ├── manager.py
│   │   ├── mappers.py
│   │   ├── models.py
│   │   └── repositories.py
│   ├── ingestion
│   │   ├── exceptions.py
│   │   ├── interfaces.py
│   │   ├── normalizer.py
│   │   ├── pipeline.py
│   │   ├── rss.py
│   │   ├── test_ingestion.py
│   │   └── web.py
│   └── search.py
│       ├── embeddings.py
│       └── repositories.py
├── ARCHITECTURE.md
├── LICENSE
├── PROJECT_MANIFEST.md
└── README.md
</document_content>
</document>
<document index="3">
<source>e:\Neuer Workspace\peis\peis\application\dtos.py</source>
<document_content>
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

</document_content>
</document>
<document index="4">
<source>e:\Neuer Workspace\peis\peis\application\exceptions.py</source>
<document_content>
class ApplicationException(Exception):
    """Basis-Klasse für alle Application Exceptions."""
    pass

class InvalidInputException(ApplicationException):
    """Wird geworfen, wenn Validierungen auf Application-Ebene fehlschlagen."""
    pass

class EntityNotFoundException(ApplicationException):
    """Wird geworfen, wenn eine angeforderte Entität nicht im Repository existiert."""
    pass

</document_content>
</document>
<document index="5">
<source>e:\Neuer Workspace\peis\peis\application\interfaces\__init__.py</source>
<document_content>
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from domain.entities import Source, Article, Claim, Evidence

class SourceRepository(ABC):
    @abstractmethod
    def create(self, source: Source) -> None:
        pass
        
    @abstractmethod
    def getById(self, id: UUID) -> Optional[Source]:
        pass
        
    @abstractmethod
    def getAll(self) -> List[Source]:
        pass
        
    @abstractmethod
    def update(self, source: Source) -> None:
        pass
        
    @abstractmethod
    def delete(self, id: UUID) -> None:
        pass

class ArticleRepository(ABC):
    @abstractmethod
    def create(self, article: Article) -> None:
        pass
        
    @abstractmethod
    def getById(self, id: UUID) -> Optional[Article]:
        pass
        
    @abstractmethod
    def getAll(self) -> List[Article]:
        pass
        
    @abstractmethod
    def findBySource(self, sourceId: UUID) -> List[Article]:
        pass

class ClaimRepository(ABC):
    @abstractmethod
    def create(self, claim: Claim) -> None:
        pass
        
    @abstractmethod
    def getById(self, id: UUID) -> Optional[Claim]:
        pass
        
    @abstractmethod
    def findByArticle(self, articleId: UUID) -> List[Claim]:
        pass

class EvidenceRepository(ABC):
    @abstractmethod
    def create(self, evidence: Evidence) -> None:
        pass
        
    @abstractmethod
    def getByClaim(self, claimId: UUID) -> List[Evidence]:
        pass

</document_content>
</document>
<document index="6">
<source>e:\Neuer Workspace\peis\peis\application\search\interfaces.py</source>
<document_content>
from abc import ABC, abstractmethod
from typing import List, Optional, Tuple
from uuid import UUID
from datetime import datetime
from domain.entities import Article

class ArticleSearchRepository(ABC):
    @abstractmethod
    def searchByText(self, query: str) -> List[Article]:
        pass

    @abstractmethod
    def searchByTopic(self, topic: str) -> List[Article]:
        pass

    @abstractmethod
    def searchByDateRange(self, start_date: Optional[datetime], end_date: Optional[datetime]) -> List[Article]:
        pass

class EmbeddingGenerator(ABC):
    @abstractmethod
    def generate(self, text: str) -> List[float]:
        pass

class VectorRepository(ABC):
    @abstractmethod
    def saveEmbedding(self, entity_id: UUID, embedding: List[float]) -> None:
        pass

    @abstractmethod
    def similaritySearch(self, embedding: List[float], limit: int = 5) -> List[Tuple[UUID, float]]:
        pass
</document_content>
</document>
<document index="7">
<source>e:\Neuer Workspace\peis\peis\application\search\services.py</source>
<document_content>
from typing import List, Optional, Tuple
from datetime import datetime
from domain.entities import Article
from application.search.interfaces import ArticleSearchRepository, VectorRepository, EmbeddingGenerator
from application.exceptions import InvalidInputException

class ArticleSearchService:
    def __init__(
        self, 
        search_repository: ArticleSearchRepository, 
        vector_repository: Optional[VectorRepository] = None, 
        embedding_generator: Optional[EmbeddingGenerator] = None
    ):
        self.search_repository = search_repository
        self.vector_repository = vector_repository
        self.embedding_generator = embedding_generator

    def searchByText(self, query: str) -> List[Article]:
        if not query or not query.strip():
            return []
        return self.search_repository.searchByText(query.strip())

    def searchByTopic(self, topic: str) -> List[Article]:
        if not topic or not topic.strip():
            return []
        return self.search_repository.searchByTopic(topic.strip())

    def searchByDateRange(self, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> List[Article]:
        if start_date and end_date and start_date > end_date:
            raise InvalidInputException("Startdatum darf nicht nach dem Enddatum liegen.")
        return self.search_repository.searchByDateRange(start_date, end_date)

    def searchSemantic(self, query: str, limit: int = 5) -> List[Tuple[Article, float]]:
        if not self.embedding_generator or not self.vector_repository:
            raise RuntimeError("Semantische Suche ist nicht konfiguriert.")
        if not query or not query.strip():
            return []
        
        embedding = self.embedding_generator.generate(query)
        matches = self.vector_repository.similaritySearch(embedding, limit=limit)
        
        results = []
        for entity_id, score in matches:
            article = self.search_repository.getById(entity_id) if hasattr(self.search_repository, 'getById') else None
            if article:
                results.append((article, score))
        return results
</document_content>
</document>
<document index="8">
<source>e:\Neuer Workspace\peis\peis\application\usecases\add_evidence.py</source>
<document_content>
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

</document_content>
</document>
<document index="9">
<source>e:\Neuer Workspace\peis\peis\application\usecases\create_article.py</source>
<document_content>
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

</document_content>
</document>
<document index="10">
<source>e:\Neuer Workspace\peis\peis\application\usecases\create_claim.py</source>
<document_content>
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

</document_content>
</document>
<document index="11">
<source>e:\Neuer Workspace\peis\peis\application\usecases\create_source.py</source>
<document_content>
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

</document_content>
</document>
<document index="12">
<source>e:\Neuer Workspace\peis\peis\application\usecases\__init__.py</source>
<document_content>
from .create_source import CreateSourceUseCase
from .create_article import CreateArticleUseCase
from .create_claim import CreateClaimUseCase
from .add_evidence import AddEvidenceUseCase

</document_content>
</document>
<document index="13">
<source>e:\Neuer Workspace\peis\peis\ARCHITECTURE.md</source>
<document_content>
# Architektur-Dokumentation: Personal Epistemic Information System (PEIS)

## Architekturstil: Clean Architecture

Das Projekt verfolgt strikt die Prinzipien der Clean Architecture. Die Abhängigkeiten (Dependency Rule) zeigen ausschließlich von außen nach innen. Die innerste Schicht (Domain) ist vollkommen isoliert von technischen Details wie Datenbanken, Frameworks oder UIs.

## Layer-Beschreibung und Verantwortlichkeiten

### 1. Domain Layer (`/domain`)
- **Inhalt:** Entities (`Source`, `Article`, `Claim`, `Evidence`), Value Objects, Domain Rules, Domain Exceptions, Enums.
- **Verantwortlichkeit:** Kapselung der reinen Geschäftslogik und des fachlichen Kerns.
- **Regeln:** KEINE Datenbankmodelle (keine ORM-Annotationen), KEINE HTTP/Netzwerk-Calls, KEINE Framework-Abhängigkeiten. Dieser Layer darf keine anderen Projekt-Layer importieren.

### 2. Application Layer (`/application`)
- **Inhalt:** Use Cases, Application Services, DTOs, Repository-Interfaces, Exceptions.
- **Verantwortlichkeit:** Orchestrierung der Geschäftslogik. Implementiert den konkreten Workflow des PEIS.
- **Regeln:** Kennt die Domain-Schicht. Definiert Interfaces, die von der Infrastructure implementiert werden (Dependency Inversion). Darf KEINE Frameworks oder Persistenz-Technologien (SQLite, ORM) beinhalten.
- **Use Case Pattern:** Isoliert jeden fachlichen Ablauf in einer eigenen Klasse (z.B. `CreateSourceUseCase`). Validiert eingehende DTOs, erzeugt Domain Entities, und delegiert die Persistenz an abstrahierte Repositories.
- **Repository Interface Pattern:** Das Application Layer definiert *was* gespeichert oder geladen werden muss (via `abc.ABC`), aber nicht *wie*. Die konkrete Implementierung erfolgt im Infrastructure Layer.

### 3. Infrastructure Layer (`/infrastructure`)
- **Inhalt:** Datenbank-Adapter, konkrete Repository-Implementierungen, Dateisystem-Zugriff, externe APIs.
- **Verantwortlichkeit:** Technische Persistenz und I/O-Operationen.
- **Regeln:** Implementiert die Interfaces aus dem Application Layer. Kennt Application und Domain Layer.

### 4. Presentation Layer (`/presentation`)
- **Inhalt:** UI, Controller, Views, User Interaction.
- **Verantwortlichkeit:** Entgegennahme von Benutzereingaben und Darstellung von Daten.
- **Regeln:** Kommuniziert ausschließlich mit dem Application Layer.

## Designentscheidungen
- **Dependency Inversion:** Um die Domain von der Persistenz zu entkoppeln, werden Repository-Interfaces im Application Layer definiert. Die Infrastructure implementiert diese.
- **Trennung von Domain und Persistenz:** Entities sind reine Datenstrukturen (z.B. Python Dataclasses).
- **Fokus auf Systemzweck:** Das System entscheidet nicht, was wahr ist, sondern strukturiert `Claims` und `Evidence`, um rationale Informationsverarbeitung zu ermöglichen.

Markdown
## Infrastructure Layer Entscheidungen
- **Datenbank & ORM:** Als persistenter Datenspeicher wurde **SQLite** gewählt. Es erfordert keine Serverinfrastruktur und erfüllt das Ziel einer rein lokalen, persönlichen Anwendung. Zur Abstraktion wird das ORM **SQLAlchemy** eingesetzt.
- **Mapping Pattern (Data Mapper):** ORM-Modelle (Infrastructure) und Entities (Domain) sind strikt getrennt. Um dies zu gewährleisten, wurden Mapper-Klassen (z.B. `SourceMapper`) implementiert. Sie übersetzen bei Lese-/Schreibvorgängen zwischen reinen Python-Dataclasses und SQLAlchemy-Modellen, wodurch der Domain-Code absolut frei von ORM-Annotationen bleibt.
- **Repository Implementierung:** Die Repositories im Infrastructure-Layer delegieren persistente Aufrufe über SQLAlchemy-Sessions an die Datenbank. Jede Interaktion (`create`, `getById`, `delete`) ist in einem eigenen Session-Kontext transaktionssicher gekapselt. Für relationale Abfragen wie `findByArticle` für Claims (die als unabhängige Entity existieren können) wurde eine ORM-Assoziationstabelle implementiert, ohne das fachliche Domain-Modell anzutasten.
- **Dependency Injection (Composition Root):** Der Infrastructure-Layer verfügt über einen `InfrastructureContainer`. Die Einstiegsebene (z.B. das Presentation-Layer in `main.py`) nutzt diesen, um alle Abhängigkeiten aufzulösen, ohne dass die `Application`-Schicht Kenntnis über `SQLite` erlangt.

Markdown
- **Ingestion Pipeline:** Externe Informationsquellen werden über das Modul `/infrastructure/ingestion` importiert. 
  - **Strikter Datenfluss:** Source Reading -> Parsing -> Normalization -> Application Use Case. 
  - Keine direkte Kopplung an die Datenbank. Die Ingestion-Logik erzeugt lediglich `ArticleDTO`s und delegiert die Speicherung vollständig an den Application Layer (z.B. `CreateArticleUseCase`).
  - **Sicherheit:** Alle Reader (RSS, Web) sind mit Timeouts und maximalen Dateigrößen-Limits abgesichert, um Speicherüberläufe und Blockaden zu verhindern.
  - **Abstraktion:** Die Kommunikation mit externen Quellen erfolgt über die Interfaces `ArticleSourceReader` und `ArticleParser`.
</document_content>
</document>
<document index="14">
<source>e:\Neuer Workspace\peis\peis\doc\CODE.md</source>
<document_content>
<documents>
<document index="3">
<source>project-tree-structure.txt</source>
<document_content>
peis
├── application
│   ├── interfaces
│   │   └── __init__.py
│   ├── usecases
│   │   ├── __init__.py
│   │   ├── add_evidence.py
│   │   ├── create_article.py
│   │   ├── create_claim.py
│   │   └── create_source.py
│   ├── dtos.py
│   └── exceptions.py
├── doc
│   └── CODE.md
├── domain
│   ├── entities.py
│   └── enums.py
├── infrastructure
│   ├── database
│   │   ├── di.py
│   │   ├── manager.py
│   │   ├── mappers.py
│   │   ├── models.py
│   │   └── repositories.py
│   └── ingestion
│       ├── exceptions.py
│       ├── interfaces.py
│       ├── normalizer.py
│       ├── pipeline.py
│       ├── rss.py
│       ├── test_ingestion.py
│       └── web.py
├── ARCHITECTURE.md
├── LICENSE
├── PROJECT_MANIFEST.md
└── README.md
</document_content>
</document>
<document index="4">
<source>e:\Neuer Workspace\peis\peis\application\dtos.py</source>
<document_content>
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

</document_content>
</document>
<document index="5">
<source>e:\Neuer Workspace\peis\peis\application\exceptions.py</source>
<document_content>
class ApplicationException(Exception):
    """Basis-Klasse für alle Application Exceptions."""
    pass

class InvalidInputException(ApplicationException):
    """Wird geworfen, wenn Validierungen auf Application-Ebene fehlschlagen."""
    pass

class EntityNotFoundException(ApplicationException):
    """Wird geworfen, wenn eine angeforderte Entität nicht im Repository existiert."""
    pass

</document_content>
</document>
<document index="6">
<source>e:\Neuer Workspace\peis\peis\application\interfaces\__init__.py</source>
<document_content>
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from domain.entities import Source, Article, Claim, Evidence

class SourceRepository(ABC):
    @abstractmethod
    def create(self, source: Source) -> None:
        pass
        
    @abstractmethod
    def getById(self, id: UUID) -> Optional[Source]:
        pass
        
    @abstractmethod
    def getAll(self) -> List[Source]:
        pass
        
    @abstractmethod
    def update(self, source: Source) -> None:
        pass
        
    @abstractmethod
    def delete(self, id: UUID) -> None:
        pass

class ArticleRepository(ABC):
    @abstractmethod
    def create(self, article: Article) -> None:
        pass
        
    @abstractmethod
    def getById(self, id: UUID) -> Optional[Article]:
        pass
        
    @abstractmethod
    def getAll(self) -> List[Article]:
        pass
        
    @abstractmethod
    def findBySource(self, sourceId: UUID) -> List[Article]:
        pass

class ClaimRepository(ABC):
    @abstractmethod
    def create(self, claim: Claim) -> None:
        pass
        
    @abstractmethod
    def getById(self, id: UUID) -> Optional[Claim]:
        pass
        
    @abstractmethod
    def findByArticle(self, articleId: UUID) -> List[Claim]:
        pass

class EvidenceRepository(ABC):
    @abstractmethod
    def create(self, evidence: Evidence) -> None:
        pass
        
    @abstractmethod
    def getByClaim(self, claimId: UUID) -> List[Evidence]:
        pass

</document_content>
</document>
<document index="7">
<source>e:\Neuer Workspace\peis\peis\application\usecases\add_evidence.py</source>
<document_content>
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

</document_content>
</document>
<document index="8">
<source>e:\Neuer Workspace\peis\peis\application\usecases\create_article.py</source>
<document_content>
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

</document_content>
</document>
<document index="9">
<source>e:\Neuer Workspace\peis\peis\application\usecases\create_claim.py</source>
<document_content>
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

</document_content>
</document>
<document index="10">
<source>e:\Neuer Workspace\peis\peis\application\usecases\create_source.py</source>
<document_content>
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

</document_content>
</document>
<document index="11">
<source>e:\Neuer Workspace\peis\peis\application\usecases\__init__.py</source>
<document_content>
from .create_source import CreateSourceUseCase
from .create_article import CreateArticleUseCase
from .create_claim import CreateClaimUseCase
from .add_evidence import AddEvidenceUseCase

</document_content>
</document>
<document index="12">
<source>e:\Neuer Workspace\peis\peis\ARCHITECTURE.md</source>
<document_content>
# Architektur-Dokumentation: Personal Epistemic Information System (PEIS)

## Architekturstil: Clean Architecture

Das Projekt verfolgt strikt die Prinzipien der Clean Architecture. Die Abhängigkeiten (Dependency Rule) zeigen ausschließlich von außen nach innen. Die innerste Schicht (Domain) ist vollkommen isoliert von technischen Details wie Datenbanken, Frameworks oder UIs.

## Layer-Beschreibung und Verantwortlichkeiten

### 1. Domain Layer (`/domain`)
- **Inhalt:** Entities (`Source`, `Article`, `Claim`, `Evidence`), Value Objects, Domain Rules, Domain Exceptions, Enums.
- **Verantwortlichkeit:** Kapselung der reinen Geschäftslogik und des fachlichen Kerns.
- **Regeln:** KEINE Datenbankmodelle (keine ORM-Annotationen), KEINE HTTP/Netzwerk-Calls, KEINE Framework-Abhängigkeiten. Dieser Layer darf keine anderen Projekt-Layer importieren.

### 2. Application Layer (`/application`)
- **Inhalt:** Use Cases, Application Services, DTOs, Repository-Interfaces, Exceptions.
- **Verantwortlichkeit:** Orchestrierung der Geschäftslogik. Implementiert den konkreten Workflow des PEIS.
- **Regeln:** Kennt die Domain-Schicht. Definiert Interfaces, die von der Infrastructure implementiert werden (Dependency Inversion). Darf KEINE Frameworks oder Persistenz-Technologien (SQLite, ORM) beinhalten.
- **Use Case Pattern:** Isoliert jeden fachlichen Ablauf in einer eigenen Klasse (z.B. `CreateSourceUseCase`). Validiert eingehende DTOs, erzeugt Domain Entities, und delegiert die Persistenz an abstrahierte Repositories.
- **Repository Interface Pattern:** Das Application Layer definiert *was* gespeichert oder geladen werden muss (via `abc.ABC`), aber nicht *wie*. Die konkrete Implementierung erfolgt im Infrastructure Layer.

### 3. Infrastructure Layer (`/infrastructure`)
- **Inhalt:** Datenbank-Adapter, konkrete Repository-Implementierungen, Dateisystem-Zugriff, externe APIs.
- **Verantwortlichkeit:** Technische Persistenz und I/O-Operationen.
- **Regeln:** Implementiert die Interfaces aus dem Application Layer. Kennt Application und Domain Layer.

### 4. Presentation Layer (`/presentation`)
- **Inhalt:** UI, Controller, Views, User Interaction.
- **Verantwortlichkeit:** Entgegennahme von Benutzereingaben und Darstellung von Daten.
- **Regeln:** Kommuniziert ausschließlich mit dem Application Layer.

## Designentscheidungen
- **Dependency Inversion:** Um die Domain von der Persistenz zu entkoppeln, werden Repository-Interfaces im Application Layer definiert. Die Infrastructure implementiert diese.
- **Trennung von Domain und Persistenz:** Entities sind reine Datenstrukturen (z.B. Python Dataclasses).
- **Fokus auf Systemzweck:** Das System entscheidet nicht, was wahr ist, sondern strukturiert `Claims` und `Evidence`, um rationale Informationsverarbeitung zu ermöglichen.

Markdown
## Infrastructure Layer Entscheidungen
- **Datenbank & ORM:** Als persistenter Datenspeicher wurde **SQLite** gewählt. Es erfordert keine Serverinfrastruktur und erfüllt das Ziel einer rein lokalen, persönlichen Anwendung. Zur Abstraktion wird das ORM **SQLAlchemy** eingesetzt.
- **Mapping Pattern (Data Mapper):** ORM-Modelle (Infrastructure) und Entities (Domain) sind strikt getrennt. Um dies zu gewährleisten, wurden Mapper-Klassen (z.B. `SourceMapper`) implementiert. Sie übersetzen bei Lese-/Schreibvorgängen zwischen reinen Python-Dataclasses und SQLAlchemy-Modellen, wodurch der Domain-Code absolut frei von ORM-Annotationen bleibt.
- **Repository Implementierung:** Die Repositories im Infrastructure-Layer delegieren persistente Aufrufe über SQLAlchemy-Sessions an die Datenbank. Jede Interaktion (`create`, `getById`, `delete`) ist in einem eigenen Session-Kontext transaktionssicher gekapselt. Für relationale Abfragen wie `findByArticle` für Claims (die als unabhängige Entity existieren können) wurde eine ORM-Assoziationstabelle implementiert, ohne das fachliche Domain-Modell anzutasten.
- **Dependency Injection (Composition Root):** Der Infrastructure-Layer verfügt über einen `InfrastructureContainer`. Die Einstiegsebene (z.B. das Presentation-Layer in `main.py`) nutzt diesen, um alle Abhängigkeiten aufzulösen, ohne dass die `Application`-Schicht Kenntnis über `SQLite` erlangt.

Markdown
- **Ingestion Pipeline:** Externe Informationsquellen werden über das Modul `/infrastructure/ingestion` importiert. 
  - **Strikter Datenfluss:** Source Reading -> Parsing -> Normalization -> Application Use Case. 
  - Keine direkte Kopplung an die Datenbank. Die Ingestion-Logik erzeugt lediglich `ArticleDTO`s und delegiert die Speicherung vollständig an den Application Layer (z.B. `CreateArticleUseCase`).
  - **Sicherheit:** Alle Reader (RSS, Web) sind mit Timeouts und maximalen Dateigrößen-Limits abgesichert, um Speicherüberläufe und Blockaden zu verhindern.
  - **Abstraktion:** Die Kommunikation mit externen Quellen erfolgt über die Interfaces `ArticleSourceReader` und `ArticleParser`.
</document_content>
</document>
<document index="13">
<source>e:\Neuer Workspace\peis\peis\doc\CODE.md</source>
<document_content>
<documents>
<document index="4">
<source>project-tree-structure.txt</source>
<document_content>
peis
├── application
│   ├── interfaces
│   │   └── __init__.py
│   ├── usecases
│   │   ├── __init__.py
│   │   ├── add_evidence.py
│   │   ├── create_article.py
│   │   ├── create_claim.py
│   │   └── create_source.py
│   ├── dtos.py
│   └── exceptions.py
├── doc
│   └── CODE.md
├── domain
│   ├── entities.py
│   └── enums.py
├── infrastructure
│   └── database
│       ├── di.py
│       ├── manager.py
│       ├── mappers.py
│       ├── models.py
│       └── repositories.py
├── ARCHITECTURE.md
├── LICENSE
├── PROJECT_MANIFEST.md
└── README.md
</document_content>
</document>
<document index="5">
<source>e:\Neuer Workspace\peis\peis\application\dtos.py</source>
<document_content>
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

</document_content>
</document>
<document index="6">
<source>e:\Neuer Workspace\peis\peis\application\exceptions.py</source>
<document_content>
class ApplicationException(Exception):
    """Basis-Klasse für alle Application Exceptions."""
    pass

class InvalidInputException(ApplicationException):
    """Wird geworfen, wenn Validierungen auf Application-Ebene fehlschlagen."""
    pass

class EntityNotFoundException(ApplicationException):
    """Wird geworfen, wenn eine angeforderte Entität nicht im Repository existiert."""
    pass

</document_content>
</document>
<document index="7">
<source>e:\Neuer Workspace\peis\peis\application\interfaces\__init__.py</source>
<document_content>
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from domain.entities import Source, Article, Claim, Evidence

class SourceRepository(ABC):
    @abstractmethod
    def create(self, source: Source) -> None:
        pass
        
    @abstractmethod
    def getById(self, id: UUID) -> Optional[Source]:
        pass
        
    @abstractmethod
    def getAll(self) -> List[Source]:
        pass
        
    @abstractmethod
    def update(self, source: Source) -> None:
        pass
        
    @abstractmethod
    def delete(self, id: UUID) -> None:
        pass

class ArticleRepository(ABC):
    @abstractmethod
    def create(self, article: Article) -> None:
        pass
        
    @abstractmethod
    def getById(self, id: UUID) -> Optional[Article]:
        pass
        
    @abstractmethod
    def getAll(self) -> List[Article]:
        pass
        
    @abstractmethod
    def findBySource(self, sourceId: UUID) -> List[Article]:
        pass

class ClaimRepository(ABC):
    @abstractmethod
    def create(self, claim: Claim) -> None:
        pass
        
    @abstractmethod
    def getById(self, id: UUID) -> Optional[Claim]:
        pass
        
    @abstractmethod
    def findByArticle(self, articleId: UUID) -> List[Claim]:
        pass

class EvidenceRepository(ABC):
    @abstractmethod
    def create(self, evidence: Evidence) -> None:
        pass
        
    @abstractmethod
    def getByClaim(self, claimId: UUID) -> List[Evidence]:
        pass

</document_content>
</document>
<document index="8">
<source>e:\Neuer Workspace\peis\peis\application\usecases\add_evidence.py</source>
<document_content>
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

</document_content>
</document>
<document index="9">
<source>e:\Neuer Workspace\peis\peis\application\usecases\create_article.py</source>
<document_content>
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

</document_content>
</document>
<document index="10">
<source>e:\Neuer Workspace\peis\peis\application\usecases\create_claim.py</source>
<document_content>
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

</document_content>
</document>
<document index="11">
<source>e:\Neuer Workspace\peis\peis\application\usecases\create_source.py</source>
<document_content>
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

</document_content>
</document>
<document index="12">
<source>e:\Neuer Workspace\peis\peis\application\usecases\__init__.py</source>
<document_content>
from .create_source import CreateSourceUseCase
from .create_article import CreateArticleUseCase
from .create_claim import CreateClaimUseCase
from .add_evidence import AddEvidenceUseCase

</document_content>
</document>
<document index="13">
<source>e:\Neuer Workspace\peis\peis\ARCHITECTURE.md</source>
<document_content>
# Architektur-Dokumentation: Personal Epistemic Information System (PEIS)

## Architekturstil: Clean Architecture

Das Projekt verfolgt strikt die Prinzipien der Clean Architecture. Die Abhängigkeiten (Dependency Rule) zeigen ausschließlich von außen nach innen. Die innerste Schicht (Domain) ist vollkommen isoliert von technischen Details wie Datenbanken, Frameworks oder UIs.

## Layer-Beschreibung und Verantwortlichkeiten

### 1. Domain Layer (`/domain`)
- **Inhalt:** Entities (`Source`, `Article`, `Claim`, `Evidence`), Value Objects, Domain Rules, Domain Exceptions, Enums.
- **Verantwortlichkeit:** Kapselung der reinen Geschäftslogik und des fachlichen Kerns.
- **Regeln:** KEINE Datenbankmodelle (keine ORM-Annotationen), KEINE HTTP/Netzwerk-Calls, KEINE Framework-Abhängigkeiten. Dieser Layer darf keine anderen Projekt-Layer importieren.

### 2. Application Layer (`/application`)
- **Inhalt:** Use Cases, Application Services, DTOs, Repository-Interfaces, Exceptions.
- **Verantwortlichkeit:** Orchestrierung der Geschäftslogik. Implementiert den konkreten Workflow des PEIS.
- **Regeln:** Kennt die Domain-Schicht. Definiert Interfaces, die von der Infrastructure implementiert werden (Dependency Inversion). Darf KEINE Frameworks oder Persistenz-Technologien (SQLite, ORM) beinhalten.
- **Use Case Pattern:** Isoliert jeden fachlichen Ablauf in einer eigenen Klasse (z.B. `CreateSourceUseCase`). Validiert eingehende DTOs, erzeugt Domain Entities, und delegiert die Persistenz an abstrahierte Repositories.
- **Repository Interface Pattern:** Das Application Layer definiert *was* gespeichert oder geladen werden muss (via `abc.ABC`), aber nicht *wie*. Die konkrete Implementierung erfolgt im Infrastructure Layer.

### 3. Infrastructure Layer (`/infrastructure`)
- **Inhalt:** Datenbank-Adapter, konkrete Repository-Implementierungen, Dateisystem-Zugriff, externe APIs.
- **Verantwortlichkeit:** Technische Persistenz und I/O-Operationen.
- **Regeln:** Implementiert die Interfaces aus dem Application Layer. Kennt Application und Domain Layer.

### 4. Presentation Layer (`/presentation`)
- **Inhalt:** UI, Controller, Views, User Interaction.
- **Verantwortlichkeit:** Entgegennahme von Benutzereingaben und Darstellung von Daten.
- **Regeln:** Kommuniziert ausschließlich mit dem Application Layer.

## Designentscheidungen
- **Dependency Inversion:** Um die Domain von der Persistenz zu entkoppeln, werden Repository-Interfaces im Application Layer definiert. Die Infrastructure implementiert diese.
- **Trennung von Domain und Persistenz:** Entities sind reine Datenstrukturen (z.B. Python Dataclasses).
- **Fokus auf Systemzweck:** Das System entscheidet nicht, was wahr ist, sondern strukturiert `Claims` und `Evidence`, um rationale Informationsverarbeitung zu ermöglichen.

Markdown
## Infrastructure Layer Entscheidungen
- **Datenbank & ORM:** Als persistenter Datenspeicher wurde **SQLite** gewählt. Es erfordert keine Serverinfrastruktur und erfüllt das Ziel einer rein lokalen, persönlichen Anwendung. Zur Abstraktion wird das ORM **SQLAlchemy** eingesetzt.
- **Mapping Pattern (Data Mapper):** ORM-Modelle (Infrastructure) und Entities (Domain) sind strikt getrennt. Um dies zu gewährleisten, wurden Mapper-Klassen (z.B. `SourceMapper`) implementiert. Sie übersetzen bei Lese-/Schreibvorgängen zwischen reinen Python-Dataclasses und SQLAlchemy-Modellen, wodurch der Domain-Code absolut frei von ORM-Annotationen bleibt.
- **Repository Implementierung:** Die Repositories im Infrastructure-Layer delegieren persistente Aufrufe über SQLAlchemy-Sessions an die Datenbank. Jede Interaktion (`create`, `getById`, `delete`) ist in einem eigenen Session-Kontext transaktionssicher gekapselt. Für relationale Abfragen wie `findByArticle` für Claims (die als unabhängige Entity existieren können) wurde eine ORM-Assoziationstabelle implementiert, ohne das fachliche Domain-Modell anzutasten.
- **Dependency Injection (Composition Root):** Der Infrastructure-Layer verfügt über einen `InfrastructureContainer`. Die Einstiegsebene (z.B. das Presentation-Layer in `main.py`) nutzt diesen, um alle Abhängigkeiten aufzulösen, ohne dass die `Application`-Schicht Kenntnis über `SQLite` erlangt.
</document_content>
</document>
<document index="14">
<source>e:\Neuer Workspace\peis\peis\doc\CODE.md</source>
<document_content>
<documents>
<document index="5">
<source>project-tree-structure.txt</source>
<document_content>
peis
├── application
│   ├── interfaces
│   │   └── __init__.py
│   ├── usecases
│   │   ├── __init__.py
│   │   ├── add_evidence.py
│   │   ├── create_article.py
│   │   ├── create_claim.py
│   │   └── create_source.py
│   ├── dtos.py
│   └── exceptions.py
├── doc
│   └── CODE.md
├── domain
│   ├── entities.py
│   └── enums.py
├── ARCHITECTURE.md
├── LICENSE
├── PROJECT_MANIFEST.md
└── README.md
</document_content>
</document>
<document index="6">
<source>e:\Neuer Workspace\peis\peis\application\dtos.py</source>
<document_content>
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

</document_content>
</document>
<document index="7">
<source>e:\Neuer Workspace\peis\peis\application\exceptions.py</source>
<document_content>
class ApplicationException(Exception):
    """Basis-Klasse für alle Application Exceptions."""
    pass

class InvalidInputException(ApplicationException):
    """Wird geworfen, wenn Validierungen auf Application-Ebene fehlschlagen."""
    pass

class EntityNotFoundException(ApplicationException):
    """Wird geworfen, wenn eine angeforderte Entität nicht im Repository existiert."""
    pass

</document_content>
</document>
<document index="8">
<source>e:\Neuer Workspace\peis\peis\application\interfaces\__init__.py</source>
<document_content>
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from domain.entities import Source, Article, Claim, Evidence

class SourceRepository(ABC):
    @abstractmethod
    def create(self, source: Source) -> None:
        pass
        
    @abstractmethod
    def getById(self, id: UUID) -> Optional[Source]:
        pass
        
    @abstractmethod
    def getAll(self) -> List[Source]:
        pass
        
    @abstractmethod
    def update(self, source: Source) -> None:
        pass
        
    @abstractmethod
    def delete(self, id: UUID) -> None:
        pass

class ArticleRepository(ABC):
    @abstractmethod
    def create(self, article: Article) -> None:
        pass
        
    @abstractmethod
    def getById(self, id: UUID) -> Optional[Article]:
        pass
        
    @abstractmethod
    def getAll(self) -> List[Article]:
        pass
        
    @abstractmethod
    def findBySource(self, sourceId: UUID) -> List[Article]:
        pass

class ClaimRepository(ABC):
    @abstractmethod
    def create(self, claim: Claim) -> None:
        pass
        
    @abstractmethod
    def getById(self, id: UUID) -> Optional[Claim]:
        pass
        
    @abstractmethod
    def findByArticle(self, articleId: UUID) -> List[Claim]:
        pass

class EvidenceRepository(ABC):
    @abstractmethod
    def create(self, evidence: Evidence) -> None:
        pass
        
    @abstractmethod
    def getByClaim(self, claimId: UUID) -> List[Evidence]:
        pass

</document_content>
</document>
<document index="9">
<source>e:\Neuer Workspace\peis\peis\application\usecases\add_evidence.py</source>
<document_content>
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

</document_content>
</document>
<document index="10">
<source>e:\Neuer Workspace\peis\peis\application\usecases\create_article.py</source>
<document_content>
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

</document_content>
</document>
<document index="11">
<source>e:\Neuer Workspace\peis\peis\application\usecases\create_claim.py</source>
<document_content>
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

</document_content>
</document>
<document index="12">
<source>e:\Neuer Workspace\peis\peis\application\usecases\create_source.py</source>
<document_content>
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

</document_content>
</document>
<document index="13">
<source>e:\Neuer Workspace\peis\peis\application\usecases\__init__.py</source>
<document_content>
from .create_source import CreateSourceUseCase
from .create_article import CreateArticleUseCase
from .create_claim import CreateClaimUseCase
from .add_evidence import AddEvidenceUseCase

</document_content>
</document>
<document index="14">
<source>e:\Neuer Workspace\peis\peis\ARCHITECTURE.md</source>
<document_content>
# Architektur-Dokumentation: Personal Epistemic Information System (PEIS)

## Architekturstil: Clean Architecture

Das Projekt verfolgt strikt die Prinzipien der Clean Architecture. Die Abhängigkeiten (Dependency Rule) zeigen ausschließlich von außen nach innen. Die innerste Schicht (Domain) ist vollkommen isoliert von technischen Details wie Datenbanken, Frameworks oder UIs.

## Layer-Beschreibung und Verantwortlichkeiten

### 1. Domain Layer (`/domain`)
- **Inhalt:** Entities (`Source`, `Article`, `Claim`, `Evidence`), Value Objects, Domain Rules, Domain Exceptions, Enums.
- **Verantwortlichkeit:** Kapselung der reinen Geschäftslogik und des fachlichen Kerns.
- **Regeln:** KEINE Datenbankmodelle (keine ORM-Annotationen), KEINE HTTP/Netzwerk-Calls, KEINE Framework-Abhängigkeiten. Dieser Layer darf keine anderen Projekt-Layer importieren.

### 2. Application Layer (`/application`)
- **Inhalt:** Use Cases, Application Services, DTOs, Repository-Interfaces, Exceptions.
- **Verantwortlichkeit:** Orchestrierung der Geschäftslogik. Implementiert den konkreten Workflow des PEIS.
- **Regeln:** Kennt die Domain-Schicht. Definiert Interfaces, die von der Infrastructure implementiert werden (Dependency Inversion). Darf KEINE Frameworks oder Persistenz-Technologien (SQLite, ORM) beinhalten.
- **Use Case Pattern:** Isoliert jeden fachlichen Ablauf in einer eigenen Klasse (z.B. `CreateSourceUseCase`). Validiert eingehende DTOs, erzeugt Domain Entities, und delegiert die Persistenz an abstrahierte Repositories.
- **Repository Interface Pattern:** Das Application Layer definiert *was* gespeichert oder geladen werden muss (via `abc.ABC`), aber nicht *wie*. Die konkrete Implementierung erfolgt im Infrastructure Layer.

### 3. Infrastructure Layer (`/infrastructure`)
- **Inhalt:** Datenbank-Adapter, konkrete Repository-Implementierungen, Dateisystem-Zugriff, externe APIs.
- **Verantwortlichkeit:** Technische Persistenz und I/O-Operationen.
- **Regeln:** Implementiert die Interfaces aus dem Application Layer. Kennt Application und Domain Layer.

### 4. Presentation Layer (`/presentation`)
- **Inhalt:** UI, Controller, Views, User Interaction.
- **Verantwortlichkeit:** Entgegennahme von Benutzereingaben und Darstellung von Daten.
- **Regeln:** Kommuniziert ausschließlich mit dem Application Layer.

## Designentscheidungen
- **Dependency Inversion:** Um die Domain von der Persistenz zu entkoppeln, werden Repository-Interfaces im Application Layer definiert. Die Infrastructure implementiert diese.
- **Trennung von Domain und Persistenz:** Entities sind reine Datenstrukturen (z.B. Python Dataclasses).
- **Fokus auf Systemzweck:** Das System entscheidet nicht, was wahr ist, sondern strukturiert `Claims` und `Evidence`, um rationale Informationsverarbeitung zu ermöglichen.

</document_content>
</document>
<document index="15">
<source>e:\Neuer Workspace\peis\peis\doc\CODE.md</source>
<document_content>
<documents>
<document index="6">
<source>project-tree-structure.txt</source>
<document_content>
peis
├── doc
│   └── CODE.md
├── domain
│   └── domain
│       ├── domain.code-workspace
│       ├── entities.py
│       └── enums.py
├── ARCHITECTURE.md
├── LICENSE
├── PROJECT_MANIFEST.md
└── README.md
</document_content>
</document>
<document index="7">
<source>e:\Neuer Workspace\peis\peis\ARCHITECTURE.md</source>
<document_content>
# Architektur-Dokumentation: Personal Epistemic Information System (PEIS)

## Architekturstil: Clean Architecture

Das Projekt verfolgt strikt die Prinzipien der Clean Architecture. Die Abhängigkeiten (Dependency Rule) zeigen ausschließlich von außen nach innen. Die innerste Schicht (Domain) ist vollkommen isoliert von technischen Details wie Datenbanken, Frameworks oder UIs.

## Layer-Beschreibung und Verantwortlichkeiten

### 1. Domain Layer (`/domain`)
- **Inhalt:** Entities (`Source`, `Article`, `Claim`, `Evidence`), Value Objects, Domain Rules, Domain Exceptions, Enums.
- **Verantwortlichkeit:** Kapselung der reinen Geschäftslogik und des fachlichen Kerns.
- **Regeln:** KEINE Datenbankmodelle (keine ORM-Annotationen), KEINE HTTP/Netzwerk-Calls, KEINE Framework-Abhängigkeiten. Dieser Layer darf keine anderen Projekt-Layer importieren.

### 2. Application Layer (`/application`)
- **Inhalt:** Use Cases, Application Services, DTOs, Repository-Interfaces.
- **Verantwortlichkeit:** Orchestrierung der Geschäftslogik. Implementiert den konkreten Workflow des PEIS.
- **Regeln:** Kennt die Domain-Schicht. Definiert Interfaces, die von der Infrastructure implementiert werden (Dependency Inversion).

### 3. Infrastructure Layer (`/infrastructure`)
- **Inhalt:** Datenbank-Adapter, konkrete Repository-Implementierungen, Dateisystem-Zugriff, externe APIs.
- **Verantwortlichkeit:** Technische Persistenz und I/O-Operationen.
- **Regeln:** Implementiert die Interfaces aus dem Application Layer. Kennt Application und Domain Layer (für das Mapping von DB-Modellen zu Domain-Entities).

### 4. Presentation Layer (`/presentation`)
- **Inhalt:** UI, Controller, Views, User Interaction.
- **Verantwortlichkeit:** Entgegennahme von Benutzereingaben und Darstellung von Daten.
- **Regeln:** Kommuniziert ausschließlich mit dem Application Layer.

## Designentscheidungen
- **Dependency Inversion:** Um die Domain von der Persistenz zu entkoppeln, werden Repository-Interfaces im Application Layer definiert. Die Infrastructure implementiert diese.
- **Trennung von Domain und Persistenz:** Entities sind reine Datenstrukturen (z.B. Python Dataclasses).
- **Fokus auf Systemzweck:** Das System entscheidet nicht, was wahr ist, sondern strukturiert `Claims` und `Evidence`, um rationale Informationsverarbeitung zu ermöglichen.

</document_content>
</document>
<document index="8">
<source>e:\Neuer Workspace\peis\peis\doc\CODE.md</source>
<document_content>
<documents>
<document index="7">
<source>project-tree-structure.txt</source>
<document_content>
peis
└── peis
    ├── domain
    │   └── domain
    │       ├── domain.code-workspace
    │       ├── entities.py
    │       └── enums.py
    ├── ARCHITECTURE.md
    ├── LICENSE
    ├── PROJECT_MANIFEST.md
    └── README.md
</document_content>
</document>
<document index="8">
<source>e:\Neuer Workspace\peis\peis\peis\ARCHITECTURE.md</source>
<document_content>
# Architektur-Dokumentation: Personal Epistemic Information System (PEIS)

## Architekturstil: Clean Architecture

Das Projekt verfolgt strikt die Prinzipien der Clean Architecture. Die Abhängigkeiten (Dependency Rule) zeigen ausschließlich von außen nach innen. Die innerste Schicht (Domain) ist vollkommen isoliert von technischen Details wie Datenbanken, Frameworks oder UIs.

## Layer-Beschreibung und Verantwortlichkeiten

### 1. Domain Layer (`/domain`)
- **Inhalt:** Entities (`Source`, `Article`, `Claim`, `Evidence`), Value Objects, Domain Rules, Domain Exceptions, Enums.
- **Verantwortlichkeit:** Kapselung der reinen Geschäftslogik und des fachlichen Kerns.
- **Regeln:** KEINE Datenbankmodelle (keine ORM-Annotationen), KEINE HTTP/Netzwerk-Calls, KEINE Framework-Abhängigkeiten. Dieser Layer darf keine anderen Projekt-Layer importieren.

### 2. Application Layer (`/application`)
- **Inhalt:** Use Cases, Application Services, DTOs, Repository-Interfaces.
- **Verantwortlichkeit:** Orchestrierung der Geschäftslogik. Implementiert den konkreten Workflow des PEIS.
- **Regeln:** Kennt die Domain-Schicht. Definiert Interfaces, die von der Infrastructure implementiert werden (Dependency Inversion).

### 3. Infrastructure Layer (`/infrastructure`)
- **Inhalt:** Datenbank-Adapter, konkrete Repository-Implementierungen, Dateisystem-Zugriff, externe APIs.
- **Verantwortlichkeit:** Technische Persistenz und I/O-Operationen.
- **Regeln:** Implementiert die Interfaces aus dem Application Layer. Kennt Application und Domain Layer (für das Mapping von DB-Modellen zu Domain-Entities).

### 4. Presentation Layer (`/presentation`)
- **Inhalt:** UI, Controller, Views, User Interaction.
- **Verantwortlichkeit:** Entgegennahme von Benutzereingaben und Darstellung von Daten.
- **Regeln:** Kommuniziert ausschließlich mit dem Application Layer.

## Designentscheidungen
- **Dependency Inversion:** Um die Domain von der Persistenz zu entkoppeln, werden Repository-Interfaces im Application Layer definiert. Die Infrastructure implementiert diese.
- **Trennung von Domain und Persistenz:** Entities sind reine Datenstrukturen (z.B. Python Dataclasses).
- **Fokus auf Systemzweck:** Das System entscheidet nicht, was wahr ist, sondern strukturiert `Claims` und `Evidence`, um rationale Informationsverarbeitung zu ermöglichen.

</document_content>
</document>
<document index="9">
<source>e:\Neuer Workspace\peis\peis\peis\domain\domain\domain.code-workspace</source>
<document_content>
{
	"folders": [
		{
			"path": ".."
		}
	],
	"settings": {}
}
</document_content>
</document>
<document index="10">
<source>e:\Neuer Workspace\peis\peis\peis\domain\domain\entities.py</source>
<document_content>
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

</document_content>
</document>
<document index="11">
<source>e:\Neuer Workspace\peis\peis\peis\domain\domain\enums.py</source>
<document_content>
from enum import Enum

class ClaimType(Enum):
    FACTUAL = "FACTUAL"
    STATISTICAL = "STATISTICAL"
    CAUSAL = "CAUSAL"
    PREDICTION = "PREDICTION"
    OPINION = "OPINION"


class ClaimStatus(Enum):
    UNKNOWN = "UNKNOWN"
    SUPPORTED = "SUPPORTED"
    CONTESTED = "CONTESTED"
    REFUTED = "REFUTED"

</document_content>
</document>
<document index="12">
<source>e:\Neuer Workspace\peis\peis\peis\LICENSE</source>
<document_content>
Creative Commons Legal Code

CC0 1.0 Universal

    CREATIVE COMMONS CORPORATION IS NOT A LAW FIRM AND DOES NOT PROVIDE
    LEGAL SERVICES. DISTRIBUTION OF THIS DOCUMENT DOES NOT CREATE AN
    ATTORNEY-CLIENT RELATIONSHIP. CREATIVE COMMONS PROVIDES THIS
    INFORMATION ON AN "AS-IS" BASIS. CREATIVE COMMONS MAKES NO WARRANTIES
    REGARDING THE USE OF THIS DOCUMENT OR THE INFORMATION OR WORKS
    PROVIDED HEREUNDER, AND DISCLAIMS LIABILITY FOR DAMAGES RESULTING FROM
    THE USE OF THIS DOCUMENT OR THE INFORMATION OR WORKS PROVIDED
    HEREUNDER.

Statement of Purpose

The laws of most jurisdictions throughout the world automatically confer
exclusive Copyright and Related Rights (defined below) upon the creator
and subsequent owner(s) (each and all, an "owner") of an original work of
authorship and/or a database (each, a "Work").

Certain owners wish to permanently relinquish those rights to a Work for
the purpose of contributing to a commons of creative, cultural and
scientific works ("Commons") that the public can reliably and without fear
of later claims of infringement build upon, modify, incorporate in other
works, reuse and redistribute as freely as possible in any form whatsoever
and for any purposes, including without limitation commercial purposes.
These owners may contribute to the Commons to promote the ideal of a free
culture and the further production of creative, cultural and scientific
works, or to gain reputation or greater distribution for their Work in
part through the use and efforts of others.

For these and/or other purposes and motivations, and without any
expectation of additional consideration or compensation, the person
associating CC0 with a Work (the "Affirmer"), to the extent that he or she
is an owner of Copyright and Related Rights in the Work, voluntarily
elects to apply CC0 to the Work and publicly distribute the Work under its
terms, with knowledge of his or her Copyright and Related Rights in the
Work and the meaning and intended legal effect of CC0 on those rights.

1. Copyright and Related Rights. A Work made available under CC0 may be
protected by copyright and related or neighboring rights ("Copyright and
Related Rights"). Copyright and Related Rights include, but are not
limited to, the following:

  i. the right to reproduce, adapt, distribute, perform, display,
     communicate, and translate a Work;
 ii. moral rights retained by the original author(s) and/or performer(s);
iii. publicity and privacy rights pertaining to a person's image or
     likeness depicted in a Work;
 iv. rights protecting against unfair competition in regards to a Work,
     subject to the limitations in paragraph 4(a), below;
  v. rights protecting the extraction, dissemination, use and reuse of data
     in a Work;
 vi. database rights (such as those arising under Directive 96/9/EC of the
     European Parliament and of the Council of 11 March 1996 on the legal
     protection of databases, and under any national implementation
     thereof, including any amended or successor version of such
     directive); and
vii. other similar, equivalent or corresponding rights throughout the
     world based on applicable law or treaty, and any national
     implementations thereof.

2. Waiver. To the greatest extent permitted by, but not in contravention
of, applicable law, Affirmer hereby overtly, fully, permanently,
irrevocably and unconditionally waives, abandons, and surrenders all of
Affirmer's Copyright and Related Rights and associated claims and causes
of action, whether now known or unknown (including existing as well as
future claims and causes of action), in the Work (i) in all territories
worldwide, (ii) for the maximum duration provided by applicable law or
treaty (including future time extensions), (iii) in any current or future
medium and for any number of copies, and (iv) for any purpose whatsoever,
including without limitation commercial, advertising or promotional
purposes (the "Waiver"). Affirmer makes the Waiver for the benefit of each
member of the public at large and to the detriment of Affirmer's heirs and
successors, fully intending that such Waiver shall not be subject to
revocation, rescission, cancellation, termination, or any other legal or
equitable action to disrupt the quiet enjoyment of the Work by the public
as contemplated by Affirmer's express Statement of Purpose.

3. Public License Fallback. Should any part of the Waiver for any reason
be judged legally invalid or ineffective under applicable law, then the
Waiver shall be preserved to the maximum extent permitted taking into
account Affirmer's express Statement of Purpose. In addition, to the
extent the Waiver is so judged Affirmer hereby grants to each affected
person a royalty-free, non transferable, non sublicensable, non exclusive,
irrevocable and unconditional license to exercise Affirmer's Copyright and
Related Rights in the Work (i) in all territories worldwide, (ii) for the
maximum duration provided by applicable law or treaty (including future
time extensions), (iii) in any current or future medium and for any number
of copies, and (iv) for any purpose whatsoever, including without
limitation commercial, advertising or promotional purposes (the
"License"). The License shall be deemed effective as of the date CC0 was
applied by Affirmer to the Work. Should any part of the License for any
reason be judged legally invalid or ineffective under applicable law, such
partial invalidity or ineffectiveness shall not invalidate the remainder
of the License, and in such case Affirmer hereby affirms that he or she
will not (i) exercise any of his or her remaining Copyright and Related
Rights in the Work or (ii) assert any associated claims and causes of
action with respect to the Work, in either case contrary to Affirmer's
express Statement of Purpose.

4. Limitations and Disclaimers.

 a. No trademark or patent rights held by Affirmer are waived, abandoned,
    surrendered, licensed or otherwise affected by this document.
 b. Affirmer offers the Work as-is and makes no representations or
    warranties of any kind concerning the Work, express, implied,
    statutory or otherwise, including without limitation warranties of
    title, merchantability, fitness for a particular purpose, non
    infringement, or the absence of latent or other defects, accuracy, or
    the present or absence of errors, whether or not discoverable, all to
    the greatest extent permissible under applicable law.
 c. Affirmer disclaims responsibility for clearing rights of other persons
    that may apply to the Work or any use thereof, including without
    limitation any person's Copyright and Related Rights in the Work.
    Further, Affirmer disclaims responsibility for obtaining any necessary
    consents, permissions or other rights required for any use of the
    Work.
 d. Affirmer understands and acknowledges that Creative Commons is not a
    party to this document and has no duty or obligation with respect to
    this CC0 or use of the Work.

</document_content>
</document>
<document index="13">
<source>e:\Neuer Workspace\peis\peis\peis\PROJECT_MANIFEST.md</source>
<document_content>
# Projekt-Manifest: Personal Epistemic Information System (PEIS)

## Projektziel
Entwicklung eines lokalen Informationsmanagementsystems zur Verbesserung persönlicher Informationsqualität. Das System sammelt Informationen, strukturiert sie und stellt Beziehungen zwischen Quellen (`Source`), Behauptungen (`Claim`) und Evidenz (`Evidence`) her, um den Benutzer bei der rationalen Informationsverarbeitung zu unterstützen. Das System bewertet keine Wahrheiten, sondern fokussiert sich auf die nachvollziehbare Strukturierung.

## Aktueller Entwicklungsstand
- **Phase:** Initialisierung der Foundation (Clean Architecture & Domain Layer).
- **Status:** Die Verzeichnisstruktur für Clean Architecture und die reinen Domain-Entities wurden etabliert.

## Implementierte Features
- **Clean Architecture Grundstruktur:** Ordner für `/domain`, `/application`, `/infrastructure`, `/presentation`.
- **Domain Models:**
  - `Source`
  - `Article`
  - `Claim` (mit `ClaimType` und `ClaimStatus`)
  - `Evidence`
- **Dokumentation:** `ARCHITECTURE.md` und `PROJECT_MANIFEST.md` verfasst.

## Offene Aufgaben
- [ ] **Application Layer:** Definition der Repository Interfaces (z.B. `SourceRepository`, `ClaimRepository`).
- [ ] **Application Layer:** Implementierung erster Use Cases (z.B. `RegisterSource`, `ExtractClaimFromArticle`).
- [ ] **Infrastructure Layer:** Aufbau der lokalen Datenbank (z.B. SQLite) und Implementierung der Repositories inkl. Mapping-Logik.
- [ ] **Presentation Layer:** Aufbau eines lokalen Interfaces (CLI oder Web-UI).

</document_content>
</document>
<document index="14">
<source>e:\Neuer Workspace\peis\peis\peis\README.md</source>
<document_content>
# peis
Personal Epistemic Information System

</document_content>
</document>

</document_content>
</document>
<document index="9">
<source>e:\Neuer Workspace\peis\peis\domain\domain\domain.code-workspace</source>
<document_content>
{
	"folders": [
		{
			"path": ".."
		}
	],
	"settings": {}
}
</document_content>
</document>
<document index="10">
<source>e:\Neuer Workspace\peis\peis\domain\domain\entities.py</source>
<document_content>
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

</document_content>
</document>
<document index="11">
<source>e:\Neuer Workspace\peis\peis\domain\domain\enums.py</source>
<document_content>
from enum import Enum

class ClaimType(Enum):
    FACTUAL = "FACTUAL"
    STATISTICAL = "STATISTICAL"
    CAUSAL = "CAUSAL"
    PREDICTION = "PREDICTION"
    OPINION = "OPINION"


class ClaimStatus(Enum):
    UNKNOWN = "UNKNOWN"
    SUPPORTED = "SUPPORTED"
    CONTESTED = "CONTESTED"
    REFUTED = "REFUTED"

</document_content>
</document>
<document index="12">
<source>e:\Neuer Workspace\peis\peis\LICENSE</source>
<document_content>
Creative Commons Legal Code

CC0 1.0 Universal

    CREATIVE COMMONS CORPORATION IS NOT A LAW FIRM AND DOES NOT PROVIDE
    LEGAL SERVICES. DISTRIBUTION OF THIS DOCUMENT DOES NOT CREATE AN
    ATTORNEY-CLIENT RELATIONSHIP. CREATIVE COMMONS PROVIDES THIS
    INFORMATION ON AN "AS-IS" BASIS. CREATIVE COMMONS MAKES NO WARRANTIES
    REGARDING THE USE OF THIS DOCUMENT OR THE INFORMATION OR WORKS
    PROVIDED HEREUNDER, AND DISCLAIMS LIABILITY FOR DAMAGES RESULTING FROM
    THE USE OF THIS DOCUMENT OR THE INFORMATION OR WORKS PROVIDED
    HEREUNDER.

Statement of Purpose

The laws of most jurisdictions throughout the world automatically confer
exclusive Copyright and Related Rights (defined below) upon the creator
and subsequent owner(s) (each and all, an "owner") of an original work of
authorship and/or a database (each, a "Work").

Certain owners wish to permanently relinquish those rights to a Work for
the purpose of contributing to a commons of creative, cultural and
scientific works ("Commons") that the public can reliably and without fear
of later claims of infringement build upon, modify, incorporate in other
works, reuse and redistribute as freely as possible in any form whatsoever
and for any purposes, including without limitation commercial purposes.
These owners may contribute to the Commons to promote the ideal of a free
culture and the further production of creative, cultural and scientific
works, or to gain reputation or greater distribution for their Work in
part through the use and efforts of others.

For these and/or other purposes and motivations, and without any
expectation of additional consideration or compensation, the person
associating CC0 with a Work (the "Affirmer"), to the extent that he or she
is an owner of Copyright and Related Rights in the Work, voluntarily
elects to apply CC0 to the Work and publicly distribute the Work under its
terms, with knowledge of his or her Copyright and Related Rights in the
Work and the meaning and intended legal effect of CC0 on those rights.

1. Copyright and Related Rights. A Work made available under CC0 may be
protected by copyright and related or neighboring rights ("Copyright and
Related Rights"). Copyright and Related Rights include, but are not
limited to, the following:

  i. the right to reproduce, adapt, distribute, perform, display,
     communicate, and translate a Work;
 ii. moral rights retained by the original author(s) and/or performer(s);
iii. publicity and privacy rights pertaining to a person's image or
     likeness depicted in a Work;
 iv. rights protecting against unfair competition in regards to a Work,
     subject to the limitations in paragraph 4(a), below;
  v. rights protecting the extraction, dissemination, use and reuse of data
     in a Work;
 vi. database rights (such as those arising under Directive 96/9/EC of the
     European Parliament and of the Council of 11 March 1996 on the legal
     protection of databases, and under any national implementation
     thereof, including any amended or successor version of such
     directive); and
vii. other similar, equivalent or corresponding rights throughout the
     world based on applicable law or treaty, and any national
     implementations thereof.

2. Waiver. To the greatest extent permitted by, but not in contravention
of, applicable law, Affirmer hereby overtly, fully, permanently,
irrevocably and unconditionally waives, abandons, and surrenders all of
Affirmer's Copyright and Related Rights and associated claims and causes
of action, whether now known or unknown (including existing as well as
future claims and causes of action), in the Work (i) in all territories
worldwide, (ii) for the maximum duration provided by applicable law or
treaty (including future time extensions), (iii) in any current or future
medium and for any number of copies, and (iv) for any purpose whatsoever,
including without limitation commercial, advertising or promotional
purposes (the "Waiver"). Affirmer makes the Waiver for the benefit of each
member of the public at large and to the detriment of Affirmer's heirs and
successors, fully intending that such Waiver shall not be subject to
revocation, rescission, cancellation, termination, or any other legal or
equitable action to disrupt the quiet enjoyment of the Work by the public
as contemplated by Affirmer's express Statement of Purpose.

3. Public License Fallback. Should any part of the Waiver for any reason
be judged legally invalid or ineffective under applicable law, then the
Waiver shall be preserved to the maximum extent permitted taking into
account Affirmer's express Statement of Purpose. In addition, to the
extent the Waiver is so judged Affirmer hereby grants to each affected
person a royalty-free, non transferable, non sublicensable, non exclusive,
irrevocable and unconditional license to exercise Affirmer's Copyright and
Related Rights in the Work (i) in all territories worldwide, (ii) for the
maximum duration provided by applicable law or treaty (including future
time extensions), (iii) in any current or future medium and for any number
of copies, and (iv) for any purpose whatsoever, including without
limitation commercial, advertising or promotional purposes (the
"License"). The License shall be deemed effective as of the date CC0 was
applied by Affirmer to the Work. Should any part of the License for any
reason be judged legally invalid or ineffective under applicable law, such
partial invalidity or ineffectiveness shall not invalidate the remainder
of the License, and in such case Affirmer hereby affirms that he or she
will not (i) exercise any of his or her remaining Copyright and Related
Rights in the Work or (ii) assert any associated claims and causes of
action with respect to the Work, in either case contrary to Affirmer's
express Statement of Purpose.

4. Limitations and Disclaimers.

 a. No trademark or patent rights held by Affirmer are waived, abandoned,
    surrendered, licensed or otherwise affected by this document.
 b. Affirmer offers the Work as-is and makes no representations or
    warranties of any kind concerning the Work, express, implied,
    statutory or otherwise, including without limitation warranties of
    title, merchantability, fitness for a particular purpose, non
    infringement, or the absence of latent or other defects, accuracy, or
    the present or absence of errors, whether or not discoverable, all to
    the greatest extent permissible under applicable law.
 c. Affirmer disclaims responsibility for clearing rights of other persons
    that may apply to the Work or any use thereof, including without
    limitation any person's Copyright and Related Rights in the Work.
    Further, Affirmer disclaims responsibility for obtaining any necessary
    consents, permissions or other rights required for any use of the
    Work.
 d. Affirmer understands and acknowledges that Creative Commons is not a
    party to this document and has no duty or obligation with respect to
    this CC0 or use of the Work.

</document_content>
</document>
<document index="13">
<source>e:\Neuer Workspace\peis\peis\PROJECT_MANIFEST.md</source>
<document_content>
# Projekt-Manifest: Personal Epistemic Information System (PEIS)

## Projektziel
Entwicklung eines lokalen Informationsmanagementsystems zur Verbesserung persönlicher Informationsqualität. Das System sammelt Informationen, strukturiert sie und stellt Beziehungen zwischen Quellen (`Source`), Behauptungen (`Claim`) und Evidenz (`Evidence`) her, um den Benutzer bei der rationalen Informationsverarbeitung zu unterstützen. Das System bewertet keine Wahrheiten, sondern fokussiert sich auf die nachvollziehbare Strukturierung.

## Aktueller Entwicklungsstand
- **Phase:** Initialisierung der Foundation (Clean Architecture & Domain Layer).
- **Status:** Die Verzeichnisstruktur für Clean Architecture und die reinen Domain-Entities wurden etabliert.

## Implementierte Features
- **Clean Architecture Grundstruktur:** Ordner für `/domain`, `/application`, `/infrastructure`, `/presentation`.
- **Domain Models:**
  - `Source`
  - `Article`
  - `Claim` (mit `ClaimType` und `ClaimStatus`)
  - `Evidence`
- **Dokumentation:** `ARCHITECTURE.md` und `PROJECT_MANIFEST.md` verfasst.

## Offene Aufgaben
- [ ] **Application Layer:** Definition der Repository Interfaces (z.B. `SourceRepository`, `ClaimRepository`).
- [ ] **Application Layer:** Implementierung erster Use Cases (z.B. `RegisterSource`, `ExtractClaimFromArticle`).
- [ ] **Infrastructure Layer:** Aufbau der lokalen Datenbank (z.B. SQLite) und Implementierung der Repositories inkl. Mapping-Logik.
- [ ] **Presentation Layer:** Aufbau eines lokalen Interfaces (CLI oder Web-UI).

</document_content>
</document>
<document index="14">
<source>e:\Neuer Workspace\peis\peis\README.md</source>
<document_content>
# peis
Personal Epistemic Information System

</document_content>
</document>


</document_content>
</document>
<document index="16">
<source>e:\Neuer Workspace\peis\peis\domain\entities.py</source>
<document_content>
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

</document_content>
</document>
<document index="17">
<source>e:\Neuer Workspace\peis\peis\domain\enums.py</source>
<document_content>
from enum import Enum

class ClaimType(Enum):
    FACTUAL = "FACTUAL"
    STATISTICAL = "STATISTICAL"
    CAUSAL = "CAUSAL"
    PREDICTION = "PREDICTION"
    OPINION = "OPINION"


class ClaimStatus(Enum):
    UNKNOWN = "UNKNOWN"
    SUPPORTED = "SUPPORTED"
    CONTESTED = "CONTESTED"
    REFUTED = "REFUTED"

</document_content>
</document>
<document index="18">
<source>e:\Neuer Workspace\peis\peis\LICENSE</source>
<document_content>
Creative Commons Legal Code

CC0 1.0 Universal

    CREATIVE COMMONS CORPORATION IS NOT A LAW FIRM AND DOES NOT PROVIDE
    LEGAL SERVICES. DISTRIBUTION OF THIS DOCUMENT DOES NOT CREATE AN
    ATTORNEY-CLIENT RELATIONSHIP. CREATIVE COMMONS PROVIDES THIS
    INFORMATION ON AN "AS-IS" BASIS. CREATIVE COMMONS MAKES NO WARRANTIES
    REGARDING THE USE OF THIS DOCUMENT OR THE INFORMATION OR WORKS
    PROVIDED HEREUNDER, AND DISCLAIMS LIABILITY FOR DAMAGES RESULTING FROM
    THE USE OF THIS DOCUMENT OR THE INFORMATION OR WORKS PROVIDED
    HEREUNDER.

Statement of Purpose

The laws of most jurisdictions throughout the world automatically confer
exclusive Copyright and Related Rights (defined below) upon the creator
and subsequent owner(s) (each and all, an "owner") of an original work of
authorship and/or a database (each, a "Work").

Certain owners wish to permanently relinquish those rights to a Work for
the purpose of contributing to a commons of creative, cultural and
scientific works ("Commons") that the public can reliably and without fear
of later claims of infringement build upon, modify, incorporate in other
works, reuse and redistribute as freely as possible in any form whatsoever
and for any purposes, including without limitation commercial purposes.
These owners may contribute to the Commons to promote the ideal of a free
culture and the further production of creative, cultural and scientific
works, or to gain reputation or greater distribution for their Work in
part through the use and efforts of others.

For these and/or other purposes and motivations, and without any
expectation of additional consideration or compensation, the person
associating CC0 with a Work (the "Affirmer"), to the extent that he or she
is an owner of Copyright and Related Rights in the Work, voluntarily
elects to apply CC0 to the Work and publicly distribute the Work under its
terms, with knowledge of his or her Copyright and Related Rights in the
Work and the meaning and intended legal effect of CC0 on those rights.

1. Copyright and Related Rights. A Work made available under CC0 may be
protected by copyright and related or neighboring rights ("Copyright and
Related Rights"). Copyright and Related Rights include, but are not
limited to, the following:

  i. the right to reproduce, adapt, distribute, perform, display,
     communicate, and translate a Work;
 ii. moral rights retained by the original author(s) and/or performer(s);
iii. publicity and privacy rights pertaining to a person's image or
     likeness depicted in a Work;
 iv. rights protecting against unfair competition in regards to a Work,
     subject to the limitations in paragraph 4(a), below;
  v. rights protecting the extraction, dissemination, use and reuse of data
     in a Work;
 vi. database rights (such as those arising under Directive 96/9/EC of the
     European Parliament and of the Council of 11 March 1996 on the legal
     protection of databases, and under any national implementation
     thereof, including any amended or successor version of such
     directive); and
vii. other similar, equivalent or corresponding rights throughout the
     world based on applicable law or treaty, and any national
     implementations thereof.

2. Waiver. To the greatest extent permitted by, but not in contravention
of, applicable law, Affirmer hereby overtly, fully, permanently,
irrevocably and unconditionally waives, abandons, and surrenders all of
Affirmer's Copyright and Related Rights and associated claims and causes
of action, whether now known or unknown (including existing as well as
future claims and causes of action), in the Work (i) in all territories
worldwide, (ii) for the maximum duration provided by applicable law or
treaty (including future time extensions), (iii) in any current or future
medium and for any number of copies, and (iv) for any purpose whatsoever,
including without limitation commercial, advertising or promotional
purposes (the "Waiver"). Affirmer makes the Waiver for the benefit of each
member of the public at large and to the detriment of Affirmer's heirs and
successors, fully intending that such Waiver shall not be subject to
revocation, rescission, cancellation, termination, or any other legal or
equitable action to disrupt the quiet enjoyment of the Work by the public
as contemplated by Affirmer's express Statement of Purpose.

3. Public License Fallback. Should any part of the Waiver for any reason
be judged legally invalid or ineffective under applicable law, then the
Waiver shall be preserved to the maximum extent permitted taking into
account Affirmer's express Statement of Purpose. In addition, to the
extent the Waiver is so judged Affirmer hereby grants to each affected
person a royalty-free, non transferable, non sublicensable, non exclusive,
irrevocable and unconditional license to exercise Affirmer's Copyright and
Related Rights in the Work (i) in all territories worldwide, (ii) for the
maximum duration provided by applicable law or treaty (including future
time extensions), (iii) in any current or future medium and for any number
of copies, and (iv) for any purpose whatsoever, including without
limitation commercial, advertising or promotional purposes (the
"License"). The License shall be deemed effective as of the date CC0 was
applied by Affirmer to the Work. Should any part of the License for any
reason be judged legally invalid or ineffective under applicable law, such
partial invalidity or ineffectiveness shall not invalidate the remainder
of the License, and in such case Affirmer hereby affirms that he or she
will not (i) exercise any of his or her remaining Copyright and Related
Rights in the Work or (ii) assert any associated claims and causes of
action with respect to the Work, in either case contrary to Affirmer's
express Statement of Purpose.

4. Limitations and Disclaimers.

 a. No trademark or patent rights held by Affirmer are waived, abandoned,
    surrendered, licensed or otherwise affected by this document.
 b. Affirmer offers the Work as-is and makes no representations or
    warranties of any kind concerning the Work, express, implied,
    statutory or otherwise, including without limitation warranties of
    title, merchantability, fitness for a particular purpose, non
    infringement, or the absence of latent or other defects, accuracy, or
    the present or absence of errors, whether or not discoverable, all to
    the greatest extent permissible under applicable law.
 c. Affirmer disclaims responsibility for clearing rights of other persons
    that may apply to the Work or any use thereof, including without
    limitation any person's Copyright and Related Rights in the Work.
    Further, Affirmer disclaims responsibility for obtaining any necessary
    consents, permissions or other rights required for any use of the
    Work.
 d. Affirmer understands and acknowledges that Creative Commons is not a
    party to this document and has no duty or obligation with respect to
    this CC0 or use of the Work.

</document_content>
</document>
<document index="19">
<source>e:\Neuer Workspace\peis\peis\PROJECT_MANIFEST.md</source>
<document_content>
# Projekt-Manifest: Personal Epistemic Information System (PEIS)

## Projektziel
Entwicklung eines lokalen Informationsmanagementsystems zur Verbesserung persönlicher Informationsqualität. Das System sammelt Informationen, strukturiert sie und stellt Beziehungen zwischen Quellen (`Source`), Behauptungen (`Claim`) und Evidenz (`Evidence`) her, um den Benutzer bei der rationalen Informationsverarbeitung zu unterstützen. Das System bewertet keine Wahrheiten, sondern fokussiert sich auf die nachvollziehbare Strukturierung.

## Aktueller Entwicklungsstand
- **Phase:** Implementierung des Application Layers.
- **Status:** Die grundlegenden Use Cases, DTOs und Repository-Interfaces wurden etabliert und validiert.

## Implementierte Features
- [x] **Clean Architecture Grundstruktur** etabliert.
- [x] **Domain Layer:** Models (`Source`, `Article`, `Claim`, `Evidence`), Enums (`ClaimType`, `ClaimStatus`).
- [x] **Application Layer:** 
  - DTOs (`SourceDTO`, `ArticleDTO`, `ClaimDTO`, `EvidenceDTO`)
  - Exceptions (`InvalidInputException`, `EntityNotFoundException`)
  - Repository-Interfaces (`SourceRepository`, `ArticleRepository`, `ClaimRepository`, `EvidenceRepository`)
  - Use Cases (`CreateSourceUseCase`, `CreateArticleUseCase`, `CreateClaimUseCase`, `AddEvidenceUseCase`)
- [x] **Dokumentation:** `ARCHITECTURE.md` und `PROJECT_MANIFEST.md` aktualisiert.

## Offene Aufgaben
- [ ] **Infrastructure Layer:** Aufbau der lokalen Datenbank (z.B. SQLite) und Implementierung der Repositories inkl. Mapping-Logik von DB-Models zu Domain-Entities.
- [ ] **Presentation Layer:** Aufbau eines lokalen Interfaces (CLI oder Web-UI).

</document_content>
</document>
<document index="20">
<source>e:\Neuer Workspace\peis\peis\README.md</source>
<document_content>
# peis
Personal Epistemic Information System

</document_content>
</document>


</document_content>
</document>
<document index="15">
<source>e:\Neuer Workspace\peis\peis\domain\entities.py</source>
<document_content>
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

</document_content>
</document>
<document index="16">
<source>e:\Neuer Workspace\peis\peis\domain\enums.py</source>
<document_content>
from enum import Enum

class ClaimType(Enum):
    FACTUAL = "FACTUAL"
    STATISTICAL = "STATISTICAL"
    CAUSAL = "CAUSAL"
    PREDICTION = "PREDICTION"
    OPINION = "OPINION"


class ClaimStatus(Enum):
    UNKNOWN = "UNKNOWN"
    SUPPORTED = "SUPPORTED"
    CONTESTED = "CONTESTED"
    REFUTED = "REFUTED"

</document_content>
</document>
<document index="17">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\di.py</source>
<document_content>
# infrastructure/di.py
from infrastructure.database.manager import DatabaseManager
from infrastructure.database.repositories import (
    SqliteSourceRepository, 
    SqliteArticleRepository, 
    SqliteClaimRepository, 
    SqliteEvidenceRepository
)

class InfrastructureContainer:
    """
    Composition Root für den Infrastructure Layer.
    Wird von der Main-Methode (z.B. UI/CLI) initialisiert.
    """
    def __init__(self, db_url: str = "sqlite:///peis.db"):
        self.db_manager = DatabaseManager(db_url)
        self.db_manager.initialize_database()
        
        # Singleton-Repositories initialisieren
        self.source_repository = SqliteSourceRepository(self.db_manager.SessionFactory)
        self.article_repository = SqliteArticleRepository(self.db_manager.SessionFactory)
        self.claim_repository = SqliteClaimRepository(self.db_manager.SessionFactory)
        self.evidence_repository = SqliteEvidenceRepository(self.db_manager.SessionFactory)
</document_content>
</document>
<document index="18">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\manager.py</source>
<document_content>
# infrastructure/database/manager.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from infrastructure.database.models import Base

class DatabaseManager:
    def __init__(self, db_url: str = "sqlite:///peis.db"):
        self.engine = create_engine(db_url, connect_args={"check_same_thread": False})
        self.SessionFactory = sessionmaker(bind=self.engine, autocommit=False, autoflush=False)
        
    def initialize_database(self):
        """Erstellt alle Tabellen (Migration Vorbereitung)."""
        Base.metadata.create_all(self.engine)
</document_content>
</document>
<document index="19">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\mappers.py</source>
<document_content>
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
</document_content>
</document>
<document index="20">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\models.py</source>
<document_content>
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
</document_content>
</document>
<document index="21">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\repositories.py</source>
<document_content>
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
</document_content>
</document>
<document index="22">
<source>e:\Neuer Workspace\peis\peis\LICENSE</source>
<document_content>
Creative Commons Legal Code

CC0 1.0 Universal

    CREATIVE COMMONS CORPORATION IS NOT A LAW FIRM AND DOES NOT PROVIDE
    LEGAL SERVICES. DISTRIBUTION OF THIS DOCUMENT DOES NOT CREATE AN
    ATTORNEY-CLIENT RELATIONSHIP. CREATIVE COMMONS PROVIDES THIS
    INFORMATION ON AN "AS-IS" BASIS. CREATIVE COMMONS MAKES NO WARRANTIES
    REGARDING THE USE OF THIS DOCUMENT OR THE INFORMATION OR WORKS
    PROVIDED HEREUNDER, AND DISCLAIMS LIABILITY FOR DAMAGES RESULTING FROM
    THE USE OF THIS DOCUMENT OR THE INFORMATION OR WORKS PROVIDED
    HEREUNDER.

Statement of Purpose

The laws of most jurisdictions throughout the world automatically confer
exclusive Copyright and Related Rights (defined below) upon the creator
and subsequent owner(s) (each and all, an "owner") of an original work of
authorship and/or a database (each, a "Work").

Certain owners wish to permanently relinquish those rights to a Work for
the purpose of contributing to a commons of creative, cultural and
scientific works ("Commons") that the public can reliably and without fear
of later claims of infringement build upon, modify, incorporate in other
works, reuse and redistribute as freely as possible in any form whatsoever
and for any purposes, including without limitation commercial purposes.
These owners may contribute to the Commons to promote the ideal of a free
culture and the further production of creative, cultural and scientific
works, or to gain reputation or greater distribution for their Work in
part through the use and efforts of others.

For these and/or other purposes and motivations, and without any
expectation of additional consideration or compensation, the person
associating CC0 with a Work (the "Affirmer"), to the extent that he or she
is an owner of Copyright and Related Rights in the Work, voluntarily
elects to apply CC0 to the Work and publicly distribute the Work under its
terms, with knowledge of his or her Copyright and Related Rights in the
Work and the meaning and intended legal effect of CC0 on those rights.

1. Copyright and Related Rights. A Work made available under CC0 may be
protected by copyright and related or neighboring rights ("Copyright and
Related Rights"). Copyright and Related Rights include, but are not
limited to, the following:

  i. the right to reproduce, adapt, distribute, perform, display,
     communicate, and translate a Work;
 ii. moral rights retained by the original author(s) and/or performer(s);
iii. publicity and privacy rights pertaining to a person's image or
     likeness depicted in a Work;
 iv. rights protecting against unfair competition in regards to a Work,
     subject to the limitations in paragraph 4(a), below;
  v. rights protecting the extraction, dissemination, use and reuse of data
     in a Work;
 vi. database rights (such as those arising under Directive 96/9/EC of the
     European Parliament and of the Council of 11 March 1996 on the legal
     protection of databases, and under any national implementation
     thereof, including any amended or successor version of such
     directive); and
vii. other similar, equivalent or corresponding rights throughout the
     world based on applicable law or treaty, and any national
     implementations thereof.

2. Waiver. To the greatest extent permitted by, but not in contravention
of, applicable law, Affirmer hereby overtly, fully, permanently,
irrevocably and unconditionally waives, abandons, and surrenders all of
Affirmer's Copyright and Related Rights and associated claims and causes
of action, whether now known or unknown (including existing as well as
future claims and causes of action), in the Work (i) in all territories
worldwide, (ii) for the maximum duration provided by applicable law or
treaty (including future time extensions), (iii) in any current or future
medium and for any number of copies, and (iv) for any purpose whatsoever,
including without limitation commercial, advertising or promotional
purposes (the "Waiver"). Affirmer makes the Waiver for the benefit of each
member of the public at large and to the detriment of Affirmer's heirs and
successors, fully intending that such Waiver shall not be subject to
revocation, rescission, cancellation, termination, or any other legal or
equitable action to disrupt the quiet enjoyment of the Work by the public
as contemplated by Affirmer's express Statement of Purpose.

3. Public License Fallback. Should any part of the Waiver for any reason
be judged legally invalid or ineffective under applicable law, then the
Waiver shall be preserved to the maximum extent permitted taking into
account Affirmer's express Statement of Purpose. In addition, to the
extent the Waiver is so judged Affirmer hereby grants to each affected
person a royalty-free, non transferable, non sublicensable, non exclusive,
irrevocable and unconditional license to exercise Affirmer's Copyright and
Related Rights in the Work (i) in all territories worldwide, (ii) for the
maximum duration provided by applicable law or treaty (including future
time extensions), (iii) in any current or future medium and for any number
of copies, and (iv) for any purpose whatsoever, including without
limitation commercial, advertising or promotional purposes (the
"License"). The License shall be deemed effective as of the date CC0 was
applied by Affirmer to the Work. Should any part of the License for any
reason be judged legally invalid or ineffective under applicable law, such
partial invalidity or ineffectiveness shall not invalidate the remainder
of the License, and in such case Affirmer hereby affirms that he or she
will not (i) exercise any of his or her remaining Copyright and Related
Rights in the Work or (ii) assert any associated claims and causes of
action with respect to the Work, in either case contrary to Affirmer's
express Statement of Purpose.

4. Limitations and Disclaimers.

 a. No trademark or patent rights held by Affirmer are waived, abandoned,
    surrendered, licensed or otherwise affected by this document.
 b. Affirmer offers the Work as-is and makes no representations or
    warranties of any kind concerning the Work, express, implied,
    statutory or otherwise, including without limitation warranties of
    title, merchantability, fitness for a particular purpose, non
    infringement, or the absence of latent or other defects, accuracy, or
    the present or absence of errors, whether or not discoverable, all to
    the greatest extent permissible under applicable law.
 c. Affirmer disclaims responsibility for clearing rights of other persons
    that may apply to the Work or any use thereof, including without
    limitation any person's Copyright and Related Rights in the Work.
    Further, Affirmer disclaims responsibility for obtaining any necessary
    consents, permissions or other rights required for any use of the
    Work.
 d. Affirmer understands and acknowledges that Creative Commons is not a
    party to this document and has no duty or obligation with respect to
    this CC0 or use of the Work.

</document_content>
</document>
<document index="23">
<source>e:\Neuer Workspace\peis\peis\PROJECT_MANIFEST.md</source>
<document_content>
# Projekt-Manifest: Personal Epistemic Information System (PEIS)

## Projektziel
Entwicklung eines lokalen Informationsmanagementsystems zur Verbesserung persönlicher Informationsqualität. Das System sammelt Informationen, strukturiert sie und stellt Beziehungen zwischen Quellen (`Source`), Behauptungen (`Claim`) und Evidenz (`Evidence`) her, um den Benutzer bei der rationalen Informationsverarbeitung zu unterstützen. Das System bewertet keine Wahrheiten, sondern fokussiert sich auf die nachvollziehbare Strukturierung.

## Aktueller Entwicklungsstand
- **Phase:** Implementierung des Application Layers.
- **Status:** Die grundlegenden Use Cases, DTOs und Repository-Interfaces wurden etabliert und validiert.

## Implementierte Features
- [x] **Clean Architecture Grundstruktur** etabliert.
- [x] **Domain Layer:** Models (`Source`, `Article`, `Claim`, `Evidence`), Enums (`ClaimType`, `ClaimStatus`).
- [x] **Application Layer:** 
  - DTOs (`SourceDTO`, `ArticleDTO`, `ClaimDTO`, `EvidenceDTO`)
  - Exceptions (`InvalidInputException`, `EntityNotFoundException`)
  - Repository-Interfaces (`SourceRepository`, `ArticleRepository`, `ClaimRepository`, `EvidenceRepository`)
  - Use Cases (`CreateSourceUseCase`, `CreateArticleUseCase`, `CreateClaimUseCase`, `AddEvidenceUseCase`)
- [x] **Dokumentation:** `ARCHITECTURE.md` und `PROJECT_MANIFEST.md` aktualisiert.

## Offene Aufgaben
- [ ] **Infrastructure Layer:** Aufbau der lokalen Datenbank (z.B. SQLite) und Implementierung der Repositories inkl. Mapping-Logik von DB-Models zu Domain-Entities.
- [ ] **Presentation Layer:** Aufbau eines lokalen Interfaces (CLI oder Web-UI).
Markdown:
## Aktueller Entwicklungsstand
- **Phase:** Implementierung der Infrastructure & Persistenz.
- **Status:** Lokale SQLite-Datenbank, ORM-Mappers und Repositories wurden erfolgreich gemäß Clean Architecture implementiert. Die Domain-Layer Isolation wurde beibehalten.

## Implementierte Features
- [x] **Clean Architecture Grundstruktur** etabliert.
- [x] **Domain Layer:** Models (`Source`, `Article`, `Claim`, `Evidence`), Enums (`ClaimType`, `ClaimStatus`).
- [x] **Application Layer:** DTOs, Exceptions, Repository-Interfaces, Use Cases.
- [x] **Infrastructure Layer:** 
  - SQLite Datenbank via SQLAlchemy
  - ORM Datenmodelle und Mapping Pattern (Domain ↔ ORM)
  - Vollständige Implementierung der Repository-Interfaces (z.B. `SqliteSourceRepository`)
  - Composition Root / Dependency Container (`InfrastructureContainer`)
- [x] **Dokumentation:** `ARCHITECTURE.md` und `PROJECT_MANIFEST.md` aktualisiert.

## Offene Aufgaben
- [ ] **Presentation Layer:** Aufbau eines lokalen Interfaces (CLI oder Web-UI).
- [ ] **Application Layer Erweitung:** Logik für die Verknüpfung von `Article` und `Claim` ergänzen (bisher asynchron durch M-to-N Persistenzstruktur vorbereitet).
</document_content>
</document>
<document index="24">
<source>e:\Neuer Workspace\peis\peis\README.md</source>
<document_content>
# peis
Personal Epistemic Information System

</document_content>
</document>

</documents>
</document_content>
</document>
<document index="14">
<source>e:\Neuer Workspace\peis\peis\domain\entities.py</source>
<document_content>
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

</document_content>
</document>
<document index="15">
<source>e:\Neuer Workspace\peis\peis\domain\enums.py</source>
<document_content>
from enum import Enum

class ClaimType(Enum):
    FACTUAL = "FACTUAL"
    STATISTICAL = "STATISTICAL"
    CAUSAL = "CAUSAL"
    PREDICTION = "PREDICTION"
    OPINION = "OPINION"


class ClaimStatus(Enum):
    UNKNOWN = "UNKNOWN"
    SUPPORTED = "SUPPORTED"
    CONTESTED = "CONTESTED"
    REFUTED = "REFUTED"

</document_content>
</document>
<document index="16">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\di.py</source>
<document_content>
# infrastructure/di.py
from infrastructure.database.manager import DatabaseManager
from infrastructure.database.repositories import (
    SqliteSourceRepository, 
    SqliteArticleRepository, 
    SqliteClaimRepository, 
    SqliteEvidenceRepository
)

class InfrastructureContainer:
    """
    Composition Root für den Infrastructure Layer.
    Wird von der Main-Methode (z.B. UI/CLI) initialisiert.
    """
    def __init__(self, db_url: str = "sqlite:///peis.db"):
        self.db_manager = DatabaseManager(db_url)
        self.db_manager.initialize_database()
        
        # Singleton-Repositories initialisieren
        self.source_repository = SqliteSourceRepository(self.db_manager.SessionFactory)
        self.article_repository = SqliteArticleRepository(self.db_manager.SessionFactory)
        self.claim_repository = SqliteClaimRepository(self.db_manager.SessionFactory)
        self.evidence_repository = SqliteEvidenceRepository(self.db_manager.SessionFactory)
</document_content>
</document>
<document index="17">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\manager.py</source>
<document_content>
# infrastructure/database/manager.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from infrastructure.database.models import Base

class DatabaseManager:
    def __init__(self, db_url: str = "sqlite:///peis.db"):
        self.engine = create_engine(db_url, connect_args={"check_same_thread": False})
        self.SessionFactory = sessionmaker(bind=self.engine, autocommit=False, autoflush=False)
        
    def initialize_database(self):
        """Erstellt alle Tabellen (Migration Vorbereitung)."""
        Base.metadata.create_all(self.engine)
</document_content>
</document>
<document index="18">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\mappers.py</source>
<document_content>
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
</document_content>
</document>
<document index="19">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\models.py</source>
<document_content>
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
</document_content>
</document>
<document index="20">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\repositories.py</source>
<document_content>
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
</document_content>
</document>
<document index="21">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\exceptions.py</source>
<document_content>
# infrastructure/ingestion/exceptions.py
class IngestionException(Exception):
    """Basis-Exception für alle Fehler während des Ingestion-Prozesses."""
    pass

class SourceUnreachableException(IngestionException):
    """Wird geworfen, wenn eine Quelle (URL, Feed) nicht erreichbar ist (z.B. Timeout)."""
    pass

class InvalidFormatException(IngestionException):
    """Wird geworfen, wenn das Format der Quelle (z.B. ungültiges XML/HTML) nicht geparst werden kann."""
    pass

class SecurityException(IngestionException):
    """Wird geworfen, wenn Sicherheitsrichtlinien (z.B. max. Dateigröße) verletzt werden."""
    pass
</document_content>
</document>
<document index="22">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\interfaces.py</source>
<document_content>
# infrastructure/ingestion/interfaces.py
from abc import ABC, abstractmethod
from typing import List
from uuid import UUID
from application.dtos import ArticleDTO

class ArticleSourceReader(ABC):
    @abstractmethod
    def fetch(self, url: str) -> str:
        """Ruft Rohdaten (XML, HTML, etc.) von einer Quelle ab."""
        pass

class ArticleParser(ABC):
    @abstractmethod
    def parse(self, raw_data: str, source_id: UUID) -> List[ArticleDTO]:
        """Konvertiert Rohdaten in standardisierte DTOs."""
        pass
</document_content>
</document>
<document index="23">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\normalizer.py</source>
<document_content>
# infrastructure/ingestion/normalizer.py
import re
from application.dtos import ArticleDTO

class ArticleNormalizer:
    @staticmethod
    def normalize(dto: ArticleDTO) -> ArticleDTO:
        """
        Bereinigt Rohdaten:
        - Whitespaces und Zeilenumbrüche reduzieren
        - Titel trimmen
        - HTML-Artefakte entfernen (falls durchgerutscht)
        """
        # Titel normalisieren
        if dto.title:
            dto.title = re.sub(r'\s+', ' ', dto.title).strip()
        else:
            dto.title = "Unbekannter Titel"

        # Content normalisieren
        if dto.content:
            dto.content = re.sub(r'\s+', ' ', dto.content).strip()
            
        return dto
</document_content>
</document>
<document index="24">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\pipeline.py</source>
<document_content>
# infrastructure/ingestion/pipeline.py
from typing import List
from uuid import UUID
from infrastructure.ingestion.interfaces import ArticleSourceReader, ArticleParser
from infrastructure.ingestion.normalizer import ArticleNormalizer
from application.usecases.create_article import CreateArticleUseCase
from application.dtos import ArticleDTO

class IngestionPipeline:
    def __init__(self, reader: ArticleSourceReader, parser: ArticleParser, create_article_use_case: CreateArticleUseCase):
        self.reader = reader
        self.parser = parser
        self.use_case = create_article_use_case

    def run(self, url: str, source_id: UUID) -> List[UUID]:
        """
        Führt die Ingestion-Pipeline aus.
        Gibt eine Liste der generierten Article IDs zurück.
        """
        # 1. Source Reading
        raw_data = self.reader.fetch(url)
        
        # 2. Parsing
        dtos = self.parser.parse(raw_data, source_id)
        
        saved_article_ids = []
        for dto in dtos:
            # 3. Normalization
            normalized_dto = ArticleNormalizer.normalize(dto)
            
            # 4. Application Use Case (Kein direkter DB-Zugriff!)
            article = self.use_case.execute(normalized_dto)
            saved_article_ids.append(article.id)
            
        return saved_article_ids
</document_content>
</document>
<document index="25">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\rss.py</source>
<document_content>
# infrastructure/ingestion/rss.py
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import List
from uuid import UUID

from application.dtos import ArticleDTO
from infrastructure.ingestion.interfaces import ArticleSourceReader, ArticleParser
from infrastructure.ingestion.exceptions import SourceUnreachableException, InvalidFormatException, SecurityException

class RssFeedReader(ArticleSourceReader):
    def __init__(self, timeout: int = 10, max_size_bytes: int = 5 * 1024 * 1024): # 5 MB Limit
        self.timeout = timeout
        self.max_size_bytes = max_size_bytes

    def fetch(self, url: str) -> str:
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'PEIS-Ingestion/1.0'})
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                content = b""
                while True:
                    chunk = response.read(8192)
                    if not chunk:
                        break
                    content += chunk
                    if len(content) > self.max_size_bytes:
                        raise SecurityException(f"Download überschreitet das Limit von {self.max_size_bytes} Bytes.")
                return content.decode('utf-8')
        except urllib.error.URLError as e:
            raise SourceUnreachableException(f"RSS Feed nicht erreichbar: {str(e)}")

class RssArticleParser(ArticleParser):
    def parse(self, raw_data: str, source_id: UUID) -> List[ArticleDTO]:
        articles = []
        try:
            root = ET.fromstring(raw_data)
            for item in root.findall('.//item'):
                title = item.find('title').text if item.find('title') is not None else ""
                content = item.find('description').text if item.find('description') is not None else ""
                
                # Datum parsen (Fallback auf jetzt)
                pub_date_str = item.find('pubDate').text if item.find('pubDate') is not None else None
                pub_date = datetime.now()
                # Anmerkung: Ein robusterer Parser würde verschiedene Datumsformate prüfen.
                
                articles.append(ArticleDTO(
                    title=title,
                    content=content,
                    publicationDate=pub_date,
                    sourceId=source_id
                ))
            return articles
        except ET.ParseError as e:
            raise InvalidFormatException(f"Ungültiges RSS/XML Format: {str(e)}")
</document_content>
</document>
<document index="26">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\test_ingestion.py</source>
<document_content>

</document_content>
</document>
<document index="27">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\web.py</source>
<document_content>
# infrastructure/ingestion/web.py
import urllib.request
import urllib.error
import re
from datetime import datetime
from typing import List
from uuid import UUID

from application.dtos import ArticleDTO
from infrastructure.ingestion.interfaces import ArticleSourceReader, ArticleParser
from infrastructure.ingestion.exceptions import SourceUnreachableException, SecurityException

class WebArticleFetcher(ArticleSourceReader):
    def __init__(self, timeout: int = 15, max_size_bytes: int = 10 * 1024 * 1024):
        self.timeout = timeout
        self.max_size_bytes = max_size_bytes

    def fetch(self, url: str) -> str:
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'PEIS-Ingestion/1.0'})
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                content = b""
                while True:
                    chunk = response.read(8192)
                    if not chunk:
                        break
                    content += chunk
                    if len(content) > self.max_size_bytes:
                        raise SecurityException("Webseite überschreitet die maximal erlaubte Größe.")
                
                html = content.decode('utf-8', errors='ignore')
                return self._extract_main_content(html)
        except urllib.error.URLError as e:
            raise SourceUnreachableException(f"Webseite nicht erreichbar: {str(e)}")

    def _extract_main_content(self, html: str) -> str:
        """
        Extrahierung des Hauptinhalts. 
        Entfernt Scripts, Styles und HTML-Tags.
        """
        # Suche Body
        body_match = re.search(r'<body[^>]*>(.*?)</body>', html, re.IGNORECASE | re.DOTALL)
        if not body_match:
            return ""
        
        body_text = body_match.group(1)
        # Entferne Scripts und Styles
        body_text = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', body_text, flags=re.IGNORECASE | re.DOTALL)
        # Entferne restliche HTML Tags
        clean_text = re.sub(r'<[^>]+>', ' ', body_text)
        return clean_text

class WebArticleParser(ArticleParser):
    def parse(self, raw_data: str, source_id: UUID) -> List[ArticleDTO]:
        """
        Für Webseiten nehmen wir den bereinigten Text als Content.
        Der Titel müsste idealerweise im Fetcher extrahiert werden, hier verwenden wir einen Platzhalter,
        da Web-Crawling sehr spezifisch pro Seite ist.
        """
        return [ArticleDTO(
            title="Extrahierter Web-Artikel",
            content=raw_data,
            publicationDate=datetime.now(),
            sourceId=source_id
        )]
</document_content>
</document>
<document index="28">
<source>e:\Neuer Workspace\peis\peis\LICENSE</source>
<document_content>
Creative Commons Legal Code

CC0 1.0 Universal

    CREATIVE COMMONS CORPORATION IS NOT A LAW FIRM AND DOES NOT PROVIDE
    LEGAL SERVICES. DISTRIBUTION OF THIS DOCUMENT DOES NOT CREATE AN
    ATTORNEY-CLIENT RELATIONSHIP. CREATIVE COMMONS PROVIDES THIS
    INFORMATION ON AN "AS-IS" BASIS. CREATIVE COMMONS MAKES NO WARRANTIES
    REGARDING THE USE OF THIS DOCUMENT OR THE INFORMATION OR WORKS
    PROVIDED HEREUNDER, AND DISCLAIMS LIABILITY FOR DAMAGES RESULTING FROM
    THE USE OF THIS DOCUMENT OR THE INFORMATION OR WORKS PROVIDED
    HEREUNDER.

Statement of Purpose

The laws of most jurisdictions throughout the world automatically confer
exclusive Copyright and Related Rights (defined below) upon the creator
and subsequent owner(s) (each and all, an "owner") of an original work of
authorship and/or a database (each, a "Work").

Certain owners wish to permanently relinquish those rights to a Work for
the purpose of contributing to a commons of creative, cultural and
scientific works ("Commons") that the public can reliably and without fear
of later claims of infringement build upon, modify, incorporate in other
works, reuse and redistribute as freely as possible in any form whatsoever
and for any purposes, including without limitation commercial purposes.
These owners may contribute to the Commons to promote the ideal of a free
culture and the further production of creative, cultural and scientific
works, or to gain reputation or greater distribution for their Work in
part through the use and efforts of others.

For these and/or other purposes and motivations, and without any
expectation of additional consideration or compensation, the person
associating CC0 with a Work (the "Affirmer"), to the extent that he or she
is an owner of Copyright and Related Rights in the Work, voluntarily
elects to apply CC0 to the Work and publicly distribute the Work under its
terms, with knowledge of his or her Copyright and Related Rights in the
Work and the meaning and intended legal effect of CC0 on those rights.

1. Copyright and Related Rights. A Work made available under CC0 may be
protected by copyright and related or neighboring rights ("Copyright and
Related Rights"). Copyright and Related Rights include, but are not
limited to, the following:

  i. the right to reproduce, adapt, distribute, perform, display,
     communicate, and translate a Work;
 ii. moral rights retained by the original author(s) and/or performer(s);
iii. publicity and privacy rights pertaining to a person's image or
     likeness depicted in a Work;
 iv. rights protecting against unfair competition in regards to a Work,
     subject to the limitations in paragraph 4(a), below;
  v. rights protecting the extraction, dissemination, use and reuse of data
     in a Work;
 vi. database rights (such as those arising under Directive 96/9/EC of the
     European Parliament and of the Council of 11 March 1996 on the legal
     protection of databases, and under any national implementation
     thereof, including any amended or successor version of such
     directive); and
vii. other similar, equivalent or corresponding rights throughout the
     world based on applicable law or treaty, and any national
     implementations thereof.

2. Waiver. To the greatest extent permitted by, but not in contravention
of, applicable law, Affirmer hereby overtly, fully, permanently,
irrevocably and unconditionally waives, abandons, and surrenders all of
Affirmer's Copyright and Related Rights and associated claims and causes
of action, whether now known or unknown (including existing as well as
future claims and causes of action), in the Work (i) in all territories
worldwide, (ii) for the maximum duration provided by applicable law or
treaty (including future time extensions), (iii) in any current or future
medium and for any number of copies, and (iv) for any purpose whatsoever,
including without limitation commercial, advertising or promotional
purposes (the "Waiver"). Affirmer makes the Waiver for the benefit of each
member of the public at large and to the detriment of Affirmer's heirs and
successors, fully intending that such Waiver shall not be subject to
revocation, rescission, cancellation, termination, or any other legal or
equitable action to disrupt the quiet enjoyment of the Work by the public
as contemplated by Affirmer's express Statement of Purpose.

3. Public License Fallback. Should any part of the Waiver for any reason
be judged legally invalid or ineffective under applicable law, then the
Waiver shall be preserved to the maximum extent permitted taking into
account Affirmer's express Statement of Purpose. In addition, to the
extent the Waiver is so judged Affirmer hereby grants to each affected
person a royalty-free, non transferable, non sublicensable, non exclusive,
irrevocable and unconditional license to exercise Affirmer's Copyright and
Related Rights in the Work (i) in all territories worldwide, (ii) for the
maximum duration provided by applicable law or treaty (including future
time extensions), (iii) in any current or future medium and for any number
of copies, and (iv) for any purpose whatsoever, including without
limitation commercial, advertising or promotional purposes (the
"License"). The License shall be deemed effective as of the date CC0 was
applied by Affirmer to the Work. Should any part of the License for any
reason be judged legally invalid or ineffective under applicable law, such
partial invalidity or ineffectiveness shall not invalidate the remainder
of the License, and in such case Affirmer hereby affirms that he or she
will not (i) exercise any of his or her remaining Copyright and Related
Rights in the Work or (ii) assert any associated claims and causes of
action with respect to the Work, in either case contrary to Affirmer's
express Statement of Purpose.

4. Limitations and Disclaimers.

 a. No trademark or patent rights held by Affirmer are waived, abandoned,
    surrendered, licensed or otherwise affected by this document.
 b. Affirmer offers the Work as-is and makes no representations or
    warranties of any kind concerning the Work, express, implied,
    statutory or otherwise, including without limitation warranties of
    title, merchantability, fitness for a particular purpose, non
    infringement, or the absence of latent or other defects, accuracy, or
    the present or absence of errors, whether or not discoverable, all to
    the greatest extent permissible under applicable law.
 c. Affirmer disclaims responsibility for clearing rights of other persons
    that may apply to the Work or any use thereof, including without
    limitation any person's Copyright and Related Rights in the Work.
    Further, Affirmer disclaims responsibility for obtaining any necessary
    consents, permissions or other rights required for any use of the
    Work.
 d. Affirmer understands and acknowledges that Creative Commons is not a
    party to this document and has no duty or obligation with respect to
    this CC0 or use of the Work.

</document_content>
</document>
<document index="29">
<source>e:\Neuer Workspace\peis\peis\PROJECT_MANIFEST.md</source>
<document_content>
# Projekt-Manifest: Personal Epistemic Information System (PEIS)

## Projektziel
Entwicklung eines lokalen Informationsmanagementsystems zur Verbesserung persönlicher Informationsqualität. Das System sammelt Informationen, strukturiert sie und stellt Beziehungen zwischen Quellen (`Source`), Behauptungen (`Claim`) und Evidenz (`Evidence`) her, um den Benutzer bei der rationalen Informationsverarbeitung zu unterstützen. Das System bewertet keine Wahrheiten, sondern fokussiert sich auf die nachvollziehbare Strukturierung.

## Aktueller Entwicklungsstand
- **Phase:** Implementierung des Application Layers.
- **Status:** Die grundlegenden Use Cases, DTOs und Repository-Interfaces wurden etabliert und validiert.

## Implementierte Features
- [x] **Clean Architecture Grundstruktur** etabliert.
- [x] **Domain Layer:** Models (`Source`, `Article`, `Claim`, `Evidence`), Enums (`ClaimType`, `ClaimStatus`).
- [x] **Application Layer:** 
  - DTOs (`SourceDTO`, `ArticleDTO`, `ClaimDTO`, `EvidenceDTO`)
  - Exceptions (`InvalidInputException`, `EntityNotFoundException`)
  - Repository-Interfaces (`SourceRepository`, `ArticleRepository`, `ClaimRepository`, `EvidenceRepository`)
  - Use Cases (`CreateSourceUseCase`, `CreateArticleUseCase`, `CreateClaimUseCase`, `AddEvidenceUseCase`)
- [x] **Dokumentation:** `ARCHITECTURE.md` und `PROJECT_MANIFEST.md` aktualisiert.

## Offene Aufgaben
- [ ] **Infrastructure Layer:** Aufbau der lokalen Datenbank (z.B. SQLite) und Implementierung der Repositories inkl. Mapping-Logik von DB-Models zu Domain-Entities.
- [ ] **Presentation Layer:** Aufbau eines lokalen Interfaces (CLI oder Web-UI).
Markdown:
## Aktueller Entwicklungsstand
- **Phase:** Implementierung der Infrastructure & Persistenz.
- **Status:** Lokale SQLite-Datenbank, ORM-Mappers und Repositories wurden erfolgreich gemäß Clean Architecture implementiert. Die Domain-Layer Isolation wurde beibehalten.

## Implementierte Features
- [x] **Clean Architecture Grundstruktur** etabliert.
- [x] **Domain Layer:** Models (`Source`, `Article`, `Claim`, `Evidence`), Enums (`ClaimType`, `ClaimStatus`).
- [x] **Application Layer:** DTOs, Exceptions, Repository-Interfaces, Use Cases.
- [x] **Infrastructure Layer:** 
  - SQLite Datenbank via SQLAlchemy
  - ORM Datenmodelle und Mapping Pattern (Domain ↔ ORM)
  - Vollständige Implementierung der Repository-Interfaces (z.B. `SqliteSourceRepository`)
  - Composition Root / Dependency Container (`InfrastructureContainer`)
- [x] **Dokumentation:** `ARCHITECTURE.md` und `PROJECT_MANIFEST.md` aktualisiert.
- [x] **Ingestion Layer:**
  - RSS-Unterstützung (`RssFeedReader`, `RssArticleParser`)
  - Basis Web-Import (`WebArticleFetcher`)
  - Daten-Bereinigung (`ArticleNormalizer`)
  - Strikte Trennung durch `IngestionPipeline` (Aufruf der Application Use Cases, kein direkter DB-Zugriff)
  - Custom Error Handling (`IngestionException`) und Security Constraints (Timeouts, Downloadgrößen).
  - [x] **Dokumentation:** `ARCHITECTURE.md` und `PROJECT_MANIFEST.md` aktualisiert.

## Offene Aufgaben
- [ ] **Presentation Layer:** Aufbau eines lokalen Interfaces (CLI oder Web-UI).
- [ ] **Application Layer Erweitung:** Logik für die Verknüpfung von `Article` und `Claim` ergänzen (bisher asynchron durch M-to-N Persistenzstruktur vorbereitet).
</document_content>
</document>
<document index="30">
<source>e:\Neuer Workspace\peis\peis\README.md</source>
<document_content>
# peis
Personal Epistemic Information System

</document_content>
</document>
</documents>
</documents>
</document_content>
</document>
<document index="15">
<source>e:\Neuer Workspace\peis\peis\domain\entities.py</source>
<document_content>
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

</document_content>
</document>
<document index="16">
<source>e:\Neuer Workspace\peis\peis\domain\enums.py</source>
<document_content>
from enum import Enum

class ClaimType(Enum):
    FACTUAL = "FACTUAL"
    STATISTICAL = "STATISTICAL"
    CAUSAL = "CAUSAL"
    PREDICTION = "PREDICTION"
    OPINION = "OPINION"


class ClaimStatus(Enum):
    UNKNOWN = "UNKNOWN"
    SUPPORTED = "SUPPORTED"
    CONTESTED = "CONTESTED"
    REFUTED = "REFUTED"

</document_content>
</document>
<document index="17">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\di.py</source>
<document_content>
# infrastructure/di.py
from infrastructure.database.manager import DatabaseManager
from infrastructure.database.repositories import (
    SqliteSourceRepository, 
    SqliteArticleRepository, 
    SqliteClaimRepository, 
    SqliteEvidenceRepository
)

class InfrastructureContainer:
    """
    Composition Root für den Infrastructure Layer.
    Wird von der Main-Methode (z.B. UI/CLI) initialisiert.
    """
    def __init__(self, db_url: str = "sqlite:///peis.db"):
        self.db_manager = DatabaseManager(db_url)
        self.db_manager.initialize_database()
        
        # Singleton-Repositories initialisieren
        self.source_repository = SqliteSourceRepository(self.db_manager.SessionFactory)
        self.article_repository = SqliteArticleRepository(self.db_manager.SessionFactory)
        self.claim_repository = SqliteClaimRepository(self.db_manager.SessionFactory)
        self.evidence_repository = SqliteEvidenceRepository(self.db_manager.SessionFactory)
</document_content>
</document>
<document index="18">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\manager.py</source>
<document_content>
# infrastructure/database/manager.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from infrastructure.database.models import Base

class DatabaseManager:
    def __init__(self, db_url: str = "sqlite:///peis.db"):
        self.engine = create_engine(db_url, connect_args={"check_same_thread": False})
        self.SessionFactory = sessionmaker(bind=self.engine, autocommit=False, autoflush=False)
        
    def initialize_database(self):
        """Erstellt alle Tabellen (Migration Vorbereitung)."""
        Base.metadata.create_all(self.engine)
</document_content>
</document>
<document index="19">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\mappers.py</source>
<document_content>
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
</document_content>
</document>
<document index="20">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\models.py</source>
<document_content>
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
</document_content>
</document>
<document index="21">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\repositories.py</source>
<document_content>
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
</document_content>
</document>
<document index="22">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\exceptions.py</source>
<document_content>
# infrastructure/ingestion/exceptions.py
class IngestionException(Exception):
    """Basis-Exception für alle Fehler während des Ingestion-Prozesses."""
    pass

class SourceUnreachableException(IngestionException):
    """Wird geworfen, wenn eine Quelle (URL, Feed) nicht erreichbar ist (z.B. Timeout)."""
    pass

class InvalidFormatException(IngestionException):
    """Wird geworfen, wenn das Format der Quelle (z.B. ungültiges XML/HTML) nicht geparst werden kann."""
    pass

class SecurityException(IngestionException):
    """Wird geworfen, wenn Sicherheitsrichtlinien (z.B. max. Dateigröße) verletzt werden."""
    pass
</document_content>
</document>
<document index="23">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\interfaces.py</source>
<document_content>
# infrastructure/ingestion/interfaces.py
from abc import ABC, abstractmethod
from typing import List
from uuid import UUID
from application.dtos import ArticleDTO

class ArticleSourceReader(ABC):
    @abstractmethod
    def fetch(self, url: str) -> str:
        """Ruft Rohdaten (XML, HTML, etc.) von einer Quelle ab."""
        pass

class ArticleParser(ABC):
    @abstractmethod
    def parse(self, raw_data: str, source_id: UUID) -> List[ArticleDTO]:
        """Konvertiert Rohdaten in standardisierte DTOs."""
        pass
</document_content>
</document>
<document index="24">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\normalizer.py</source>
<document_content>
# infrastructure/ingestion/normalizer.py
import re
from application.dtos import ArticleDTO

class ArticleNormalizer:
    @staticmethod
    def normalize(dto: ArticleDTO) -> ArticleDTO:
        """
        Bereinigt Rohdaten:
        - Whitespaces und Zeilenumbrüche reduzieren
        - Titel trimmen
        - HTML-Artefakte entfernen (falls durchgerutscht)
        """
        # Titel normalisieren
        if dto.title:
            dto.title = re.sub(r'\s+', ' ', dto.title).strip()
        else:
            dto.title = "Unbekannter Titel"

        # Content normalisieren
        if dto.content:
            dto.content = re.sub(r'\s+', ' ', dto.content).strip()
            
        return dto
</document_content>
</document>
<document index="25">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\pipeline.py</source>
<document_content>
# infrastructure/ingestion/pipeline.py
from typing import List
from uuid import UUID
from infrastructure.ingestion.interfaces import ArticleSourceReader, ArticleParser
from infrastructure.ingestion.normalizer import ArticleNormalizer
from application.usecases.create_article import CreateArticleUseCase
from application.dtos import ArticleDTO

class IngestionPipeline:
    def __init__(self, reader: ArticleSourceReader, parser: ArticleParser, create_article_use_case: CreateArticleUseCase):
        self.reader = reader
        self.parser = parser
        self.use_case = create_article_use_case

    def run(self, url: str, source_id: UUID) -> List[UUID]:
        """
        Führt die Ingestion-Pipeline aus.
        Gibt eine Liste der generierten Article IDs zurück.
        """
        # 1. Source Reading
        raw_data = self.reader.fetch(url)
        
        # 2. Parsing
        dtos = self.parser.parse(raw_data, source_id)
        
        saved_article_ids = []
        for dto in dtos:
            # 3. Normalization
            normalized_dto = ArticleNormalizer.normalize(dto)
            
            # 4. Application Use Case (Kein direkter DB-Zugriff!)
            article = self.use_case.execute(normalized_dto)
            saved_article_ids.append(article.id)
            
        return saved_article_ids
</document_content>
</document>
<document index="26">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\rss.py</source>
<document_content>
# infrastructure/ingestion/rss.py
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import List
from uuid import UUID

from application.dtos import ArticleDTO
from infrastructure.ingestion.interfaces import ArticleSourceReader, ArticleParser
from infrastructure.ingestion.exceptions import SourceUnreachableException, InvalidFormatException, SecurityException

class RssFeedReader(ArticleSourceReader):
    def __init__(self, timeout: int = 10, max_size_bytes: int = 5 * 1024 * 1024): # 5 MB Limit
        self.timeout = timeout
        self.max_size_bytes = max_size_bytes

    def fetch(self, url: str) -> str:
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'PEIS-Ingestion/1.0'})
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                content = b""
                while True:
                    chunk = response.read(8192)
                    if not chunk:
                        break
                    content += chunk
                    if len(content) > self.max_size_bytes:
                        raise SecurityException(f"Download überschreitet das Limit von {self.max_size_bytes} Bytes.")
                return content.decode('utf-8')
        except urllib.error.URLError as e:
            raise SourceUnreachableException(f"RSS Feed nicht erreichbar: {str(e)}")

class RssArticleParser(ArticleParser):
    def parse(self, raw_data: str, source_id: UUID) -> List[ArticleDTO]:
        articles = []
        try:
            root = ET.fromstring(raw_data)
            for item in root.findall('.//item'):
                title = item.find('title').text if item.find('title') is not None else ""
                content = item.find('description').text if item.find('description') is not None else ""
                
                # Datum parsen (Fallback auf jetzt)
                pub_date_str = item.find('pubDate').text if item.find('pubDate') is not None else None
                pub_date = datetime.now()
                # Anmerkung: Ein robusterer Parser würde verschiedene Datumsformate prüfen.
                
                articles.append(ArticleDTO(
                    title=title,
                    content=content,
                    publicationDate=pub_date,
                    sourceId=source_id
                ))
            return articles
        except ET.ParseError as e:
            raise InvalidFormatException(f"Ungültiges RSS/XML Format: {str(e)}")
</document_content>
</document>
<document index="27">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\test_ingestion.py</source>
<document_content>

</document_content>
</document>
<document index="28">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\web.py</source>
<document_content>
# infrastructure/ingestion/web.py
import urllib.request
import urllib.error
import re
from datetime import datetime
from typing import List
from uuid import UUID

from application.dtos import ArticleDTO
from infrastructure.ingestion.interfaces import ArticleSourceReader, ArticleParser
from infrastructure.ingestion.exceptions import SourceUnreachableException, SecurityException

class WebArticleFetcher(ArticleSourceReader):
    def __init__(self, timeout: int = 15, max_size_bytes: int = 10 * 1024 * 1024):
        self.timeout = timeout
        self.max_size_bytes = max_size_bytes

    def fetch(self, url: str) -> str:
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'PEIS-Ingestion/1.0'})
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                content = b""
                while True:
                    chunk = response.read(8192)
                    if not chunk:
                        break
                    content += chunk
                    if len(content) > self.max_size_bytes:
                        raise SecurityException("Webseite überschreitet die maximal erlaubte Größe.")
                
                html = content.decode('utf-8', errors='ignore')
                return self._extract_main_content(html)
        except urllib.error.URLError as e:
            raise SourceUnreachableException(f"Webseite nicht erreichbar: {str(e)}")

    def _extract_main_content(self, html: str) -> str:
        """
        Extrahierung des Hauptinhalts. 
        Entfernt Scripts, Styles und HTML-Tags.
        """
        # Suche Body
        body_match = re.search(r'<body[^>]*>(.*?)</body>', html, re.IGNORECASE | re.DOTALL)
        if not body_match:
            return ""
        
        body_text = body_match.group(1)
        # Entferne Scripts und Styles
        body_text = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', body_text, flags=re.IGNORECASE | re.DOTALL)
        # Entferne restliche HTML Tags
        clean_text = re.sub(r'<[^>]+>', ' ', body_text)
        return clean_text

class WebArticleParser(ArticleParser):
    def parse(self, raw_data: str, source_id: UUID) -> List[ArticleDTO]:
        """
        Für Webseiten nehmen wir den bereinigten Text als Content.
        Der Titel müsste idealerweise im Fetcher extrahiert werden, hier verwenden wir einen Platzhalter,
        da Web-Crawling sehr spezifisch pro Seite ist.
        """
        return [ArticleDTO(
            title="Extrahierter Web-Artikel",
            content=raw_data,
            publicationDate=datetime.now(),
            sourceId=source_id
        )]
</document_content>
</document>
<document index="29">
<source>e:\Neuer Workspace\peis\peis\infrastructure\search.py\embeddings.py</source>
<document_content>
from typing import List
from application.search.interfaces import EmbeddingGenerator
import hashlib
import math

class LocalEmbeddingGenerator(EmbeddingGenerator):
    """
    Lokaler Embedding Generator.
    Versucht sentence-transformers zu nutzen, bietet aber einen robusten 
    Fallback, um Cloud-Abhängigkeiten oder fehlende Bibliotheken in Tests zu vermeiden.
    """
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self._model = None
        self._try_load_model()

    def _try_load_model(self):
        try:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self.model_name)
        except (ImportError, Exception):
            self._model = None

    def generate(self, text: str) -> List[float]:
        if not text:
            return [0.0] * 384
        
        if self._model is not None:
            embedding = self._model.encode(text)
            return embedding.tolist()
        
        # Deterministischer Fallback (384-dimensional)
        dim = 384
        vec = [0.0] * dim
        words = text.lower().split()
        for word in words:
            h = int(hashlib.sha256(word.encode('utf-8')).hexdigest(), 16)
            for i in range(dim):
                vec[i] += math.sin(h + i)
        
        norm = math.sqrt(sum(v * v for v in vec))
        if norm > 0:
            vec = [v / norm for v in vec]
        return vec
</document_content>
</document>
<document index="30">
<source>e:\Neuer Workspace\peis\peis\infrastructure\search.py\repositories.py</source>
<document_content>
from typing import List, Optional, Tuple
from uuid import UUID
from datetime import datetime
from sqlalchemy.orm import sessionmaker
from sqlalchemy import Column, String, Text
import json
import math

from application.search.interfaces import ArticleSearchRepository, VectorRepository
from domain.entities import Article
from infrastructure.database.models import ArticleModel, Base
from infrastructure.database.mappers import ArticleMapper

class EmbeddingModel(Base):
    __tablename__ = 'embeddings'
    entity_id = Column(String(36), primary_key=True)
    vector_json = Column(Text, nullable=False)

class SqliteArticleSearchRepository(ArticleSearchRepository):
    def __init__(self, session_factory: sessionmaker):
        self.session_factory = session_factory

    def searchByText(self, query: str) -> List[Article]:
        with self.session_factory() as session:
            search_term = f"%{query}%"
            models = session.query(ArticleModel).filter(
                (ArticleModel.title.ilike(search_term)) | 
                (ArticleModel.content.ilike(search_term))
            ).all()
            return [ArticleMapper.to_domain(m) for m in models]

    def searchByTopic(self, topic: str) -> List[Article]:
        return self.searchByText(topic)

    def searchByDateRange(self, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> List[Article]:
        with self.session_factory() as session:
            query = session.query(ArticleModel)
            if start_date:
                query = query.filter(ArticleModel.publicationDate >= start_date)
            if end_date:
                query = query.filter(ArticleModel.publicationDate <= end_date)
            models = query.all()
            return [ArticleMapper.to_domain(m) for m in models]

    def getById(self, id: UUID) -> Optional[Article]:
        with self.session_factory() as session:
            model = session.query(ArticleModel).filter_by(id=str(id)).first()
            return ArticleMapper.to_domain(model)

class SqliteVectorRepository(VectorRepository):
    def __init__(self, session_factory: sessionmaker):
        self.session_factory = session_factory

    def saveEmbedding(self, entity_id: UUID, embedding: List[float]) -> None:
        with self.session_factory() as session:
            existing = session.query(EmbeddingModel).filter_by(entity_id=str(entity_id)).first()
            vec_json = json.dumps(embedding)
            if existing:
                existing.vector_json = vec_json
            else:
                model = EmbeddingModel(entity_id=str(entity_id), vector_json=vec_json)
                session.add(model)
            session.commit()

    def similaritySearch(self, embedding: List[float], limit: int = 5) -> List[Tuple[UUID, float]]:
        with self.session_factory() as session:
            records = session.query(EmbeddingModel).all()
            scores = []
            for record in records:
                stored_vec = json.loads(record.vector_json)
                score = self._cosine_similarity(embedding, stored_vec)
                scores.append((UUID(record.entity_id), score))
            
            scores.sort(key=lambda x: x[1], reverse=True)
            return scores[:limit]

    def _cosine_similarity(self, v1: List[float], v2: List[float]) -> float:
        if not v1 or not v2 or len(v1) != len(v2):
            return 0.0
        dot = sum(a * b for a, b in zip(v1, v2))
        norm1 = math.sqrt(sum(a * a for a in v1))
        norm2 = math.sqrt(sum(b * b for b in v2))
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)
</document_content>
</document>
<document index="31">
<source>e:\Neuer Workspace\peis\peis\LICENSE</source>
<document_content>
Creative Commons Legal Code

CC0 1.0 Universal

    CREATIVE COMMONS CORPORATION IS NOT A LAW FIRM AND DOES NOT PROVIDE
    LEGAL SERVICES. DISTRIBUTION OF THIS DOCUMENT DOES NOT CREATE AN
    ATTORNEY-CLIENT RELATIONSHIP. CREATIVE COMMONS PROVIDES THIS
    INFORMATION ON AN "AS-IS" BASIS. CREATIVE COMMONS MAKES NO WARRANTIES
    REGARDING THE USE OF THIS DOCUMENT OR THE INFORMATION OR WORKS
    PROVIDED HEREUNDER, AND DISCLAIMS LIABILITY FOR DAMAGES RESULTING FROM
    THE USE OF THIS DOCUMENT OR THE INFORMATION OR WORKS PROVIDED
    HEREUNDER.

Statement of Purpose

The laws of most jurisdictions throughout the world automatically confer
exclusive Copyright and Related Rights (defined below) upon the creator
and subsequent owner(s) (each and all, an "owner") of an original work of
authorship and/or a database (each, a "Work").

Certain owners wish to permanently relinquish those rights to a Work for
the purpose of contributing to a commons of creative, cultural and
scientific works ("Commons") that the public can reliably and without fear
of later claims of infringement build upon, modify, incorporate in other
works, reuse and redistribute as freely as possible in any form whatsoever
and for any purposes, including without limitation commercial purposes.
These owners may contribute to the Commons to promote the ideal of a free
culture and the further production of creative, cultural and scientific
works, or to gain reputation or greater distribution for their Work in
part through the use and efforts of others.

For these and/or other purposes and motivations, and without any
expectation of additional consideration or compensation, the person
associating CC0 with a Work (the "Affirmer"), to the extent that he or she
is an owner of Copyright and Related Rights in the Work, voluntarily
elects to apply CC0 to the Work and publicly distribute the Work under its
terms, with knowledge of his or her Copyright and Related Rights in the
Work and the meaning and intended legal effect of CC0 on those rights.

1. Copyright and Related Rights. A Work made available under CC0 may be
protected by copyright and related or neighboring rights ("Copyright and
Related Rights"). Copyright and Related Rights include, but are not
limited to, the following:

  i. the right to reproduce, adapt, distribute, perform, display,
     communicate, and translate a Work;
 ii. moral rights retained by the original author(s) and/or performer(s);
iii. publicity and privacy rights pertaining to a person's image or
     likeness depicted in a Work;
 iv. rights protecting against unfair competition in regards to a Work,
     subject to the limitations in paragraph 4(a), below;
  v. rights protecting the extraction, dissemination, use and reuse of data
     in a Work;
 vi. database rights (such as those arising under Directive 96/9/EC of the
     European Parliament and of the Council of 11 March 1996 on the legal
     protection of databases, and under any national implementation
     thereof, including any amended or successor version of such
     directive); and
vii. other similar, equivalent or corresponding rights throughout the
     world based on applicable law or treaty, and any national
     implementations thereof.

2. Waiver. To the greatest extent permitted by, but not in contravention
of, applicable law, Affirmer hereby overtly, fully, permanently,
irrevocably and unconditionally waives, abandons, and surrenders all of
Affirmer's Copyright and Related Rights and associated claims and causes
of action, whether now known or unknown (including existing as well as
future claims and causes of action), in the Work (i) in all territories
worldwide, (ii) for the maximum duration provided by applicable law or
treaty (including future time extensions), (iii) in any current or future
medium and for any number of copies, and (iv) for any purpose whatsoever,
including without limitation commercial, advertising or promotional
purposes (the "Waiver"). Affirmer makes the Waiver for the benefit of each
member of the public at large and to the detriment of Affirmer's heirs and
successors, fully intending that such Waiver shall not be subject to
revocation, rescission, cancellation, termination, or any other legal or
equitable action to disrupt the quiet enjoyment of the Work by the public
as contemplated by Affirmer's express Statement of Purpose.

3. Public License Fallback. Should any part of the Waiver for any reason
be judged legally invalid or ineffective under applicable law, then the
Waiver shall be preserved to the maximum extent permitted taking into
account Affirmer's express Statement of Purpose. In addition, to the
extent the Waiver is so judged Affirmer hereby grants to each affected
person a royalty-free, non transferable, non sublicensable, non exclusive,
irrevocable and unconditional license to exercise Affirmer's Copyright and
Related Rights in the Work (i) in all territories worldwide, (ii) for the
maximum duration provided by applicable law or treaty (including future
time extensions), (iii) in any current or future medium and for any number
of copies, and (iv) for any purpose whatsoever, including without
limitation commercial, advertising or promotional purposes (the
"License"). The License shall be deemed effective as of the date CC0 was
applied by Affirmer to the Work. Should any part of the License for any
reason be judged legally invalid or ineffective under applicable law, such
partial invalidity or ineffectiveness shall not invalidate the remainder
of the License, and in such case Affirmer hereby affirms that he or she
will not (i) exercise any of his or her remaining Copyright and Related
Rights in the Work or (ii) assert any associated claims and causes of
action with respect to the Work, in either case contrary to Affirmer's
express Statement of Purpose.

4. Limitations and Disclaimers.

 a. No trademark or patent rights held by Affirmer are waived, abandoned,
    surrendered, licensed or otherwise affected by this document.
 b. Affirmer offers the Work as-is and makes no representations or
    warranties of any kind concerning the Work, express, implied,
    statutory or otherwise, including without limitation warranties of
    title, merchantability, fitness for a particular purpose, non
    infringement, or the absence of latent or other defects, accuracy, or
    the present or absence of errors, whether or not discoverable, all to
    the greatest extent permissible under applicable law.
 c. Affirmer disclaims responsibility for clearing rights of other persons
    that may apply to the Work or any use thereof, including without
    limitation any person's Copyright and Related Rights in the Work.
    Further, Affirmer disclaims responsibility for obtaining any necessary
    consents, permissions or other rights required for any use of the
    Work.
 d. Affirmer understands and acknowledges that Creative Commons is not a
    party to this document and has no duty or obligation with respect to
    this CC0 or use of the Work.

</document_content>
</document>
<document index="32">
<source>e:\Neuer Workspace\peis\peis\PROJECT_MANIFEST.md</source>
<document_content>
# Projekt-Manifest: Personal Epistemic Information System (PEIS)

## Projektziel
Entwicklung eines lokalen Informationsmanagementsystems zur Verbesserung persönlicher Informationsqualität. Das System sammelt Informationen, strukturiert sie und stellt Beziehungen zwischen Quellen (`Source`), Behauptungen (`Claim`) und Evidenz (`Evidence`) her, um den Benutzer bei der rationalen Informationsverarbeitung zu unterstützen. Das System bewertet keine Wahrheiten, sondern fokussiert sich auf die nachvollziehbare Strukturierung.

## Aktueller Entwicklungsstand
- **Phase:** Implementierung des Application Layers.
- **Status:** Die grundlegenden Use Cases, DTOs und Repository-Interfaces wurden etabliert und validiert.

## Implementierte Features
- [x] **Clean Architecture Grundstruktur** etabliert.
- [x] **Domain Layer:** Models (`Source`, `Article`, `Claim`, `Evidence`), Enums (`ClaimType`, `ClaimStatus`).
- [x] **Application Layer:** 
  - DTOs (`SourceDTO`, `ArticleDTO`, `ClaimDTO`, `EvidenceDTO`)
  - Exceptions (`InvalidInputException`, `EntityNotFoundException`)
  - Repository-Interfaces (`SourceRepository`, `ArticleRepository`, `ClaimRepository`, `EvidenceRepository`)
  - Use Cases (`CreateSourceUseCase`, `CreateArticleUseCase`, `CreateClaimUseCase`, `AddEvidenceUseCase`)
- [x] **Dokumentation:** `ARCHITECTURE.md` und `PROJECT_MANIFEST.md` aktualisiert.

## Offene Aufgaben
- [ ] **Infrastructure Layer:** Aufbau der lokalen Datenbank (z.B. SQLite) und Implementierung der Repositories inkl. Mapping-Logik von DB-Models zu Domain-Entities.
- [ ] **Presentation Layer:** Aufbau eines lokalen Interfaces (CLI oder Web-UI).
Markdown:
## Aktueller Entwicklungsstand
- **Phase:** Implementierung der Infrastructure & Persistenz.
- **Status:** Lokale SQLite-Datenbank, ORM-Mappers und Repositories wurden erfolgreich gemäß Clean Architecture implementiert. Die Domain-Layer Isolation wurde beibehalten.

## Implementierte Features
- [x] **Clean Architecture Grundstruktur** etabliert.
- [x] **Domain Layer:** Models (`Source`, `Article`, `Claim`, `Evidence`), Enums (`ClaimType`, `ClaimStatus`).
- [x] **Application Layer:** DTOs, Exceptions, Repository-Interfaces, Use Cases.
- [x] **Infrastructure Layer:** 
  - SQLite Datenbank via SQLAlchemy
  - ORM Datenmodelle und Mapping Pattern (Domain ↔ ORM)
  - Vollständige Implementierung der Repository-Interfaces (z.B. `SqliteSourceRepository`)
  - Composition Root / Dependency Container (`InfrastructureContainer`)
- [x] **Dokumentation:** `ARCHITECTURE.md` und `PROJECT_MANIFEST.md` aktualisiert.
- [x] **Ingestion Layer:**
  - RSS-Unterstützung (`RssFeedReader`, `RssArticleParser`)
  - Basis Web-Import (`WebArticleFetcher`)
  - Daten-Bereinigung (`ArticleNormalizer`)
  - Strikte Trennung durch `IngestionPipeline` (Aufruf der Application Use Cases, kein direkter DB-Zugriff)
  - Custom Error Handling (`IngestionException`) und Security Constraints (Timeouts, Downloadgrößen).
  - [x] **Dokumentation:** `ARCHITECTURE.md` und `PROJECT_MANIFEST.md` aktualisiert.

## Offene Aufgaben
- [ ] **Presentation Layer:** Aufbau eines lokalen Interfaces (CLI oder Web-UI).
- [ ] **Application Layer Erweitung:** Logik für die Verknüpfung von `Article` und `Claim` ergänzen (bisher asynchron durch M-to-N Persistenzstruktur vorbereitet).
</document_content>
</document>
<document index="33">
<source>e:\Neuer Workspace\peis\peis\README.md</source>
<document_content>
# peis
Personal Epistemic Information System

</document_content>
</document>
</documents>
</documents>
</document_content>
</document>
<document index="20">
<source>e:\Neuer Workspace\peis\peis\domain\entities.py</source>
<document_content>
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

</document_content>
</document>
<document index="21">
<source>e:\Neuer Workspace\peis\peis\domain\enums.py</source>
<document_content>
from enum import Enum

class ClaimType(Enum):
    FACTUAL = "FACTUAL"
    STATISTICAL = "STATISTICAL"
    CAUSAL = "CAUSAL"
    PREDICTION = "PREDICTION"
    OPINION = "OPINION"


class ClaimStatus(Enum):
    UNKNOWN = "UNKNOWN"
    SUPPORTED = "SUPPORTED"
    CONTESTED = "CONTESTED"
    REFUTED = "REFUTED"

</document_content>
</document>
<document index="22">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ai\ollama_provider.py</source>
<document_content>
import requests
from application.analysis.interfaces import LanguageModelProvider
from application.analysis.exceptions import AIAnalysisException

class OllamaLanguageModelProvider(LanguageModelProvider):
    def __init__(self, base_url: str = "http://localhost:11434", model_name: str = "llama3"):
        self.base_url = base_url
        self.model_name = model_name

    def generate(self, prompt: str) -> str:
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False
        }
        try:
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            result = response.json()
            return result.get("response", "")
        except requests.RequestException as e:
            raise AIAnalysisException(f"Verbindungsfehler zum Ollama Provider unter {self.base_url}: {e}")

    def analyze(self, text: str) -> str:
        return self.generate(text)
</document_content>
</document>
<document index="23">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\di.py</source>
<document_content>
# infrastructure/di.py
from infrastructure.database.manager import DatabaseManager
from infrastructure.database.repositories import (
    SqliteSourceRepository, 
    SqliteArticleRepository, 
    SqliteClaimRepository, 
    SqliteEvidenceRepository
)

class InfrastructureContainer:
    """
    Composition Root für den Infrastructure Layer.
    Wird von der Main-Methode (z.B. UI/CLI) initialisiert.
    """
    def __init__(self, db_url: str = "sqlite:///peis.db"):
        self.db_manager = DatabaseManager(db_url)
        self.db_manager.initialize_database()
        
        # Singleton-Repositories initialisieren
        self.source_repository = SqliteSourceRepository(self.db_manager.SessionFactory)
        self.article_repository = SqliteArticleRepository(self.db_manager.SessionFactory)
        self.claim_repository = SqliteClaimRepository(self.db_manager.SessionFactory)
        self.evidence_repository = SqliteEvidenceRepository(self.db_manager.SessionFactory)
</document_content>
</document>
<document index="24">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\manager.py</source>
<document_content>
# infrastructure/database/manager.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from infrastructure.database.models import Base

class DatabaseManager:
    def __init__(self, db_url: str = "sqlite:///peis.db"):
        self.engine = create_engine(db_url, connect_args={"check_same_thread": False})
        self.SessionFactory = sessionmaker(bind=self.engine, autocommit=False, autoflush=False)
        
    def initialize_database(self):
        """Erstellt alle Tabellen (Migration Vorbereitung)."""
        Base.metadata.create_all(self.engine)
</document_content>
</document>
<document index="25">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\mappers.py</source>
<document_content>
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
</document_content>
</document>
<document index="26">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\models.py</source>
<document_content>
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
</document_content>
</document>
<document index="27">
<source>e:\Neuer Workspace\peis\peis\infrastructure\database\repositories.py</source>
<document_content>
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
</document_content>
</document>
<document index="28">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\exceptions.py</source>
<document_content>
# infrastructure/ingestion/exceptions.py
class IngestionException(Exception):
    """Basis-Exception für alle Fehler während des Ingestion-Prozesses."""
    pass

class SourceUnreachableException(IngestionException):
    """Wird geworfen, wenn eine Quelle (URL, Feed) nicht erreichbar ist (z.B. Timeout)."""
    pass

class InvalidFormatException(IngestionException):
    """Wird geworfen, wenn das Format der Quelle (z.B. ungültiges XML/HTML) nicht geparst werden kann."""
    pass

class SecurityException(IngestionException):
    """Wird geworfen, wenn Sicherheitsrichtlinien (z.B. max. Dateigröße) verletzt werden."""
    pass
</document_content>
</document>
<document index="29">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\interfaces.py</source>
<document_content>
# infrastructure/ingestion/interfaces.py
from abc import ABC, abstractmethod
from typing import List
from uuid import UUID
from application.dtos import ArticleDTO

class ArticleSourceReader(ABC):
    @abstractmethod
    def fetch(self, url: str) -> str:
        """Ruft Rohdaten (XML, HTML, etc.) von einer Quelle ab."""
        pass

class ArticleParser(ABC):
    @abstractmethod
    def parse(self, raw_data: str, source_id: UUID) -> List[ArticleDTO]:
        """Konvertiert Rohdaten in standardisierte DTOs."""
        pass
</document_content>
</document>
<document index="30">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\normalizer.py</source>
<document_content>
# infrastructure/ingestion/normalizer.py
import re
from application.dtos import ArticleDTO

class ArticleNormalizer:
    @staticmethod
    def normalize(dto: ArticleDTO) -> ArticleDTO:
        """
        Bereinigt Rohdaten:
        - Whitespaces und Zeilenumbrüche reduzieren
        - Titel trimmen
        - HTML-Artefakte entfernen (falls durchgerutscht)
        """
        # Titel normalisieren
        if dto.title:
            dto.title = re.sub(r'\s+', ' ', dto.title).strip()
        else:
            dto.title = "Unbekannter Titel"

        # Content normalisieren
        if dto.content:
            dto.content = re.sub(r'\s+', ' ', dto.content).strip()
            
        return dto
</document_content>
</document>
<document index="31">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\pipeline.py</source>
<document_content>
# infrastructure/ingestion/pipeline.py
from typing import List
from uuid import UUID
from infrastructure.ingestion.interfaces import ArticleSourceReader, ArticleParser
from infrastructure.ingestion.normalizer import ArticleNormalizer
from application.usecases.create_article import CreateArticleUseCase
from application.dtos import ArticleDTO

class IngestionPipeline:
    def __init__(self, reader: ArticleSourceReader, parser: ArticleParser, create_article_use_case: CreateArticleUseCase):
        self.reader = reader
        self.parser = parser
        self.use_case = create_article_use_case

    def run(self, url: str, source_id: UUID) -> List[UUID]:
        """
        Führt die Ingestion-Pipeline aus.
        Gibt eine Liste der generierten Article IDs zurück.
        """
        # 1. Source Reading
        raw_data = self.reader.fetch(url)
        
        # 2. Parsing
        dtos = self.parser.parse(raw_data, source_id)
        
        saved_article_ids = []
        for dto in dtos:
            # 3. Normalization
            normalized_dto = ArticleNormalizer.normalize(dto)
            
            # 4. Application Use Case (Kein direkter DB-Zugriff!)
            article = self.use_case.execute(normalized_dto)
            saved_article_ids.append(article.id)
            
        return saved_article_ids
</document_content>
</document>
<document index="32">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\rss.py</source>
<document_content>
# infrastructure/ingestion/rss.py
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import List
from uuid import UUID

from application.dtos import ArticleDTO
from infrastructure.ingestion.interfaces import ArticleSourceReader, ArticleParser
from infrastructure.ingestion.exceptions import SourceUnreachableException, InvalidFormatException, SecurityException

class RssFeedReader(ArticleSourceReader):
    def __init__(self, timeout: int = 10, max_size_bytes: int = 5 * 1024 * 1024): # 5 MB Limit
        self.timeout = timeout
        self.max_size_bytes = max_size_bytes

    def fetch(self, url: str) -> str:
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'PEIS-Ingestion/1.0'})
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                content = b""
                while True:
                    chunk = response.read(8192)
                    if not chunk:
                        break
                    content += chunk
                    if len(content) > self.max_size_bytes:
                        raise SecurityException(f"Download überschreitet das Limit von {self.max_size_bytes} Bytes.")
                return content.decode('utf-8')
        except urllib.error.URLError as e:
            raise SourceUnreachableException(f"RSS Feed nicht erreichbar: {str(e)}")

class RssArticleParser(ArticleParser):
    def parse(self, raw_data: str, source_id: UUID) -> List[ArticleDTO]:
        articles = []
        try:
            root = ET.fromstring(raw_data)
            for item in root.findall('.//item'):
                title = item.find('title').text if item.find('title') is not None else ""
                content = item.find('description').text if item.find('description') is not None else ""
                
                # Datum parsen (Fallback auf jetzt)
                pub_date_str = item.find('pubDate').text if item.find('pubDate') is not None else None
                pub_date = datetime.now()
                # Anmerkung: Ein robusterer Parser würde verschiedene Datumsformate prüfen.
                
                articles.append(ArticleDTO(
                    title=title,
                    content=content,
                    publicationDate=pub_date,
                    sourceId=source_id
                ))
            return articles
        except ET.ParseError as e:
            raise InvalidFormatException(f"Ungültiges RSS/XML Format: {str(e)}")
</document_content>
</document>
<document index="33">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\test_ingestion.py</source>
<document_content>

</document_content>
</document>
<document index="34">
<source>e:\Neuer Workspace\peis\peis\infrastructure\ingestion\web.py</source>
<document_content>
# infrastructure/ingestion/web.py
import urllib.request
import urllib.error
import re
from datetime import datetime
from typing import List
from uuid import UUID

from application.dtos import ArticleDTO
from infrastructure.ingestion.interfaces import ArticleSourceReader, ArticleParser
from infrastructure.ingestion.exceptions import SourceUnreachableException, SecurityException

class WebArticleFetcher(ArticleSourceReader):
    def __init__(self, timeout: int = 15, max_size_bytes: int = 10 * 1024 * 1024):
        self.timeout = timeout
        self.max_size_bytes = max_size_bytes

    def fetch(self, url: str) -> str:
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'PEIS-Ingestion/1.0'})
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                content = b""
                while True:
                    chunk = response.read(8192)
                    if not chunk:
                        break
                    content += chunk
                    if len(content) > self.max_size_bytes:
                        raise SecurityException("Webseite überschreitet die maximal erlaubte Größe.")
                
                html = content.decode('utf-8', errors='ignore')
                return self._extract_main_content(html)
        except urllib.error.URLError as e:
            raise SourceUnreachableException(f"Webseite nicht erreichbar: {str(e)}")

    def _extract_main_content(self, html: str) -> str:
        """
        Extrahierung des Hauptinhalts. 
        Entfernt Scripts, Styles und HTML-Tags.
        """
        # Suche Body
        body_match = re.search(r'<body[^>]*>(.*?)</body>', html, re.IGNORECASE | re.DOTALL)
        if not body_match:
            return ""
        
        body_text = body_match.group(1)
        # Entferne Scripts und Styles
        body_text = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', body_text, flags=re.IGNORECASE | re.DOTALL)
        # Entferne restliche HTML Tags
        clean_text = re.sub(r'<[^>]+>', ' ', body_text)
        return clean_text

class WebArticleParser(ArticleParser):
    def parse(self, raw_data: str, source_id: UUID) -> List[ArticleDTO]:
        """
        Für Webseiten nehmen wir den bereinigten Text als Content.
        Der Titel müsste idealerweise im Fetcher extrahiert werden, hier verwenden wir einen Platzhalter,
        da Web-Crawling sehr spezifisch pro Seite ist.
        """
        return [ArticleDTO(
            title="Extrahierter Web-Artikel",
            content=raw_data,
            publicationDate=datetime.now(),
            sourceId=source_id
        )]
</document_content>
</document>
<document index="35">
<source>e:\Neuer Workspace\peis\peis\infrastructure\search.py\embeddings.py</source>
<document_content>
from typing import List
from application.search.interfaces import EmbeddingGenerator
import hashlib
import math

class LocalEmbeddingGenerator(EmbeddingGenerator):
    """
    Lokaler Embedding Generator.
    Versucht sentence-transformers zu nutzen, bietet aber einen robusten 
    Fallback, um Cloud-Abhängigkeiten oder fehlende Bibliotheken in Tests zu vermeiden.
    """
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self._model = None
        self._try_load_model()

    def _try_load_model(self):
        try:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self.model_name)
        except (ImportError, Exception):
            self._model = None

    def generate(self, text: str) -> List[float]:
        if not text:
            return [0.0] * 384
        
        if self._model is not None:
            embedding = self._model.encode(text)
            return embedding.tolist()
        
        # Deterministischer Fallback (384-dimensional)
        dim = 384
        vec = [0.0] * dim
        words = text.lower().split()
        for word in words:
            h = int(hashlib.sha256(word.encode('utf-8')).hexdigest(), 16)
            for i in range(dim):
                vec[i] += math.sin(h + i)
        
        norm = math.sqrt(sum(v * v for v in vec))
        if norm > 0:
            vec = [v / norm for v in vec]
        return vec
</document_content>
</document>
<document index="36">
<source>e:\Neuer Workspace\peis\peis\infrastructure\search.py\repositories.py</source>
<document_content>
from typing import List, Optional, Tuple
from uuid import UUID
from datetime import datetime
from sqlalchemy.orm import sessionmaker
from sqlalchemy import Column, String, Text
import json
import math

from application.search.interfaces import ArticleSearchRepository, VectorRepository
from domain.entities import Article
from infrastructure.database.models import ArticleModel, Base
from infrastructure.database.mappers import ArticleMapper

class EmbeddingModel(Base):
    __tablename__ = 'embeddings'
    entity_id = Column(String(36), primary_key=True)
    vector_json = Column(Text, nullable=False)

class SqliteArticleSearchRepository(ArticleSearchRepository):
    def __init__(self, session_factory: sessionmaker):
        self.session_factory = session_factory

    def searchByText(self, query: str) -> List[Article]:
        with self.session_factory() as session:
            search_term = f"%{query}%"
            models = session.query(ArticleModel).filter(
                (ArticleModel.title.ilike(search_term)) | 
                (ArticleModel.content.ilike(search_term))
            ).all()
            return [ArticleMapper.to_domain(m) for m in models]

    def searchByTopic(self, topic: str) -> List[Article]:
        return self.searchByText(topic)

    def searchByDateRange(self, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> List[Article]:
        with self.session_factory() as session:
            query = session.query(ArticleModel)
            if start_date:
                query = query.filter(ArticleModel.publicationDate >= start_date)
            if end_date:
                query = query.filter(ArticleModel.publicationDate <= end_date)
            models = query.all()
            return [ArticleMapper.to_domain(m) for m in models]

    def getById(self, id: UUID) -> Optional[Article]:
        with self.session_factory() as session:
            model = session.query(ArticleModel).filter_by(id=str(id)).first()
            return ArticleMapper.to_domain(model)

class SqliteVectorRepository(VectorRepository):
    def __init__(self, session_factory: sessionmaker):
        self.session_factory = session_factory

    def saveEmbedding(self, entity_id: UUID, embedding: List[float]) -> None:
        with self.session_factory() as session:
            existing = session.query(EmbeddingModel).filter_by(entity_id=str(entity_id)).first()
            vec_json = json.dumps(embedding)
            if existing:
                existing.vector_json = vec_json
            else:
                model = EmbeddingModel(entity_id=str(entity_id), vector_json=vec_json)
                session.add(model)
            session.commit()

    def similaritySearch(self, embedding: List[float], limit: int = 5) -> List[Tuple[UUID, float]]:
        with self.session_factory() as session:
            records = session.query(EmbeddingModel).all()
            scores = []
            for record in records:
                stored_vec = json.loads(record.vector_json)
                score = self._cosine_similarity(embedding, stored_vec)
                scores.append((UUID(record.entity_id), score))
            
            scores.sort(key=lambda x: x[1], reverse=True)
            return scores[:limit]

    def _cosine_similarity(self, v1: List[float], v2: List[float]) -> float:
        if not v1 or not v2 or len(v1) != len(v2):
            return 0.0
        dot = sum(a * b for a, b in zip(v1, v2))
        norm1 = math.sqrt(sum(a * a for a in v1))
        norm2 = math.sqrt(sum(b * b for b in v2))
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)
</document_content>
</document>
<document index="37">
<source>e:\Neuer Workspace\peis\peis\LICENSE</source>
<document_content>
Creative Commons Legal Code

CC0 1.0 Universal

    CREATIVE COMMONS CORPORATION IS NOT A LAW FIRM AND DOES NOT PROVIDE
    LEGAL SERVICES. DISTRIBUTION OF THIS DOCUMENT DOES NOT CREATE AN
    ATTORNEY-CLIENT RELATIONSHIP. CREATIVE COMMONS PROVIDES THIS
    INFORMATION ON AN "AS-IS" BASIS. CREATIVE COMMONS MAKES NO WARRANTIES
    REGARDING THE USE OF THIS DOCUMENT OR THE INFORMATION OR WORKS
    PROVIDED HEREUNDER, AND DISCLAIMS LIABILITY FOR DAMAGES RESULTING FROM
    THE USE OF THIS DOCUMENT OR THE INFORMATION OR WORKS PROVIDED
    HEREUNDER.

Statement of Purpose

The laws of most jurisdictions throughout the world automatically confer
exclusive Copyright and Related Rights (defined below) upon the creator
and subsequent owner(s) (each and all, an "owner") of an original work of
authorship and/or a database (each, a "Work").

Certain owners wish to permanently relinquish those rights to a Work for
the purpose of contributing to a commons of creative, cultural and
scientific works ("Commons") that the public can reliably and without fear
of later claims of infringement build upon, modify, incorporate in other
works, reuse and redistribute as freely as possible in any form whatsoever
and for any purposes, including without limitation commercial purposes.
These owners may contribute to the Commons to promote the ideal of a free
culture and the further production of creative, cultural and scientific
works, or to gain reputation or greater distribution for their Work in
part through the use and efforts of others.

For these and/or other purposes and motivations, and without any
expectation of additional consideration or compensation, the person
associating CC0 with a Work (the "Affirmer"), to the extent that he or she
is an owner of Copyright and Related Rights in the Work, voluntarily
elects to apply CC0 to the Work and publicly distribute the Work under its
terms, with knowledge of his or her Copyright and Related Rights in the
Work and the meaning and intended legal effect of CC0 on those rights.

1. Copyright and Related Rights. A Work made available under CC0 may be
protected by copyright and related or neighboring rights ("Copyright and
Related Rights"). Copyright and Related Rights include, but are not
limited to, the following:

  i. the right to reproduce, adapt, distribute, perform, display,
     communicate, and translate a Work;
 ii. moral rights retained by the original author(s) and/or performer(s);
iii. publicity and privacy rights pertaining to a person's image or
     likeness depicted in a Work;
 iv. rights protecting against unfair competition in regards to a Work,
     subject to the limitations in paragraph 4(a), below;
  v. rights protecting the extraction, dissemination, use and reuse of data
     in a Work;
 vi. database rights (such as those arising under Directive 96/9/EC of the
     European Parliament and of the Council of 11 March 1996 on the legal
     protection of databases, and under any national implementation
     thereof, including any amended or successor version of such
     directive); and
vii. other similar, equivalent or corresponding rights throughout the
     world based on applicable law or treaty, and any national
     implementations thereof.

2. Waiver. To the greatest extent permitted by, but not in contravention
of, applicable law, Affirmer hereby overtly, fully, permanently,
irrevocably and unconditionally waives, abandons, and surrenders all of
Affirmer's Copyright and Related Rights and associated claims and causes
of action, whether now known or unknown (including existing as well as
future claims and causes of action), in the Work (i) in all territories
worldwide, (ii) for the maximum duration provided by applicable law or
treaty (including future time extensions), (iii) in any current or future
medium and for any number of copies, and (iv) for any purpose whatsoever,
including without limitation commercial, advertising or promotional
purposes (the "Waiver"). Affirmer makes the Waiver for the benefit of each
member of the public at large and to the detriment of Affirmer's heirs and
successors, fully intending that such Waiver shall not be subject to
revocation, rescission, cancellation, termination, or any other legal or
equitable action to disrupt the quiet enjoyment of the Work by the public
as contemplated by Affirmer's express Statement of Purpose.

3. Public License Fallback. Should any part of the Waiver for any reason
be judged legally invalid or ineffective under applicable law, then the
Waiver shall be preserved to the maximum extent permitted taking into
account Affirmer's express Statement of Purpose. In addition, to the
extent the Waiver is so judged Affirmer hereby grants to each affected
person a royalty-free, non transferable, non sublicensable, non exclusive,
irrevocable and unconditional license to exercise Affirmer's Copyright and
Related Rights in the Work (i) in all territories worldwide, (ii) for the
maximum duration provided by applicable law or treaty (including future
time extensions), (iii) in any current or future medium and for any number
of copies, and (iv) for any purpose whatsoever, including without
limitation commercial, advertising or promotional purposes (the
"License"). The License shall be deemed effective as of the date CC0 was
applied by Affirmer to the Work. Should any part of the License for any
reason be judged legally invalid or ineffective under applicable law, such
partial invalidity or ineffectiveness shall not invalidate the remainder
of the License, and in such case Affirmer hereby affirms that he or she
will not (i) exercise any of his or her remaining Copyright and Related
Rights in the Work or (ii) assert any associated claims and causes of
action with respect to the Work, in either case contrary to Affirmer's
express Statement of Purpose.

4. Limitations and Disclaimers.

 a. No trademark or patent rights held by Affirmer are waived, abandoned,
    surrendered, licensed or otherwise affected by this document.
 b. Affirmer offers the Work as-is and makes no representations or
    warranties of any kind concerning the Work, express, implied,
    statutory or otherwise, including without limitation warranties of
    title, merchantability, fitness for a particular purpose, non
    infringement, or the absence of latent or other defects, accuracy, or
    the present or absence of errors, whether or not discoverable, all to
    the greatest extent permissible under applicable law.
 c. Affirmer disclaims responsibility for clearing rights of other persons
    that may apply to the Work or any use thereof, including without
    limitation any person's Copyright and Related Rights in the Work.
    Further, Affirmer disclaims responsibility for obtaining any necessary
    consents, permissions or other rights required for any use of the
    Work.
 d. Affirmer understands and acknowledges that Creative Commons is not a
    party to this document and has no duty or obligation with respect to
    this CC0 or use of the Work.

</document_content>
</document>
<document index="38">
<source>e:\Neuer Workspace\peis\peis\PROJECT_MANIFEST.md</source>
<document_content>
# Projekt-Manifest: Personal Epistemic Information System (PEIS)

## Projektziel
Entwicklung eines lokalen Informationsmanagementsystems zur Verbesserung persönlicher Informationsqualität. Das System sammelt Informationen, strukturiert sie und stellt Beziehungen zwischen Quellen (`Source`), Behauptungen (`Claim`) und Evidenz (`Evidence`) her, um den Benutzer bei der rationalen Informationsverarbeitung zu unterstützen. Das System bewertet keine Wahrheiten, sondern fokussiert sich auf die nachvollziehbare Strukturierung.

## Aktueller Entwicklungsstand
- **Phase:** Implementierung des Application Layers.
- **Status:** Die grundlegenden Use Cases, DTOs und Repository-Interfaces wurden etabliert und validiert.

## Implementierte Features
- [x] **Clean Architecture Grundstruktur** etabliert.
- [x] **Domain Layer:** Models (`Source`, `Article`, `Claim`, `Evidence`), Enums (`ClaimType`, `ClaimStatus`).
- [x] **Application Layer:** 
  - DTOs (`SourceDTO`, `ArticleDTO`, `ClaimDTO`, `EvidenceDTO`)
  - Exceptions (`InvalidInputException`, `EntityNotFoundException`)
  - Repository-Interfaces (`SourceRepository`, `ArticleRepository`, `ClaimRepository`, `EvidenceRepository`)
  - Use Cases (`CreateSourceUseCase`, `CreateArticleUseCase`, `CreateClaimUseCase`, `AddEvidenceUseCase`)
- [x] **Dokumentation:** `ARCHITECTURE.md` und `PROJECT_MANIFEST.md` aktualisiert.

## Offene Aufgaben
- [ ] **Infrastructure Layer:** Aufbau der lokalen Datenbank (z.B. SQLite) und Implementierung der Repositories inkl. Mapping-Logik von DB-Models zu Domain-Entities.
- [ ] **Presentation Layer:** Aufbau eines lokalen Interfaces (CLI oder Web-UI).
Markdown:
## Aktueller Entwicklungsstand
- **Phase:** Implementierung der Infrastructure & Persistenz.
- **Status:** Lokale SQLite-Datenbank, ORM-Mappers und Repositories wurden erfolgreich gemäß Clean Architecture implementiert. Die Domain-Layer Isolation wurde beibehalten.

## Implementierte Features
- [x] **Clean Architecture Grundstruktur** etabliert.
- [x] **Domain Layer:** Models (`Source`, `Article`, `Claim`, `Evidence`), Enums (`ClaimType`, `ClaimStatus`).
- [x] **Application Layer:** DTOs, Exceptions, Repository-Interfaces, Use Cases.
- [x] **Infrastructure Layer:** 
  - SQLite Datenbank via SQLAlchemy
  - ORM Datenmodelle und Mapping Pattern (Domain ↔ ORM)
  - Vollständige Implementierung der Repository-Interfaces (z.B. `SqliteSourceRepository`)
  - Composition Root / Dependency Container (`InfrastructureContainer`)
- [x] **Dokumentation:** `ARCHITECTURE.md` und `PROJECT_MANIFEST.md` aktualisiert.
- [x] **Ingestion Layer:**
  - RSS-Unterstützung (`RssFeedReader`, `RssArticleParser`)
  - Basis Web-Import (`WebArticleFetcher`)
  - Daten-Bereinigung (`ArticleNormalizer`)
  - Strikte Trennung durch `IngestionPipeline` (Aufruf der Application Use Cases, kein direkter DB-Zugriff)
  - Custom Error Handling (`IngestionException`) und Security Constraints (Timeouts, Downloadgrößen).
  - [x] **Dokumentation:** `ARCHITECTURE.md` und `PROJECT_MANIFEST.md` aktualisiert.

## Offene Aufgaben
- [ ] **Presentation Layer:** Aufbau eines lokalen Interfaces (CLI oder Web-UI).
- [ ] **Application Layer Erweitung:** Logik für die Verknüpfung von `Article` und `Claim` ergänzen (bisher asynchron durch M-to-N Persistenzstruktur vorbereitet).
</document_content>
</document>
<document index="39">
<source>e:\Neuer Workspace\peis\peis\README.md</source>
<document_content>
# peis
Personal Epistemic Information System

</document_content>
</document>
<document index="40">
<source>e:\Neuer Workspace\peis\peis\tests\test_ai_analysis.py</source>
<document_content>
import pytest
from unittest.mock import MagicMock
from uuid import uuid4
from datetime import datetime
from domain.entities import Article
from application.analysis.interfaces import LanguageModelProvider
from application.analysis.usecases import (
    SummarizeArticleUseCase,
    ExtractClaimsUseCase,
    ExtractArgumentsUseCase
)
from application.analysis.exceptions import AIAnalysisException

class MockProvider(LanguageModelProvider):
    def __init__(self, response_text: str):
        self.response_text = response_text

    def generate(self, prompt: str) -> str:
        return self.response_text

    def analyze(self, text: str) -> str:
        return self.response_text

def test_summarize_article_success():
    json_response = '{"short_summary": "Zusammenfassung", "main_points": ["Punkt 1"], "topics": ["Thema 1"]}'
    provider = MockProvider(json_response)
    use_case = SummarizeArticleUseCase(provider)
    article = Article(id=uuid4(), title="T", content="Content", publicationDate=datetime.now(), sourceId=uuid4())
    
    result = use_case.execute(article)
    assert result.short_summary == "Zusammenfassung"
    assert result.main_points == ["Punkt 1"]
    assert result.topics == ["Thema 1"]

def test_summarize_article_invalid_json():
    provider = MockProvider("Kein JSON Format")
    use_case = SummarizeArticleUseCase(provider)
    article = Article(id=uuid4(), title="T", content="Content", publicationDate=datetime.now(), sourceId=uuid4())
    
    with pytest.raises(AIAnalysisException):
        use_case.execute(article)

def test_extract_claims_success():
    json_response = '[{"statement": "Die Reform kostet Geld.", "claimType": "STATISTICAL"}]'
    provider = MockProvider(json_response)
    use_case = ExtractClaimsUseCase(provider)
    
    results = use_case.execute("Text")
    assert len(results) == 1
    assert results[0].statement == "Die Reform kostet Geld."
    assert results[0].claimType == "STATISTICAL"

def test_extract_arguments_success():
    json_response = '{"thesis": "These A", "justification": "Weil B", "counterargument": "Aber C"}'
    provider = MockProvider(json_response)
    use_case = ExtractArgumentsUseCase(provider)
    
    result = use_case.execute("Text")
    assert result.thesis == "These A"
    assert result.justification == "Weil B"
    assert result.counterargument == "Aber C"
</document_content>
</document>
</documents>
</documents>