from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.routers import admin, auth, departments, events, notifications, rooms, users
from app.application.errors import ApplicationError
from app.config.settings import get_settings

settings = get_settings()

openapi_tags = [
    {"name": "auth", "description": "Вход в систему"},
    {"name": "admin", "description": "Администрирование пользователей и ролей"},
    {"name": "departments", "description": "Подразделения"},
    {"name": "rooms-equipment", "description": "Аудитории, оборудование и правила доступа"},
    {"name": "events", "description": "Мероприятия, слоты, бронирования и очередь"},
    {"name": "notifications", "description": "Уведомления пользователей"},
    {"name": "users", "description": "Данные пользователя и роли в подразделениях"},
]

app = FastAPI(
    title=settings.app_name,
    description=settings.app_description,
    version=settings.app_version,
    docs_url=settings.api_docs_url,
    redoc_url=settings.api_redoc_url,
    openapi_url=settings.api_openapi_url,
    openapi_tags=openapi_tags,
    swagger_ui_parameters={
        "displayRequestDuration": True,
        "tryItOutEnabled": True,
    },
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIR = PROJECT_ROOT / "frontend"
FRONTEND_INDEX = FRONTEND_DIR / "index.html"

app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="frontend-static")

@app.exception_handler(ApplicationError)
async def application_error_handler(_: Request, exception: ApplicationError) -> JSONResponse:
    return JSONResponse(status_code=exception.status_code, content={"detail": exception.message})


@app.exception_handler(Exception)
async def unhandled_error_handler(_: Request, exception: Exception) -> JSONResponse:
    return JSONResponse(status_code=500, content={"detail": str(exception)})


app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(departments.router)
app.include_router(rooms.router)
app.include_router(events.router)
app.include_router(notifications.router)
app.include_router(users.router)


@app.get("/", include_in_schema=False)
@app.get("/login", include_in_schema=False)
@app.get("/dashboard", include_in_schema=False)
@app.get("/admin", include_in_schema=False)
async def serve_frontend() -> FileResponse:
    return FileResponse(FRONTEND_INDEX)
