import logging

from fastapi import FastAPI

from . import __version__
from .webhooks import router as webhooks_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

app = FastAPI(title="cobranzas-piloto", version=__version__)
app.include_router(webhooks_router)


@app.get("/health")
async def health() -> dict:
    return {"ok": True}
