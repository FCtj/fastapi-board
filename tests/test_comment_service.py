from time import sleep

import pytest
from fastapi import HTTPException

from app.models import Comment, Post, User
from app.services.comment_service import (
    check_comment_owner,
    create_comment,
    delete_comment,
    get_comment_or_404,
    get_comments_by_post,
    update_comment
)
from app.services.board_service import create_post

def create_test_user(db_session, username: str = "commentuser") -> User:
    user = User(
        username=username,
        password_hash="hashed-password",
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    return user


def create_test_post(db_session, user: User) -> Post:
    return create_post(
        db=db_session,
        title="댓글 테스트 게시글",
        content="댓글 테스트 게시글 내용입니다.",
        user=user,
    )


def test_create_comment_creates_comment(db_session):
    user = create_test_user(db_session)
    post = create_test_post(db_session, user)

    comment = create_comment(
        db=db_session,
        post=post,
        user=user,
        content="댓글 내용입니다.",
    )

    assert comment.id is not None
    assert comment.post_id == post.id
    assert comment.user_id == user.id
    assert comment.content == "댓글 내용입니다."
    assert comment.created_at is not None


def test_get_comments_by_post_returns_comments_in_created_order(db_session):
    user = create_test_user(db_session)
    post = create_test_post(db_session, user)

    first_comment = create_comment(
        db=db_session,
        post=post,
        user=user,
        content="첫 번째 댓글입니다.",
    )

    second_comment = create_comment(
        db=db_session,
        post=post,
        user=user,
        content="두 번째 댓글입니다.",
    )

    comments = get_comments_by_post(
        db=db_session,
        post=post,
    )

    assert len(comments) == 2
    assert comments[0].id == first_comment.id
    assert comments[1].id == second_comment.id


def test_get_comment_or_404_returns_comment(db_session):
    user = create_test_user(db_session)
    post = create_test_post(db_session, user)

    comment = create_comment(
        db=db_session,
        post=post,
        user=user,
        content="조회할 댓글입니다.",
    )

    found_comment = get_comment_or_404(
        db=db_session,
        comment_id=comment.id,
    )

    assert found_comment.id == comment.id
    assert found_comment.content == "조회할 댓글입니다."


def test_get_comment_or_404_raises_404_when_not_found(db_session):
    with pytest.raises(HTTPException) as exc_info:
        get_comment_or_404(
            db=db_session,
            comment_id=999999,
        )

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == "댓글을 찾을 수 없습니다."


def test_check_comment_owner_allows_owner(db_session):
    user = create_test_user(db_session)
    post = create_test_post(db_session, user)

    comment = create_comment(
        db=db_session,
        post=post,
        user=user,
        content="작성자 댓글입니다.",
    )

    check_comment_owner(comment, user)


def test_check_comment_owner_raises_403_for_non_owner(db_session):
    owner = create_test_user(db_session, username="owner")
    other_user = create_test_user(db_session, username="other")
    post = create_test_post(db_session, owner)

    comment = create_comment(
        db=db_session,
        post=post,
        user=owner,
        content="작성자 댓글입니다.",
    )

    with pytest.raises(HTTPException) as exc_info:
        check_comment_owner(comment, other_user)

    assert exc_info.value.status_code == 403
    assert exc_info.value.detail == "권한이 없습니다."


def test_delete_comment_deletes_comment(db_session):
    user = create_test_user(db_session)
    post = create_test_post(db_session, user)

    comment = create_comment(
        db=db_session,
        post=post,
        user=user,
        content="삭제할 댓글입니다.",
    )

    comment_id = comment.id

    delete_comment(
        db=db_session,
        comment=comment,
    )

    deleted_comment = (
        db_session.query(Comment)
        .filter(Comment.id == comment_id)
        .first()
    )

    assert deleted_comment is None

def test_update_comment_changes_updated_at(db_session):
    user = create_test_user(db_session)
    post = create_test_post(db_session, user)

    comment = create_comment(
        db=db_session,
        post=post,
        user=user,
        content="수정 전 댓글입니다.",
    )

    original_created_at = comment.created_at
    original_updated_at = comment.updated_at

    sleep(0.1)

    updated_comment = update_comment(
        db=db_session,
        comment=comment,
        content="수정 후 댓글입니다.",
    )

    assert updated_comment.content == "수정 후 댓글입니다."
    assert updated_comment.created_at == original_created_at
    assert updated_comment.updated_at > original_updated_at

def test_deleting_post_also_deletes_comments(db_session):
    user = create_test_user(db_session)
    post = create_test_post(db_session, user)

    comment = create_comment(
        db=db_session,
        post=post,
        user=user,
        content="게시글 삭제 시 같이 사라질 댓글입니다.",
    )

    post_id = post.id
    comment_id = comment.id

    db_session.delete(post)
    db_session.commit()

    deleted_post = db_session.query(Post).filter(Post.id == post_id).first()
    deleted_comment = (
        db_session.query(Comment)
        .filter(Comment.id == comment_id)
        .first()
    )

    assert deleted_post is None
    assert deleted_comment is None