from app.validators.board_validator import validate_post_input, validate_page, validate_search_keyword

def test_validate_post_input_success():
    result = validate_post_input(
        title="정상 제목",
        content="정상적인 게시글 내용입니다."
    )

    assert result.is_valid is True
    assert result.title == "정상 제목"
    assert result.content == "정상적인 게시글 내용입니다."
    assert result.error is None

def test_validate_post_input_strip_spaces():
    result = validate_post_input(
        title="  제목  ",
        content="  내용입니다.  "
    )

    assert result.is_valid is True
    assert result.title == "제목"
    assert result.content == "내용입니다."

def test_validate_post_input_title_too_short():
    result = validate_post_input(
        title="제",
        content="정상적인 내용입니다."
    )

    assert result.is_valid is False
    assert result.error == "제목은 2자이상 입력해야 합니다."

def test_validate_post_input_title_too_long():
    result = validate_post_input(
        title="가" * 201,
        content="정상적인 내용입니다."
    )

    assert result.is_valid is False
    assert result.error == "제목은 200자를 넘을 수 없습니다."

def test_validate_post_input_content_too_short():
    result = validate_post_input(
        title="정상 제목",
        content="짧음"
    )

    assert result.is_valid is False
    assert result.error == "내용은 5자 이상 입력해야 합니다."


def test_validate_search_keyword_strips_keyword():
    result = validate_search_keyword("  fastapi  ")

    assert result.is_valid is True
    assert result.keyword == "fastapi"
    assert result.error is None


def test_validate_search_keyword_allows_none():
    result = validate_search_keyword(None)

    assert result.is_valid is True
    assert result.keyword == ""


def test_validate_search_keyword_rejects_too_long_keyword():
    result = validate_search_keyword("가" * 101)

    assert result.is_valid is False
    assert result.keyword == "가" * 101
    assert result.error == "검색어는 100자를 넘을 수 없습니다."


def test_validate_page_keeps_valid_page():
    result = validate_page(3)

    assert result.page == 3


def test_validate_page_converts_zero_to_one():
    result = validate_page(0)

    assert result.page == 1


def test_validate_page_converts_negative_to_one():
    result = validate_page(-10)

    assert result.page == 1