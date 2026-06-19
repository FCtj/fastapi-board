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


def extract_first_post_id(html: str) -> int:
    match = re.search(r'/board/(\d+)', html)

    assert match is not None

    return int(match.group(1))