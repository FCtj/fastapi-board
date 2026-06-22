import pytest

from tests.helpers import (
    create_comment,
    create_post,
    extract_first_post_id,
    login_user,
    signup_user,
)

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

@pytest.mark.integration
def test_comment_crud_with_postgres(postgres_client):
    signup_response = signup_user(
        postgres_client,
        username="comment_postgres_user",
        password="1234",
    )
    assert signup_response.status_code in [302, 303]

    login_response = login_user(
        postgres_client,
        username="comment_postgres_user",
        password="1234",
    )
    assert login_response.status_code in [302, 303]

    post_response = create_post(
        postgres_client,
        title="PostgreSQL 댓글 테스트 게시글",
        content="PostgreSQL 댓글 테스트 게시글 내용입니다.",
    )
    assert post_response.status_code == 200

    post_id = extract_first_post_id(post_response.text)

    comment_response = create_comment(
        postgres_client,
        post_id=post_id,
        content="PostgreSQL 댓글입니다.",
    )

    assert comment_response.status_code == 303

    detail_response = postgres_client.get(f"/board/{post_id}")

    assert detail_response.status_code == 200
    assert "PostgreSQL 댓글입니다." in detail_response.text