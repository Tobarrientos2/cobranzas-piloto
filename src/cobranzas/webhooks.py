import logging

from fastapi import APIRouter, Depends, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession

from .config import get_settings
from .db import get_session
from .handlers import aplicar_evento
from .verify import verify_signature

router = APIRouter(prefix="/webhooks", tags=["webhooks"])
log = logging.getLogger(__name__)


@router.post("/kobra")
async def kobra_webhook(
    request: Request,
    x_kobra_signature: str = Header(..., alias="X-Kobra-Signature"),
    x_kobra_event: str = Header(..., alias="X-Kobra-Event"),
    session: AsyncSession = Depends(get_session),
) -> dict:
    body = await request.body()
    secret = get_settings().kobra_signing_secret

    if not verify_signature(body, x_kobra_signature, secret):
        # 200 silencioso a proposito — si era ataque no le damos info, y si
        # era nuestro propio bug de rotacion de secret, kobra no se cuelga
        # reintentando. el counter de "firma invalida" se monitorea aparte.
        log.warning("firma invalida — descarto", extra={"evento": x_kobra_event})
        return {"ok": True}

    payload = await request.json()
    await aplicar_evento(session, payload, x_kobra_signature)
    log.info("evento procesado", extra={"evento": x_kobra_event, "conversation_id": payload.get("conversation_id")})
    return {"ok": True}
