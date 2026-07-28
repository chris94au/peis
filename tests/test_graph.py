import pytest
import uuid
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from infrastructure.database.models import Base
from infrastructure.graph.repositories import SqliteKnowledgeGraphRepository
from application.graph.usecases import CreateRelationUseCase, FindRelatedInformationUseCase
from application.graph.dtos import CreateRelationDTO
from application.exceptions import InvalidInputException

@pytest.fixture
def db_session_factory():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)

def test_create_and_find_relation(db_session_factory):
    repo = SqliteKnowledgeGraphRepository(db_session_factory)
    use_case = CreateRelationUseCase(repo)
    find_uc = FindRelatedInformationUseCase(repo)

    source_id = uuid.uuid4()
    article_id = uuid.uuid4()

    dto = CreateRelationDTO(
        source_id=source_id,
        target_id=article_id,
        relation_type="PUBLISHED_BY"
    )
    use_case.execute(dto)

    connected = find_uc.execute(source_id, "PUBLISHED_BY")
    assert article_id in connected

def test_invalid_relation_type(db_session_factory):
    repo = SqliteKnowledgeGraphRepository(db_session_factory)
    use_case = CreateRelationUseCase(repo)

    dto = CreateRelationDTO(
        source_id=uuid.uuid4(),
        target_id=uuid.uuid4(),
        relation_type="INVALID_TYPE"
    )
    with pytest.raises(InvalidInputException):
        use_case.execute(dto)

def test_self_relation_exception(db_session_factory):
    repo = SqliteKnowledgeGraphRepository(db_session_factory)
    use_case = CreateRelationUseCase(repo)
    ent_id = uuid.uuid4()

    dto = CreateRelationDTO(
        source_id=ent_id,
        target_id=ent_id,
        relation_type="RELATED_TO"
    )
    with pytest.raises(InvalidInputException):
        use_case.execute(dto)