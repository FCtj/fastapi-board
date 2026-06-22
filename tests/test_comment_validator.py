from app.validators.comment_validator import validate_comment_input


def test_validate_comment_input_success():
    result = validate_comment_input("  좋은 댓글입니다  ")

    assert result.is_valid is True
    assert result.content == "좋은 댓글입니다"
    assert result.error is None


def test_validate_comment_input_rejects_short_content():
    result = validate_comment_input("가")

    assert result.is_valid is False
    assert result.content == "가"
    assert result.error == "댓글은 2자 이상 입력해야 합니다."


def test_validate_comment_input_rejects_blank_content():
    result = validate_comment_input("   ")

    assert result.is_valid is False
    assert result.content == ""
    assert result.error == "댓글은 2자 이상 입력해야 합니다."


def test_validate_comment_input_rejects_too_long_content():
    result = validate_comment_input("가" * 1001)

    assert result.is_valid is False
    assert result.error == "댓글은 1000자를 넘을 수 없습니다."