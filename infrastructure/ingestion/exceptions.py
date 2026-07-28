# infrastructure/ingestion/exceptions.py
class IngestionException(Exception):
    """Basis-Exception für alle Fehler während des Ingestion-Prozesses."""
    pass

class SourceUnreachableException(IngestionException):
    """Wird geworfen, wenn eine Quelle (URL, Feed) nicht erreichbar ist (z.B. Timeout)."""
    pass

class InvalidFormatException(IngestionException):
    """Wird geworfen, wenn das Format der Quelle (z.B. ungültiges XML/HTML) nicht geparst werden kann."""
    pass

class SecurityException(IngestionException):
    """Wird geworfen, wenn Sicherheitsrichtlinien (z.B. max. Dateigröße) verletzt werden."""
    pass