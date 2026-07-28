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