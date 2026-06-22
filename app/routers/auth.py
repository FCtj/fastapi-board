from fastapi import APIRouter, Form, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.templates import templates
from app.services.auth_service import (
    get_user_by_username,
    create_user,
    authenticate_user,
    DuplicateUsernameError
)
from app.validators.auth_validator import (
    validate_signup_input,
    validate_login_input
)
from app.csrf import generate_csrf_token, validate_csrf_token
from app.flash import set_flash, get_flash

router = APIRouter()


@router.get("/signup", response_class=HTMLResponse)
def signup_form(request: Request):

    csrf_token = generate_csrf_token(request)

    return templates.TemplateResponse(
        request=request,
        name="auth/signup.html",
        context={
            "csrf_token": csrf_token,
        }
    )

@router.post("/signup")
def signup(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    password_confirm: str = Form(...),
    csrf_token: str = Form(""),
    db: Session = Depends(get_db)
):    
    validate_csrf_token(request, csrf_token)

    validation = validate_signup_input(
        username=username,
        password=password,
        password_confirm=password_confirm
    )

    if not validation.is_valid:
        return templates.TemplateResponse(
            request=request,
            name="auth/signup.html",
            context={
                "error": validation.error,
                "username": validation.username,
                "csrf_token": generate_csrf_token(request)
            }
        )
    
    existing_user = get_user_by_username(db, validation.username)

    if existing_user:
        return templates.TemplateResponse(
            request=request,
            name="auth/signup.html",
            context={
                "error": "이미 사용 중인 아이디입니다.",
                "username": validation.username,
                "csrf_token": generate_csrf_token(request)
            }
        )

    try:
        create_user(db, validation.username, password)
    except DuplicateUsernameError:
        return templates.TemplateResponse(
                request=request,
                name="auth/signup.html",
                context={
                    "error": "이미 사용 중인 아이디입니다.",
                    "username": validation.username,
                    "csrf_token": generate_csrf_token(request),
                }
        )

    set_flash(request, "회원가입이 완료되었습니다. 로그인해주세요.")

    return RedirectResponse(url=request.url_for('login_form'), status_code=303)

@router.get("/login", response_class=HTMLResponse)
def login_form(request: Request):
    flash = get_flash(request)
    csrf_token = generate_csrf_token(request)
    return templates.TemplateResponse(
        request=request,
        name="auth/login.html",
        context={
            "flash": flash,
            "csrf_token":csrf_token,
        }
    )

@router.post("/login")
def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    csrf_token: str = Form(""),
    db: Session = Depends(get_db)
):
    validate_csrf_token(request, csrf_token)

    validation = validate_login_input(
        username=username,
        password=password
    )

    if not validation.is_valid:
        return templates.TemplateResponse(
            request=request,
            name="auth/login.html",
            context={
                "error": validation.error,
                "username" : validation.username,
                "csrf_token": generate_csrf_token(request)
            }
        )
    user = authenticate_user(db, validation.username, password)

    if user is None:
        return templates.TemplateResponse(
            request=request,
            name="auth/login.html",
            context={
                "error": "아이디 또는 비밀번호가 올바르지 않습니다.",
                "username": validation.username,
                "csrf_token": generate_csrf_token(request)
            }
        )

    request.session["user_id"] = user.id
    request.session["username"] = user.username

    set_flash(request, "로그인되었습니다.")

    return RedirectResponse(url=request.url_for('board_list'), status_code=303)

@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    set_flash(request, "로그아웃되었습니다.")
    return RedirectResponse(url=request.url_for('board_list'), status_code=303)