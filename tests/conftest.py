import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from alembic import command
from alembic.config import Config

from app.database import Base, get_db
from app.main import app
from tests.helpers import signup_user, login_user, create_post, extract_first_post_id

@pytest.fixture(scope="function")
def sqlite_test_session_local(tmp_path):
    test_db_path = tmp_path / "test.db"
    test_database_url = f"sqlite:///{test_db_path}"

    engine = create_engine(
        test_database_url,
        connect_args={"check_same_thread": False},
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    Base.metadata.create_all(bind=engine)

    try:
        yield TestingSessionLocal
    finally:
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="session")
def postgres_test_database_url():
    database_url = os.getenv("TEST_DATABASE_URL")

    if database_url is None:
        pytest.skip("TEST_DATABASE_URL 환경변수가 설정되지 않아 PostgreSQL 통합 테스트를 건너뜁니다.")

    return database_url

@pytest.fixture(scope="session")
def migrated_postgres_test_database(postgres_test_database_url):
    alembic_cfg = Config("alembic.ini")
    alembic_cfg.set_main_option("sqlalchemy.url", postgres_test_database_url)

    command.upgrade(alembic_cfg, "head")

    return postgres_test_database_url

@pytest.fixture(scope="function")
def postgres_client(migrated_postgres_test_database):
    engine = create_engine(migrated_postgres_test_database)

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    def override_get_db():
        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()
    
    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.pop(get_db, None)

    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE posts, users RESTART IDENTITY CASCADE"))


@pytest.fixture(scope="function")
def client(sqlite_test_session_local):
    def override_get_db():
        db = sqlite_test_session_local()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.pop(get_db, None)

@pytest.fixture(scope="function")
def db_session(sqlite_test_session_local):
    db = sqlite_test_session_local()

    try:
        yield db
    finally:
        db.close()

@pytest.fixture()
def logged_in_client(client):
    signup_user(client)
    login_user(client)

    return client


@pytest.fixture()
def post_client(logged_in_client):
    create_response = create_post(
        logged_in_client,
        title="테스트 게시글 제목",
        content="테스트 게시글 내용입니다."
    )

    post_id = extract_first_post_id(create_response.text)

    return logged_in_client, post_id