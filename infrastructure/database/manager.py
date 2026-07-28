# infrastructure/database/manager.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from infrastructure.database.models import Base

class DatabaseManager:
    def __init__(self, db_url: str = "sqlite:///peis.db"):
        self.engine = create_engine(db_url, connect_args={"check_same_thread": False})
        self.SessionFactory = sessionmaker(bind=self.engine, autocommit=False, autoflush=False)
        
    def initialize_database(self):
        """Erstellt alle Tabellen (Migration Vorbereitung)."""
        Base.metadata.create_all(self.engine)