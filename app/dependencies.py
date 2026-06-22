from fastapi import Request, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User

def get_current_user(
        request: Request,
        db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")

    if user_id is None:
        return None
    
    user = db.query(User).filter(User.id == user_id).first()

    return user

def require_login(
    request: Request,
    current_user: User | None = Depends(get_current_user)
):
    if current_user is None:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")
    
    return current_user
