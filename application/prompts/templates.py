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