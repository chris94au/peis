# infrastructure/di.py
from infrastructure.database.manager import DatabaseManager
from infrastructure.database.repositories import (
    SqliteSourceRepository, 
    SqliteArticleRepository, 
    SqliteClaimRepository, 
    SqliteEvidenceRepository
)

class InfrastructureContainer:
    """
    Composition Root für den Infrastructure Layer.
    Wird von der Main-Methode (z.B. UI/CLI) initialisiert.
    """
    def __init__(self, db_url: str = "sqlite:///peis.db"):
        self.db_manager = DatabaseManager(db_url)
        self.db_manager.initialize_database()
        
        # Singleton-Repositories initialisieren
        self.source_repository = SqliteSourceRepository(self.db_manager.SessionFactory)
        self.article_repository = SqliteArticleRepository(self.db_manager.SessionFactory)
        self.claim_repository = SqliteClaimRepository(self.db_manager.SessionFactory)
        self.evidence_repository = SqliteEvidenceRepository(self.db_manager.SessionFactory)