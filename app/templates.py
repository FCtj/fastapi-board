from datetime import datetime
from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory="templates")

def datetime_format(value: datetime | None, format: str = "%Y-%m-%d %H:%M") -> str:
    if value is None:
        return ""
    
    return value.strftime(format)

templates.env.filters["datetime_format"] = datetime_format