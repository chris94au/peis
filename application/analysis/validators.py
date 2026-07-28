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