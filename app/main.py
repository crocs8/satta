from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import Base, engine
from app.routes.auth import router as auth_router
from app.routes.market import router as market_router
from app.routes.trading import router as trading_router
from app.routes.wallet import router as wallet_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)

app.include_router(auth_router)
app.include_router(market_router)
app.include_router(trading_router)
app.include_router(wallet_router)

static_path = Path(__file__).resolve().parent.parent / "static"
app.mount("/static", StaticFiles(directory=static_path), name="static")


@app.get("/")
def root():
    return FileResponse(static_path / "index.html")
