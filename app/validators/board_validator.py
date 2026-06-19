from dataclasses import dataclass

@dataclass
class PostInputValidationResult:
    is_valid: bool
    title: str
    content: str
    error: str | None = None

MAX_SEARCH_KEYWORD_LENGTH = 100

@dataclass
class SearchKeywordValidationResult:
    is_valid: bool
    keyword: str
    error: str | None = None


def validate_search_keyword(keyword: str | None) -> SearchKeywordValidationResult:
    if keyword is None:
        return SearchKeywordValidationResult(
            is_valid=True,
            keyword="",
        )

    cleaned_keyword = keyword.strip()

    if len(cleaned_keyword) > MAX_SEARCH_KEYWORD_LENGTH:
        return SearchKeywordValidationResult(
            is_valid=False,
            keyword=cleaned_keyword,
            error=f"검색어는 {MAX_SEARCH_KEYWORD_LENGTH}자를 넘을 수 없습니다.",
        )

    return SearchKeywordValidationResult(
        is_valid=True,
        keyword=cleaned_keyword,
    )

def validate_post_input(title: str, content: str) -> PostInputValidationResult:
    cleaned_title = title.strip()
    cleaned_content = content.strip()

    if len(cleaned_title) < 2:
        return PostInputValidationResult(is_valid=False, title=cleaned_title, content=cleaned_content, error="제목은 2자이상 입력해야 합니다.")

    if len(cleaned_title) > 200:
        return PostInputValidationResult(is_valid=False, title=cleaned_title, content=cleaned_content, error="제목은 200자를 넘을 수 없습니다.")

    if len(cleaned_content) < 5:
        return PostInputValidationResult(is_valid=False, title=cleaned_title, content=cleaned_content, error="내용은 5자 이상 입력해야 합니다.")
    
    return PostInputValidationResult(is_valid=True, title=cleaned_title, content=cleaned_content)

@dataclass
class PageValidationResult:
    page: int


def validate_page(page: int) -> PageValidationResult:
    if page < 1:
        return PageValidationResult(page=1)

    return PageValidationResult(page=page)