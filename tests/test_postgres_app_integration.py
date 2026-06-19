import pytest

from tests.helpers import signup_user, login_user, create_post


@pytest.mark.integration
def test_signup_with_postgres(postgres_client):
    response = signup_user(
        postgres_client,
        username="postgres_user",
        password="1234",
    )

    assert response.status_code in [302, 303]

@pytest.mark.integration
def test_create_post_with_postgres(postgres_client):
    signup_response = signup_user(
        postgres_client,
        username="postgres_user",
        password="1234",
    )

    assert signup_response.status_code in [302, 303]

    login_response = login_user(
        postgres_client,
        username="postgres_user",
        password="1234",
    )

    assert login_response.status_code in [302, 303]

    create_response = create_post(
        postgres_client,
        title="PostgreSQL 통합 테스트 제목",
        content="PostgreSQL 통합 테스트 내용입니다.",
    )

    assert create_response.status_code == 200
    assert "PostgreSQL 통합 테스트 제목" in create_response.text