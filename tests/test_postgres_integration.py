import pytest
from sqlalchemy import create_engine, text


@pytest.mark.integration
def test_postgres_test_database_connection(postgres_test_database_url):
    engine = create_engine(postgres_test_database_url)

    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))

        assert result.scalar() == 1


@pytest.mark.integration
def test_postgres_test_database_has_migrated_tables(postgres_test_database_url):
    engine = create_engine(postgres_test_database_url)

    with engine.connect() as conn:
        result = conn.execute(
            text("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
            """)
        )

        table_names = {row[0] for row in result}

    assert "alembic_version" in table_names
    assert "users" in table_names
    assert "posts" in table_names