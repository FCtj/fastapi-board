import logging
import re

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models import Comment, Notification, User

logger = logging.getLogger(__name__)

# MENTION_PATTERN = re.compile(r"@([A-Za-z0-9_]{2,50})")

MENTION_PATTERN = re.compile(
    r"(?<![A-Za-z0-9_])@([A-Za-z0-9_]{2,50})(?![A-Za-z0-9_-])"
)

class NotificationServiceError(Exception):
    pass

def extract_mentioned_usernames(content: str) -> set[str]:
    """
    댓글 본문에서 @username 형식의 사용자명을 중복 없이 추출한다.
    
    예:
    '@alice @bob @alice' -> {'alice', 'bob'}
    """
    return set(MENTION_PATTERN.findall(content))

def create_mention_notifications(
    db: Session,
    *,
    comment: Comment,
    actor: User,
) -> list[Notification]:
    """
    댓글 내용의 @username을 분석하여 언급 알림을 생성한다.

    - 존재하는 사용자만 알림 생성
    - 자기 자신 언급은 제외
    - 동일 사용자 중복 언급은 1건만 생성
    """
    usernames = extract_mentioned_usernames(comment.content)

    if not usernames:
        return []
    
    recipients = (
        db.query(User)
        .filter(User.username.in_(usernames))
        .all()
    )

    notifications: list[Notification] = []

    try:
        for recipient in recipients:
            if recipient.id == actor.id:
                continue

            notification = Notification(
                notification_type="mention",
                recipient_id=recipient.id,
                actor_id=actor.id,
                post_id=comment.post_id,
                comment_id=comment.id
            )

            db.add(notification)
            notifications.append(notification)
        
        db.commit()

        for notification in notifications:
            db.refresh(notification)
        return notifications
    except SQLAlchemyError:
        db.rollback()
        logger.exception(
            "Failed to create mention notifications. comment_id=%s actor_id=%s",
            comment.id,
            actor.id,
        )
        raise NotificationServiceError(
            "언급 알림 생성 중 오류가 발생했습니다."
        )

def get_unread_notification_count(
    db:Session,
    user: User,
) -> int:
    return (
        db.query(Notification)
        .filter(
            Notification.recipient_id == user.id,
            Notification.is_read.is_(False)
        )
        .count()
    )

def get_notifications_by_recipient(
    db: Session,
    user: User
) -> list[Notification]:
    return (
        db.query(Notification)
        .filter(Notification.recipient_id == user.id)
        .order_by(Notification.created_at.desc(), Notification.id.desc())
        .all()
    )

def mark_notifications_as_read(
    db: Session,
    user: User,
) -> None:
    try:
        (
            db.query(Notification)
            .filter(
                Notification.recipient_id == user.id,
                Notification.is_read.is_(False)
            )
            .update(
                {Notification.is_read: True},
                synchronize_session=False
            )
        )

        db.commit()
    except SQLAlchemyError:
        db.rollback()
        logger.exception(
            "Faild to mark notifications as read. user_id=%s",
            user.id 
        )
        raise NotificationServiceError("알림 읽음 처리 중 오류가 발생했습니다.")