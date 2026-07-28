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