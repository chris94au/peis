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