from tests.helpers import extract_csrf_token, signup_user

def test_signup_page_loads(client):
    response = client.get("/signup")

    assert response.status_code == 200
    assert "회원가입" in response.text
    assert 'name="csrf_token"' in response.text

def test_signup_success(client):
    get_response = client.get("/signup")
    csrf_token = extract_csrf_token(get_response.text)

    response = client.post(
        "/signup",
        data={
            "username" : "testuser",
            "password": "1234",
            "password_confirm": "1234",
            "csrf_token": csrf_token
        },
        follow_redirects=False
    )

    assert response.status_code == 303
    assert response.headers["location"] == "http://testserver/login"

def test_signup_without_csrf_fails(client):
    response = client.post(
        "/signup",
        data={
            "username":"testuser",
            "password": "1234",
            "password_confirm": "1234",
        }
    )

    assert response.status_code == 403


def test_signup_invalid_csrf_fails(client):
    client.get("/signup")

    response = client.post(
        "/signup",
        data={
            "username":"testuser",
            "password": "1234",
            "password_confirm": "1234",
            "csrf_token": "invalid-token"
        }
    )

    assert response.status_code == 403
    assert "접근 권한이 없습니다." in response.text

def test_logoin_page_loads(client):
    response = client.get("/login")

    assert response.status_code == 200
    assert "로그인" in response.text
    assert 'name="csrf_token"' in response.text

def test_login_success(client):
    signup_response = signup_user(client)

    assert signup_response.status_code == 303

    get_response = client.get("/login")
    csrf_token = extract_csrf_token(get_response.text)

    response = client.post(
        "/login",
        data={
            "username" : "testuser",
            "password": "1234",
            "csrf_token": csrf_token
        },
        follow_redirects=False
    )

    assert response.status_code == 303
    assert response.headers["location"] == "http://testserver/"

def test_login_wrong_password_fails(client):
    signup_user(client)

    get_response = client.get("/login")
    csrf_token = extract_csrf_token(get_response.text)

    response = client.post(
        "/login",
        data={
            "username": "testuser",
            "password": "wrong-password",
            "csrf_token": csrf_token,
        }
    )

    assert response.status_code == 200
    assert "아이디 또는 비밀번호가 올바르지 않습니다." in response.text