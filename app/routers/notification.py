from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_login
from app.models import User
from app.services.notification_service import(
    NotificationServiceError,
    get_notifications_by_recipient,
    mark_notifications_as_read
)
from app.templates import templates

router = APIRouter()

@router.get("/notifications", response_class=HTMLResponse)
def notification_list(
    request: Request,
    db: Session = Depends(get_db),
    current_user : User = Depends(require_login)
):
    pass