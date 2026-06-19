from time import sleep

import pytest
from fastapi import HTTPException

from app.models import Post, User
from app.services.board_service import (
    BoardServiceError,
    check_post_owner,
    create_post,
    delete_post,
    get_post_or_404,
    get_posts,
    update_post,
)


def test_update_post_changes_updated_at(db_session):
    user = User(
        username="serviceuser",
        password_hash="hashed-password",
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    post = Post(
        title="기존 제목",
        content="기존 내용입니다.",
        user_id=user.id,
    )

    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)

    original_created_at = post.created_at
    original_updated_at = post.updated_at

    sleep(0.01)

    updated_post = update_post(
        db=db_session,
        post=post,
        title="수정된 제목",
        content="수정된 내용입니다.",
    )

    assert updated_post.title == "수정된 제목"
    assert updated_post.content == "수정된 내용입니다."
    assert updated_post.created_at == original_created_at
    assert updated_post.updated_at >= original_updated_at

def test_get_posts_orders_by_latest_created_at(db_session):
    user = User(
        username="orderuser",
        password_hash="hashed-password"
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    old_post = Post(
        title="오래된 글",
        content="오래된 내용입니다.",
        user_id=user.id,
    )

    db_session.add(old_post)
    db_session.commit()
    db_session.refresh(old_post)

    sleep(0.1)

    new_post = Post(
        title="최신 글",
        content="최신 내용입니다.",
        user_id=user.id,
    )

    db_session.add(new_post)
    db_session.commit()
    db_session.refresh(new_post)

    result = get_posts(
        db=db_session,
        keyword="",
        page=1,
        page_size=10,
    )

    posts = result["posts"]

    assert posts[0].id == new_post.id
    assert posts[1].id == old_post.id
    

def test_create_post_creates_post(db_session):
    user = User(
        username="createuser",
        password_hash="hashed-password",
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    post = create_post(
        db=db_session,
        title="생성된 제목",
        content="생성된 내용입니다.",
        user=user,
    )

    assert post.id is not None
    assert post.title == "생성된 제목"
    assert post.content == "생성된 내용입니다."
    assert post.user_id == user.id
    assert post.created_at is not None
    assert post.updated_at is not None


def test_get_post_or_404_returns_post(db_session):
    user = User(
        username="finduser",
        password_hash="hashed-password",
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    post = create_post(
        db=db_session,
        title="조회 제목",
        content="조회 내용입니다.",
        user=user,
    )

    found_post = get_post_or_404(db_session, post.id)

    assert found_post.id == post.id
    assert found_post.title == "조회 제목"

def test_get_post_or_404_raises_404_when_post_not_found(db_session):
    with pytest.raises(HTTPException) as exc_info:
        get_post_or_404(db_session, 999999)

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == "게시글을 찾을 수 없습니다."

def test_check_post_owner_allows_owner(db_session):
    user = User(
        username="owneruser",
        password_hash="hashed-password",
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    post = create_post(
        db=db_session,
        title="작성자 글",
        content="작성자 내용입니다.",
        user=user,
    )

    check_post_owner(post, user)

def test_check_post_owner_raises_403_for_non_owner(db_session):
    owner = User(
        username="owneruser",
        password_hash="hashed-password",
    )

    other_user = User(
        username="otheruser",
        password_hash="hashed-password",
    )

    db_session.add_all([owner, other_user])
    db_session.commit()
    db_session.refresh(owner)
    db_session.refresh(other_user)

    post = create_post(
        db=db_session,
        title="작성자 글",
        content="작성자 내용입니다.",
        user=owner,
    )

    with pytest.raises(HTTPException) as exc_info:
        check_post_owner(post, other_user)

    assert exc_info.value.status_code == 403
    assert exc_info.value.detail == "권한이 없습니다."

def test_delete_post_deletes_post(db_session):
    user = User(
        username="deleteuser",
        password_hash="hased-password"
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    post = create_post(
        db=db_session,
        title="삭제할 글",
        content="삭제할 내용입니다.",
        user=user
    )
    post_id = post.id

    delete_post(
        db=db_session,
        post=post
    )

    deleted_post = db_session.query(Post).filter(Post.id == post_id).first()

    assert deleted_post is None
