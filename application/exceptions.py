class ApplicationException(Exception):
    """Basis-Klasse für alle Application Exceptions."""
    pass

class InvalidInputException(ApplicationException):
    """Wird geworfen, wenn Validierungen auf Application-Ebene fehlschlagen."""
    pass

class EntityNotFoundException(ApplicationException):
    """Wird geworfen, wenn eine angeforderte Entität nicht im Repository existiert."""
    pass
