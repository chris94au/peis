from application.exceptions import ApplicationException

class AIAnalysisException(ApplicationException):
    """Wird geworfen, wenn die KI nicht erreichbar ist, ungültige Antworten liefert oder Parsing-Fehler auftreten."""
    pass