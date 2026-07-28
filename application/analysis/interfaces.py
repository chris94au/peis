from abc import ABC, abstractmethod

class LanguageModelProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str:
        """Generiert eine Textantwort basierend auf einem Prompt."""
        pass

    @abstractmethod
    def analyze(text: str) -> str:
        """Führt eine strukturierte Analyse auf einem Text durch."""
        pass