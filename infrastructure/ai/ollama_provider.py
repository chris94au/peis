import requests
from application.analysis.interfaces import LanguageModelProvider
from application.analysis.exceptions import AIAnalysisException

class OllamaLanguageModelProvider(LanguageModelProvider):
    def __init__(self, base_url: str = "http://localhost:11434", model_name: str = "llama3"):
        self.base_url = base_url
        self.model_name = model_name

    def generate(self, prompt: str) -> str:
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False
        }
        try:
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            result = response.json()
            return result.get("response", "")
        except requests.RequestException as e:
            raise AIAnalysisException(f"Verbindungsfehler zum Ollama Provider unter {self.base_url}: {e}")

    def analyze(self, text: str) -> str:
        return self.generate(text)