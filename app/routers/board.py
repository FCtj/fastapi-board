from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Post
from app.dependencies import get_current_user, require_login
from app.flash import set_flash, get_flash
from app.services.board_service import (
    get_post_or_404,
    get_posts,
    create_post,
    update_post,
    delete_post as delete_post_service,
    check_post_owner,
    BoardServiceError
)
from app.services.comment_service import(
    get_comments_by_post,
    get_comment_or_404
)
from app.templates import templates
from app.csrf import generate_csrf_token, validate_csrf_token
from app.validators.board_validator import validate_post_input, validate_search_keyword, validate_page

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
def board_list(
    request: Request,
    page: int = 1,
    keyword: str = "",
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    page_result = validate_page(page)
    page = page_result.page

    search_result = validate_search_keyword(keyword)

    if not search_result.is_valid:
        flash = get_flash(request)

        return templates.TemplateResponse(
            request=request,
            name="board/index.html",
            context={
                "current_user": current_user,
                "posts": [],
                "page": 1,
                "page_size": 10,
                "total_count": 0,
                "total_pages": 1,
                "keyword": search_result.keyword,
                "error": search_result.error,
                "flash": flash,
            },
            status_code=400,
        )

    keyword = search_result.keyword
    result = get_posts(
        db=db,
        keyword=keyword,
        page=page,
        page_size=10
    )

    flash = get_flash(request)

    return templates.TemplateResponse(
        request=request,
        name="board/index.html",
        context={
            "posts": result["posts"],
            "current_user": current_user,
            "page": result["page"],
            "page_size": result["page_size"],
            "total_count": result["total_count"],
            "total_pages": result["total_pages"],
            "keyword": keyword,
            "flash": flash
        }
    )

@router.get("/board/{post_id}", response_class=HTMLResponse)
def board_detail(
    request: Request,
    post_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    post = get_post_or_404(db, post_id)
    
    comments = get_comments_by_post(db, post=post)

    flash = get_flash(request)
    csrf_token = generate_csrf_token(request)

    return templates.TemplateResponse(
        request=request,
        name="board/detail.html",
        context={
            "post": post,
            "comments":comments,
            "current_user": current_user,
            "flash": flash,
            "csrf_token":csrf_token,
        }
    )


@router.get("/write", response_class=HTMLResponse)
def write_form(
    request: Request,
    current_user = Depends(require_login)
):
    csrf_token = generate_csrf_token(request)
    return templates.TemplateResponse(
        request=request,
        name="board/write.html",
        context={
            "current_user": current_user,
            "csrf_token":csrf_token,
            "flash": None,
            "error": None
        }
    )


@router.post("/write")
def write_post(
    request: Request,
    title: str = Form(...),
    content: str = Form(...),
    csrf_token: str = Form(""),
    db: Session = Depends(get_db),
    current_user = Depends(require_login)
):
    validate_csrf_token(request, csrf_token)

    validation = validate_post_input(title, content)    
    
    if not validation.is_valid:
        return templates.TemplateResponse(
            request=request,
            name="board/write.html",
            context={
                "error": validation.error,
                "title": validation.title,
                "content": validation.content,
                "current_user": current_user,
                "csrf_token": generate_csrf_token(request)
            }
        )
    try:
        create_post(
            db=db,
            title=validation.title,
            content=validation.content,
            user=current_user
        )
    except BoardServiceError as e:
        return templates.TemplateResponse(
            request=request,
            name='board/write.html',
            context={
                "error": str(e),
                "title": validation.title,
                "content": validation.content,
                "current_user": current_user,
                "csrf_token": generate_csrf_token(request),
            }
        )
    set_flash(request, "게시글이 등록되었습니다.")

    return RedirectResponse(url=request.url_for('board_list'), status_code=303)

@router.get("/board/{post_id}/edit", response_class=HTMLResponse)
def edit_form(
    request: Request,
    post_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_login)    
    ):

    post = get_post_or_404(db, post_id)
    check_post_owner(post, current_user)

    csrf_token = generate_csrf_token(request)
    return templates.TemplateResponse(
        request=request,
        name="board/edit.html",
        context={
            "post": post,
            "current_user": current_user,
            "csrf_token":csrf_token,
        }
    )

@router.post("/board/{post_id}/edit")
def edit_post(
    request: Request,
    post_id: int,
    title: str = Form(...),
    content: str = Form(...),
    csrf_token: str = Form(""),
    db: Session = Depends(get_db),
    current_user = Depends(require_login)
):
    validate_csrf_token(request, csrf_token)

    post = get_post_or_404(db, post_id)
    check_post_owner(post, current_user)

    validation = validate_post_input(title, content)

    if not validation.is_valid:
        return templates.TemplateResponse(
            request=request,
            name="board/edit.html",
            context={
                "post": post,
                "error": validation.error,
                "title": validation.title,
                "content": validation.content,
                "current_user": current_user,
                "csrf_token": generate_csrf_token(request)
            }
        )
    try:
        update_post(
            db=db,
            post=post,
            title=validation.title,
            content=validation.content
        )
    except BoardServiceError as e:
        return templates.TemplateResponse(
            request=request,
            name='board/edit.html',
            context={
                "error": str(e),
                "post": post,
                "title": validation.title,
                "content": validation.content,
                "current_user": current_user,
                "csrf_token": generate_csrf_token(request),
            }
        )
    set_flash(request, "게시글이 수정되었습니다.")

    return RedirectResponse(url=request.url_for('board_detail', post_id=post_id), status_code=303)

@router.post("/board/{post_id}/delete")
def delete_post(
    request: Request,
    post_id: int,
    csrf_token: str = Form(""),
    db: Session = Depends(get_db),
    current_user = Depends(require_login)
):
    validate_csrf_token(request, csrf_token)
    
    post = get_post_or_404(db, post_id)
    check_post_owner(post, current_user)

    try:
        delete_post_service(db=db, post=post)
    except BoardServiceError as e:
        return templates.TemplateResponse(
            request=request,
            name='board/detail.html',
            context={
                "error": str(e),
                "post": post,
                "current_user": current_user,
                "csrf_token": generate_csrf_token(request),
            }
        )
    set_flash(request, "게시글이 삭제되었습니다.")

    return RedirectResponse(url=request.url_for('board_list'), status_code=303)