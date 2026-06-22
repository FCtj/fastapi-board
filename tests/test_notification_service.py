import pytest

from app.models import Comment, Post, Notification, User
from app.services.notification_service import(
    create_mention_notifications,
    extract_mentioned_usernames
)

def create_test_user(
    db_session,
    username: str,
) -> User:
    user = User(
        username=username,
        password_hash="hashed-password",
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    return user

def create_test_post(db_session, user: User) -> Post:
    post = Post(
        title="테스트 게시글 제목",
        content="테스트 게시글 내용입니다.",
        user_id=user.id,
    )

    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)

    return post

def test_extract_mentioned_usernames_removes_duplicates():
    result = extract_mentioned_usernames(
        "안녕하세요 @alice @bob @alice 확인해주세요."
    )

    assert result == {"alice", "bob"}

def test_extract_mentioned_usernames_ignores_invalid_pattern():
    result = extract_mentioned_usernames(
        "@a @valid_user @user-name @한글 @abc123"
    )

    assert result == {"valid_user", "abc123"}

def test_create_mention_notifications(
    db_session,
):
    actor = create_test_user(db_session, "writer")
    recipient = create_test_user(db_session, "target")

    post = create_test_post(db_session, actor)

    comment = Comment(
        content="안녕하세요 @target 확인 부탁드립니다.",
        post_id=post.id,
        user_id=actor.id
    )

    db_session.add(comment)
    db_session.commit()
    db_session.refresh(comment)

    notifications = create_mention_notifications(
        db=db_session,
        comment=comment,
        actor=actor
    )

    assert len(notifications) == 1

    notification = notifications[0]

    assert notification.notification_type == "mention"
    assert notification.recipient_id == recipient.id
    assert notification.actor_id == actor.id
    assert notification.post_id == post.id
    assert notification.comment_id == comment.id
    assert notification.is_read is False

def test_create_mention_notifications_skips_self_mention(
    db_session,
):
    actor = create_test_user(db_session=db_session, username="writer")

    post = create_test_post(db_session, actor)

    comment = Comment(
        content="내가 나를 언급: @writer",
        post_id=post.id,
        user_id=actor.id
    )

    db_session.add(comment)
    db_session.commit()
    db_session.refresh(comment)

    notifications = create_mention_notifications(
        db=db_session,
        comment=comment,
        actor=actor,
    )

    assert notifications == []

    count = db_session.query(Notification).count()

    assert count == 0
