from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse, HTMLResponse
from sqlalchemy.orm import Session

from app.templates import templates
from app.dependencies import get_current_user, require_login, get_db
from app.validators.comment_validator import validate_comment_input
from app.services.board_service import get_post_or_404
from app.flash import set_flash, get_flash
from app.services.comment_service import (
    create_comment,
    get_comment_or_404,
    get_comments_by_post,
    update_comment,
    delete_comment,
    check_comment_owner,
    CommentServiceError
)

from app.csrf import validate_csrf_token, generate_csrf_token
from app.models import User, Post, Comment

router = APIRouter()

def render_comment_detail(
    request: Request,
    post,
    comments,
    current_user: User,
    *,
    error: str | None = None,
    status_code: int = 200,
    new_comment_content: str = "",
    editing_comment_id: int | None = None,
    edit_comment_content: str = "",
):
    return templates.TemplateResponse(
        request=request,
        name="board/detail.html",
        context={
           "post": post,
            "comments": comments,
            "current_user": current_user,
            "csrf_token": generate_csrf_token(request),
            "error": error,
            "new_comment_content": new_comment_content,
            "editing_comment_id": editing_comment_id,
            "edit_comment_content": edit_comment_content,
        },
        status_code=status_code
    )

@router.post("/board/{post_id}/comments")
def create_comment_route(
    request: Request,
    post_id: int,
    content:str = Form(...),
    csrf_token: str = Form(""),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_login)
):
    validate_csrf_token(request, csrf_token)

    post = get_post_or_404(db, post_id)
    validation = validate_comment_input(content)

    comments = get_comments_by_post(db=db, post=post)

    if not validation.is_valid:
        return render_comment_detail(
            request=request,
            post=post,
            comments=comments,
            current_user=current_user,
            error=validation.error,
            status_code=400,
            new_comment_content=validation.content,
        )
    try:
        create_comment(
            db=db,
            post=post,
            user=current_user,
            content=validation.content
        )
    except CommentServiceError as error:
        return render_comment_detail(
            request=request,
            post=post,
            comments=comments,
            current_user=current_user,
            error=str(error),
            status_code=500,
            new_comment_content=validation.content,
        )

    set_flash(request, "댓글이 등록되었습니다.")

    return RedirectResponse(
        url=request.url_for("board_detail", post_id=post_id),
        status_code=303
    )

@router.get("/comments/{comment_id}/edit", response_class=HTMLResponse)
def edit_comment_form(
    request: Request,
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_login)
):
    comment = get_comment_or_404(db, comment_id)
    check_comment_owner(comment, current_user)

    post = get_post_or_404(db, comment.post_id)
    comments = get_comments_by_post(db, post)

    return render_comment_detail(
        request=request,
        post=post,
        comments=comments,
        current_user=current_user,
        editing_comment_id=comment.id,
        edit_comment_content=comment.content,
    )

@router.post("/comments/{comment_id}/edit")
def edit_comment_route(
    request: Request,
    comment_id: int,
    content:str = Form(...),
    csrf_token: str = Form(""),
    db: Session = Depends(get_db),
    current_user:User = Depends(require_login)
):
    validate_csrf_token(request=request, csrf_token=csrf_token)

    comment = get_comment_or_404(db, comment_id)
    check_comment_owner(comment, current_user)

    post_id = comment.post_id
    post = get_post_or_404(db, post_id)

    validation = validate_comment_input(content)
    comments = get_comments_by_post(db, post)

    if not validation.is_valid:
        return render_comment_detail(
            request=request,
            post=post,
            comments=comments,
            current_user=current_user,
            error=validation.error,
            status_code=400,
            editing_comment_id=comment.id,
            edit_comment_content=validation.content,
        )

    try:
        update_comment(
            db=db,
            comment=comment,
            content=validation.content,
        )
    except CommentServiceError as error:
        return render_comment_detail(
            request=request,
            post=post,
            comments=comments,
            current_user=current_user,
            error=str(error),
            status_code=500,
            editing_comment_id=comment.id,
            edit_comment_content=validation.content,
        )

    set_flash(request, "댓글이 수정되었습니다.")

    return RedirectResponse(
        url=request.url_for("board_detail", post_id=post_id),
        status_code=303
    )

@router.post("/comments/{comment_id}/delete")
def delete_comment_route(
    request: Request,
    comment_id: int,
    csrf_token: str = Form(""),
    db: Session = Depends(get_db),
    current_user:User = Depends(require_login)
):
    validate_csrf_token(request, csrf_token=csrf_token)

    comment = get_comment_or_404(db, comment_id=comment_id)
    check_comment_owner(comment, current_user)
    
    post_id = comment.post_id
    try:
        delete_comment(db, comment=comment)
    except CommentServiceError as error:
        post = get_post_or_404(db, post_id)
        comments = get_comments_by_post(db=db, post=post)

        return render_comment_detail(
            request=request,
            post=post,
            comments=comments,
            current_user=current_user,
            error=str(error),
            status_code=500,
        )

    set_flash(request, "댓글이 삭제되었습니다.")

    return RedirectResponse(
        url=request.url_for('board_detail', post_id=post_id,
        ),
        status_code=303
    )