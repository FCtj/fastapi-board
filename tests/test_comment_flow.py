import re

from tests.helpers import (
    create_comment,
    create_post,
    update_comment,
    delete_comment,
    extract_first_post_id,
    extract_first_comment_id,
    signup_user,
    login_user,
    extract_csrf_token
)

def test_logged_in_user_can_create_comment(logged_in_client):
    post_response = create_post(
        logged_in_client,
        title="댓글 테스트 게시글",
        content="댓글 테스트 게시글 내용입니다."
    )

    post_id = extract_first_post_id(post_response.text)

    response = create_comment(
        logged_in_client,
        post_id=post_id,
        content="첫 번째 댓글입니다."
    )

    assert response.status_code == 303

    detail_response = logged_in_client.get(f"/board/{post_id}")

    assert detail_response.status_code == 200
    assert "첫 번째 댓글입니다." in detail_response.text

def test_comment_create_requires_login(client):
    signup_user(client)
    login_response = login_user(client)

    assert login_response.status_code in [302, 303]

    post_response = create_post(
        client,
        title="로그아웃 테스트 게시글",
        content="로그아웃 테스트 게시글 내용입니다.",
    )

    post_id = extract_first_post_id(post_response.text)

    client.get("/logout")

    response = client.post(
        f"/board/{post_id}/comments",
        data={
            "content": "로그인 없이 댓글 작성",
        },
        follow_redirects=False,
    )
    assert response.status_code == 401

def test_comment_create_rejects_invalid_content(logged_in_client):
    post_response = create_post(
        logged_in_client,
        title="검증 테스트 게시글",
        content="검증 테스트 게시글 내용입니다.",
    )

    post_id = extract_first_post_id(post_response.text)

    response = create_comment(
        logged_in_client,
        post_id=post_id,
        content="가",
    )

    assert response.status_code == 400
    assert "댓글은 2자 이상 입력해야 합니다." in response.text

def test_comment_owner_can_edit_comment(logged_in_client):
    post_response = create_post(
        logged_in_client,
        title="수정 테스트 게시글",
        content="수정 테스트 게시글 내용입니다.",
    )

    post_id = extract_first_post_id(post_response.text)

    create_response = create_comment(
        logged_in_client,
        post_id=post_id,
        content="수정 전 댓글입니다.",
    )

    assert create_response.status_code == 303

    detail_response = logged_in_client.get(f"/board/{post_id}")
    comment_id = extract_first_comment_id(detail_response.text)
    update_response = update_comment(
        logged_in_client,
        comment_id=comment_id,
        content="수정 후 댓글입니다.",
    )

    assert update_response.status_code == 303

    updated_detail_response = logged_in_client.get(f"/board/{post_id}")

    assert "수정 후 댓글입니다." in updated_detail_response.text
    assert "수정됨" in updated_detail_response.text

def test_comment_owner_can_delete_comment(logged_in_client):
    post_response = create_post(
        logged_in_client,
        title="삭제 테스트 게시글",
        content="삭제 테스트 게시글 내용입니다.",
    )

    post_id = extract_first_post_id(post_response.text)
    create_response = create_comment(
        logged_in_client,
        post_id=post_id,
        content="삭제할 댓글입니다.",
    )

    assert create_response.status_code == 303

    detail_response = logged_in_client.get(f"/board/{post_id}")
    comment_id = extract_first_comment_id(detail_response.text)
    delete_response = delete_comment(
        logged_in_client,
        post_id=post_id,
        comment_id=comment_id,
    )

    assert delete_response.status_code == 303

    updated_detail_response = logged_in_client.get(f"/board/{post_id}")
    assert "삭제할 댓글입니다." not in updated_detail_response.text

def test_comment_create_requires_csrf_token(logged_in_client):
    post_response = create_post(
        logged_in_client,
        title="CSRF 댓글 테스트 게시글",
        content="CSRF 댓글 테스트 게시글 내용입니다.",
    )

    post_id = extract_first_post_id(post_response.text)

    response = logged_in_client.post(
        f"/board/{post_id}/comments",
        data={
            "content": "CSRF 없는 댓글입니다.",
        },
        follow_redirects=False,
    )

    assert response.status_code == 403

def test_non_owner_cannot_edit_comment(client):
    signup_user(client, username="owner", password="1234")
    login_user(client, username="owner", password="1234")

    post_response = create_post(
        client,
        title="권한 테스트 게시글",
        content="권한 테스트 게시글 내용입니다.",
    )
    post_id = extract_first_post_id(post_response.text)

    create_response = create_comment(
        client,
        post_id=post_id,
        content="작성자 댓글입니다.",
    )
    assert create_response.status_code == 303

    detail_response = client.get(f"/board/{post_id}")
    comment_id = extract_first_comment_id(detail_response.text)

    client.get("/logout")

    signup_user(client, username="other", password="1234")
    login_user(client, username="other", password="1234")

    response = client.get(
        f"/comments/{comment_id}/edit",
        follow_redirects=False,
    )

    assert response.status_code == 403

def test_non_owner_cannot_delete_comment(client):
    signup_user(client, username="owner", password="1234")
    login_user(client, username="owner", password="1234")

    post_response = create_post(
        client,
        title="삭제 권한 테스트 게시글",
        content="삭제 권한 테스트 게시글 내용입니다.",
    )
    post_id = extract_first_post_id(post_response.text)

    create_response = create_comment(
        client,
        post_id=post_id,
        content="삭제 권한 확인 댓글입니다.",
    )
    assert create_response.status_code == 303

    detail_response = client.get(f"/board/{post_id}")
    comment_id = extract_first_comment_id(detail_response.text)

    client.get("/logout")

    signup_user(client, username="other", password="1234")
    login_user(client, username="other", password="1234")

    other_user_detail = client.get(f"/board/{post_id}")
    csrf_token = extract_csrf_token(other_user_detail.text)

    response = client.post(
        f"/comments/{comment_id}/delete",
        data={"csrf_token": csrf_token},
        follow_redirects=False,
    )

    assert response.status_code == 403