from dataclasses import dataclass

@dataclass
class SignupValidationResult:
    is_valid: bool
    username: str
    error: str | None = None


@dataclass
class LoginValidationResult:
    is_valid: bool
    username: str
    error: str | None = None

def validate_signup_input(
        username: str,
        password: str,
        password_confirm: str
) -> SignupValidationResult:
    
    cleaned_username = username.strip()
    
    if len(cleaned_username) < 3:
        return SignupValidationResult(
            is_valid=False,
            username=cleaned_username,
            error="아이디는 3자 이상 입력해야 합니다."
        )
    
    if len(cleaned_username) > 50:
        return SignupValidationResult(
            is_valid=False,
            username=cleaned_username,
            error="아이디는 50자를 넘을 수 없습니다."
        )

    if password != password_confirm:
        return SignupValidationResult(
            is_valid=False,
            username=cleaned_username,
            error="비밀번호가 일치하지 않습니다."
        )
    
    if len(password.encode("utf-8")) > 72:
        return SignupValidationResult(
            is_valid=False,
            username=cleaned_username,
            error="비밀번호는 72바이트를 넘을 수 없습니다."
        )
    
    if len(password) < 4:
        return SignupValidationResult(
            is_valid=False,
            username=cleaned_username,
            error="비밀번호는 4자 이상 입력해야 합니다."
        )
    
    return SignupValidationResult(
        is_valid=True,
        username=cleaned_username
    )

def validate_login_input(
        username: str,
        password: str
) -> LoginValidationResult:
    
    cleaned_username = username.strip()
    
    if not cleaned_username:
        return LoginValidationResult(
            is_valid=False,
            username=cleaned_username,
            error="아이디 또는 비밀번호가 올바르지 않습니다."
        )
    
    if len(password.encode("utf-8")) > 72:
        return LoginValidationResult(
            is_valid=False,
            username=cleaned_username,
            error="아이디 또는 비밀번호가 올바르지 않습니다."
        )
    
    return LoginValidationResult(
        is_valid=True,
        username=cleaned_username
    )

