import logging

from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models import Comment, Post, User
from app.services.notification_service import (
    NotificationServiceError,
    create_mention_notifications,
)

logger = logging.getLogger(__name__)


class CommentServiceError(Exception):
    pass


def get_comments_by_post(
    db: Session,
    post: Post,
) -> list[Comment]:
    return (
        db.query(Comment)
        .filter(Comment.post_id == post.id)
        .order_by(Comment.created_at.asc(), Comment.id.asc())
        .all()
    )


def create_comment(
    db: Session,
    post: Post,
    user: User,
    content: str,
) -> Comment:
    comment = Comment(
        post_id=post.id,
        user_id=user.id,
        content=content,
    )

    try:
        db.add(comment)
        db.commit()
        db.refresh(comment)

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Failed to create comment")
        raise CommentServiceError("댓글 생성 중 오류가 발생했습니다.")

    try:
        create_mention_notifications(
            db=db,
            comment=comment,
            actor=user
        )
    except NotificationServiceError:
        logger.exception(
            "Comment was created but mention notification create faild. comment_id=%s",
            comment.id,
        )
    
    return comment

def get_comment_or_404(
    db: Session,
    comment_id: int,
) -> Comment:
    comment = db.query(Comment).filter(Comment.id == comment_id).first()

    if comment is None:
        raise HTTPException(
            status_code=404,
            detail="댓글을 찾을 수 없습니다.",
        )

    return comment



def update_comment(
    db: Session,
    comment: Comment,
    content: str
) -> Comment:
    
    try:
        comment.content = content
        
        db.commit()
        db.refresh(comment)
    
        return comment

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Failed to update comment")
        raise CommentServiceError("댓글 수성 중 오류가 발생했습니다.")


def delete_comment(
    db: Session,
    comment: Comment,
) -> None:
    try:
        db.delete(comment)
        db.commit()

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Failed to delete comment")
        raise CommentServiceError("댓글 삭제 중 오류가 발생했습니다.")


def check_comment_owner(
    comment: Comment,
    user: User,
) -> None:
    if comment.user_id != user.id:
        raise HTTPException(
            status_code=403,
            detail="권한이 없습니다.",
        )