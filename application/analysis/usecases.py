from domain.entities import Article
from application.analysis.interfaces import LanguageModelProvider
from application.analysis.dtos import SummaryDTO, ExtractedClaimDTO, ArgumentDTO
from application.analysis.validators import AIOutputValidator
from application.analysis.exceptions import AIAnalysisException
from application.prompts.templates import (
    SUMMARIZATION_PROMPT_TEMPLATE,
    CLAIM_EXTRACTION_PROMPT_TEMPLATE,
    ARGUMENT_ANALYSIS_PROMPT_TEMPLATE
)

class SummarizeArticleUseCase:
    def __init__(self, provider: LanguageModelProvider):
        self.provider = provider

    def execute(self, article: Article) -> SummaryDTO:
        prompt = SUMMARIZATION_PROMPT_TEMPLATE.format(content=article.content)
        try:
            raw_response = self.provider.generate(prompt)
            data = AIOutputValidator.validate_json(raw_response)
            AIOutputValidator.validate_summary(data)
            return SummaryDTO(
                short_summary=data["short_summary"],
                main_points=data["main_points"],
                topics=data["topics"]
            )
        except AIAnalysisException as e:
            raise e
        except Exception as e:
            raise AIAnalysisException(f"Fehler bei der Artikelzusammenfassung: {e}")

class ExtractClaimsUseCase:
    def __init__(self, provider: LanguageModelProvider):
        self.provider = provider

    def execute(self, text: str) -> list[ExtractedClaimDTO]:
        prompt = CLAIM_EXTRACTION_PROMPT_TEMPLATE.format(content=text)
        try:
            raw_response = self.provider.generate(prompt)
            data = AIOutputValidator.validate_json(raw_response)
            AIOutputValidator.validate_claims(data)
            return [
                ExtractedClaimDTO(statement=item["statement"], claimType=item["claimType"])
                for item in data
            ]
        except AIAnalysisException as e:
            raise e
        except Exception as e:
            raise AIAnalysisException(f"Fehler bei der Claim-Extraktion: {e}")

class ExtractArgumentsUseCase:
    def __init__(self, provider: LanguageModelProvider):
        self.provider = provider

    def execute(self, text: str) -> ArgumentDTO:
        prompt = ARGUMENT_ANALYSIS_PROMPT_TEMPLATE.format(content=text)
        try:
            raw_response = self.provider.generate(prompt)
            data = AIOutputValidator.validate_json(raw_response)
            AIOutputValidator.validate_argument(data)
            return ArgumentDTO(
                thesis=data["thesis"],
                justification=data["justification"],
                counterargument=data["counterargument"]
            )
        except AIAnalysisException as e:
            raise e
        except Exception as e:
            raise AIAnalysisException(f"Fehler bei der Argument-Analyse: {e}")