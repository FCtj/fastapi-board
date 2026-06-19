from tests.helpers import signup_user, login_user

def test_login_requires_csrf_token(client):
    response = client.post(
        "/login",
        data={
            "username": "testuser",
            "password": "1234",
        },
        follow_redirects=False,
    )

    assert response.status_code == 403

def test_write_post_requires_csrf_token(logged_in_client):
    response = logged_in_client.post(
        "/write",
        data={
            "title": "CSRF 없는 제목",
            "content": "CSRF 없는 내용",
        },
        follow_redirects=False,
    )

    assert response.status_code == 403

def test_edit_post_requires_csrf_token(post_client):
    client, post_id = post_client

    response = client.post(
        f"/board/{post_id}/edit",
        data={
            "title": "수정 제목",
            "content": "수정 내용",
        },
        follow_redirects=False,
    )

    assert response.status_code == 403

def test_delete_post_requires_csrf_token(post_client):
    client, post_id = post_client

    response = client.post(
        f"/board/{post_id}/delete",
        follow_redirects=False,
    )

    assert response.status_code == 403