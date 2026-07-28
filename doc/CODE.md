<documents>
<document index="1">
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
<document index="2">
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
<document index="3">
<source>e:\Neuer Workspace\peis\peis\doc\CODE.md</source>
<document_content>
<documents>
<document index="2">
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
<document index="3">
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
<document index="4">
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
<document index="5">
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
<document index="6">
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
<document index="7">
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
<document index="8">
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
<document index="9">
<source>e:\Neuer Workspace\peis\peis\peis\README.md</source>
<document_content>
# peis
Personal Epistemic Information System

</document_content>
</document>

</document_content>
</document>
<document index="4">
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
<document index="5">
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
<document index="6">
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
<document index="7">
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
<document index="8">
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
<document index="9">
<source>e:\Neuer Workspace\peis\peis\README.md</source>
<document_content>
# peis
Personal Epistemic Information System

</document_content>
</document>
</documents>
</documents>