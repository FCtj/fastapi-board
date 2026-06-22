from dataclasses import dataclass

@dataclass
class CommentInputValidationResult:
    is_valid: bool
    content: str
    error: str | None = None

def validate_comment_input(content: str) -> CommentInputValidationResult:
    cleaned_content = content.strip()

    if len(cleaned_content) < 2:
        return CommentInputValidationResult(
            is_valid=False,
            content=cleaned_content,
            error="댓글은 2자 이상 입력해야 합니다."
        )
    
    if len(cleaned_content) > 1000:
        return CommentInputValidationResult(
            is_valid=False,
            content=cleaned_content,
            error="댓글은 1000자를 넘을 수 없습니다."
        )
    
    return CommentInputValidationResult(
        is_valid=True,
        content=cleaned_content
    )