import logging

from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models import Post, User

logger = logging.getLogger(__name__)

class BoardServiceError(Exception):
    pass

def get_post_or_404(db: Session, post_id: int) -> Post:
    post = db.query(Post).filter(Post.id == post_id).first()
    
    if post is None:
        raise HTTPException(status_code=404, detail="게시글을 찾을 수 없습니다.")

    return post

def get_posts(
        db: Session,
        keyword: str = "",
        page: int = 1,
        page_size: int = 10
):
    if page < 1:
        page = 1
    
    query = db.query(Post)
    
    if keyword:
        search = f"%{keyword}%"
        query = query.filter(
            (Post.title.ilike(search) |
             (Post.content.ilike(search)))
        )

    total_count = query.count()
    total_pages = (total_count + page_size - 1) // page_size

    offset = (page - 1) * page_size
    posts = (
        query
        .order_by(Post.created_at.desc(), Post.id.desc())
        .offset(offset)
        .limit(page_size)
        .all()
    )
    
    return {
        "posts": posts, 
        "page": page,
        "page_size": page_size,
        "total_count": total_count, 
        "total_pages": total_pages
    }

def create_post(
        db: Session,
        title: str,
        content: str,
        user: User
) -> Post:
    post = Post(title=title, content=content, user_id=user.id)
    
    try:
        db.add(post)
        db.commit()
        db.refresh(post)
        return post 
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Failed to create post")
        raise BoardServiceError("게시글 생성 중 오류가 발생했습니다.")

def update_post(
        db: Session,
        post: Post,
        title: str,
        content: str
) -> Post:
    
    try:
        post.title = title
        post.content = content

        db.commit()
        db.refresh(post)
    
        return post
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Failed to update post")
        raise BoardServiceError("게시글 수정 중 오류가 발생했습니다.")

def delete_post(
        db: Session,
        post: Post
) -> None:
    try:
        db.delete(post)
        db.commit()

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Failed to delete post")
        raise BoardServiceError("게시글 삭제 중 오류가 발생했습니다.")
    
def check_post_owner(post: Post, user: User) -> None:
    if post.user_id != user.id:
        raise HTTPException(status_code=403, detail="권한이 없습니다.")