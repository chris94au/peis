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
