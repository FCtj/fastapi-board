import re


def extract_csrf_token(html: str) -> str:
    match = re.search(r'name="csrf_token" value="([^"]+)"', html)

    assert match is not None

    return match.group(1)


def signup_user(client, username: str = "testuser", password: str = "1234"):
    get_response = client.get("/signup")
    csrf_token = extract_csrf_token(get_response.text)

    return client.post(
        "/signup",
        data={
            "username": username,
            "password": password,
            "password_confirm": password,
            "csrf_token": csrf_token,
        },
        follow_redirects=False,
    )


def login_user(client, username: str = "testuser", password: str = "1234"):
    get_response = client.get("/login")
    csrf_token = extract_csrf_token(get_response.text)

    return client.post(
        "/login",
        data={
            "username": username,
            "password": password,
            "csrf_token": csrf_token,
        },
        follow_redirects=False,
    )


def create_post(
    client,
    title: str = "테스트 제목",
    content: str = "테스트 게시글 내용입니다."
):
    get_response = client.get("/write")
    csrf_token = extract_csrf_token(get_response.text)

    return client.post(
        "/write",
        data={
            "title": title,
            "content": content,
            "csrf_token": csrf_token,
        },
        follow_redirects=True,
    )

def create_comment(
    client,
    post_id: int,
    content: str = "테스트 댓글 내용입니다."
):
    detail_response = client.get(f"/board/{post_id}")
    csrf_token = extract_csrf_token(detail_response.text)

    return client.post(
        f"/board/{post_id}/comments",
        data={
            "content": content,
            "csrf_token": csrf_token
        },
        follow_redirects=False
    )

def update_comment(
    client,
    comment_id: int,
    content: str,
):
    edit_page_response = client.get(f"/comments/{comment_id}/edit")
    csrf_token = extract_csrf_token(edit_page_response.text)

    return client.post(
        f"/comments/{comment_id}/edit",
        data={
            "content": content,
            "csrf_token": csrf_token
        },
        follow_redirects=False
    )

def delete_comment(
    client,
    post_id:int,
    comment_id:int,
):
    detail_reponse = client.get(f"/board/{post_id}")
    csrf_token = extract_csrf_token(detail_reponse.text)

    return client.post(
        f"/comments/{comment_id}/delete",
        data={
            "csrf_token": csrf_token
        },
    follow_redirects=False
    )

def extract_first_post_id(html: str) -> int:
    match = re.search(r'/board/(\d+)', html)

    assert match is not None

    return int(match.group(1))

def extract_first_comment_id(html: str) -> int:
    match = re.search(r"/comments/(\d+)/edit", html)

    assert match is not None
    return int(match.group(1))
