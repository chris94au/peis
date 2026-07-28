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