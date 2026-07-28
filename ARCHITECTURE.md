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
