from fastapi import Request

def set_flash(request: Request, message: str, category: str = "success") -> None:
    request.session["flash"] = {
        "message": message,
        "category": category
    }

def get_flash(request: Request):
    return request.session.pop("flash", None)
