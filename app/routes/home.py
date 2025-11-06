from fastapi import APIRouter
from fastapi.responses import HTMLResponse
import os

router = APIRouter()

@router.get("/", response_class=HTMLResponse)
async def home():
    """
    Render the main dashboard page.
    The HTML file is stored under app/templates/index.html.
    """
    html_path = os.path.join("app", "templates", "index.html")

    if not os.path.exists(html_path):
        return HTMLResponse(
            "<h1>Template missing</h1><p>Please add app/templates/index.html</p>", status_code=500
        )

    with open(html_path, "r", encoding="utf-8") as f:
        html_content = f.read()

    return HTMLResponse(content=html_content)
