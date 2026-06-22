import logging

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import User
from app.security import hash_password, verify_password

logger = logging.getLogger(__name__)

class DuplicateUsernameError(Exception):
    pass

def get_user_by_username(db: Session, username: str) -> User | None:
    return db.query(User).filter(User.username == username).first()

def create_user(db: Session, username: str, password: str) -> User:
    user = User(
        username=username,
        password_hash=hash_password(password)
    )
    try:
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    except IntegrityError:
        db.rollback()
        logger.info("Duplicate username attempted: %s", username)
        raise DuplicateUsernameError()

def authenticate_user(db: Session, username: str, password: str) -> User | None:
    user = get_user_by_username(db, username)

    if user is None:
        return None
    if not verify_password(password, user.password_hash):
        return None
    
    return user