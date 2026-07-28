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