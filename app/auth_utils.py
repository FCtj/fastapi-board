from fastapi.responses import RedirectResponse

def redirect_login_if_nedded(current_user):
    if current_user is None:
        return RedirectResponse(url="/login", status_code=303)
    
    return None