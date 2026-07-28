# infrastructure/ingestion/pipeline.py
from typing import List
from uuid import UUID
from infrastructure.ingestion.interfaces import ArticleSourceReader, ArticleParser
from infrastructure.ingestion.normalizer import ArticleNormalizer
from application.usecases.create_article import CreateArticleUseCase
from application.dtos import ArticleDTO

class IngestionPipeline:
    def __init__(self, reader: ArticleSourceReader, parser: ArticleParser, create_article_use_case: CreateArticleUseCase):
        self.reader = reader
        self.parser = parser
        self.use_case = create_article_use_case

    def run(self, url: str, source_id: UUID) -> List[UUID]:
        """
        Führt die Ingestion-Pipeline aus.
        Gibt eine Liste der generierten Article IDs zurück.
        """
        # 1. Source Reading
        raw_data = self.reader.fetch(url)
        
        # 2. Parsing
        dtos = self.parser.parse(raw_data, source_id)
        
        saved_article_ids = []
        for dto in dtos:
            # 3. Normalization
            normalized_dto = ArticleNormalizer.normalize(dto)
            
            # 4. Application Use Case (Kein direkter DB-Zugriff!)
            article = self.use_case.execute(normalized_dto)
            saved_article_ids.append(article.id)
            
        return saved_article_ids