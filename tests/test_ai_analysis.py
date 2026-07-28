import pytest
from unittest.mock import MagicMock
from uuid import uuid4
from datetime import datetime
from domain.entities import Article
from application.analysis.interfaces import LanguageModelProvider
from application.analysis.usecases import (
    SummarizeArticleUseCase,
    ExtractClaimsUseCase,
    ExtractArgumentsUseCase
)
from application.analysis.exceptions import AIAnalysisException

class MockProvider(LanguageModelProvider):
    def __init__(self, response_text: str):
        self.response_text = response_text

    def generate(self, prompt: str) -> str:
        return self.response_text

    def analyze(self, text: str) -> str:
        return self.response_text

def test_summarize_article_success():
    json_response = '{"short_summary": "Zusammenfassung", "main_points": ["Punkt 1"], "topics": ["Thema 1"]}'
    provider = MockProvider(json_response)
    use_case = SummarizeArticleUseCase(provider)
    article = Article(id=uuid4(), title="T", content="Content", publicationDate=datetime.now(), sourceId=uuid4())
    
    result = use_case.execute(article)
    assert result.short_summary == "Zusammenfassung"
    assert result.main_points == ["Punkt 1"]
    assert result.topics == ["Thema 1"]

def test_summarize_article_invalid_json():
    provider = MockProvider("Kein JSON Format")
    use_case = SummarizeArticleUseCase(provider)
    article = Article(id=uuid4(), title="T", content="Content", publicationDate=datetime.now(), sourceId=uuid4())
    
    with pytest.raises(AIAnalysisException):
        use_case.execute(article)

def test_extract_claims_success():
    json_response = '[{"statement": "Die Reform kostet Geld.", "claimType": "STATISTICAL"}]'
    provider = MockProvider(json_response)
    use_case = ExtractClaimsUseCase(provider)
    
    results = use_case.execute("Text")
    assert len(results) == 1
    assert results[0].statement == "Die Reform kostet Geld."
    assert results[0].claimType == "STATISTICAL"

def test_extract_arguments_success():
    json_response = '{"thesis": "These A", "justification": "Weil B", "counterargument": "Aber C"}'
    provider = MockProvider(json_response)
    use_case = ExtractArgumentsUseCase(provider)
    
    result = use_case.execute("Text")
    assert result.thesis == "These A"
    assert result.justification == "Weil B"
    assert result.counterargument == "Aber C"