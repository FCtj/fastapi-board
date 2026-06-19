from app.validators.auth_validator import (
    validate_signup_input,
    validate_login_input
)

def test_validate_signup_input_success():
    result = validate_signup_input(
        username="testuser",
        password="1234",
        password_confirm="1234"
    )

    assert result.is_valid is True
    assert result.username == "testuser"
    assert result.error is None


def test_validate_signup_input_strip_username():
    result = validate_signup_input(
        username="  testuser   ",
        password="1234",
        password_confirm="1234"
    )

    assert result.is_valid is True
    assert result.username == "testuser"


def test_validate_signup_input_username_too_short():
    result = validate_signup_input(
        username="ab",
        password="1234",
        password_confirm="1234"
    )

    assert result.is_valid is False
    assert result.error == "아이디는 3자 이상 입력해야 합니다."

def test_validate_signup_input_username_too_long():
    result = validate_signup_input(
        username="a" * 51,
        password="1234",
        password_confirm="1234"
    )

    assert result.is_valid is False
    assert result.error == "아이디는 50자를 넘을 수 없습니다."

def test_validate_signup_input_password_mismatch():
    result = validate_signup_input(
        username="testuser",
        password="1234",
        password_confirm="5678"
    )

    assert result.is_valid is False
    assert result.error == "비밀번호가 일치하지 않습니다."

def test_validate_signup_input_password_too_long_bytes():
    result = validate_signup_input(
        username="testuser",
        password="가" * 25,
        password_confirm="가" * 25
    )

    assert result.is_valid is False
    assert result.error == "비밀번호는 72바이트를 넘을 수 없습니다."

def test_validate_signup_input_password_too_short():
    result = validate_signup_input(
        username="testuser",
        password="123",
        password_confirm="123"
    )

    assert result.is_valid is False
    assert result.error == "비밀번호는 4자 이상 입력해야 합니다."

def test_validate_login_input_success():
    result = validate_login_input(
        username="testuser",
        password="1234"
    )

    assert result.is_valid is True
    assert result.username == "testuser"
    assert result.error is None

def test_validate_login_input_strip_username():
    result = validate_login_input(
        username="  testuser  ",
        password="1234"
    )

    assert result.is_valid is True
    assert result.username == "testuser"

def test_validate_login_input_empty_username():
    result = validate_login_input(
        username="   ",
        password="1234"
    )

    assert result.is_valid is False
    assert result.error == "아이디 또는 비밀번호가 올바르지 않습니다."

def test_validate_login_input_password_too_long_bytes():
    result = validate_login_input(
        username="testuser",
        password="가" * 25
    )

    assert result.is_valid is False
    assert result.error == "아이디 또는 비밀번호가 올바르지 않습니다."