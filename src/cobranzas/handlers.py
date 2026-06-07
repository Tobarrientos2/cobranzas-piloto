import logging
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from .models import Cobranza, EventoKobra

log = logging.getLogger(__name__)


_ESTADO = {
    "cobrado": "cobrada",
    "acuerdo": "acuerdo",
    "no_responde": "no_responde",
    "cancelado": "cancelada",
}


async def aplicar_evento(session: AsyncSession, payload: dict, signature: str) -> None:
    conversation_id = payload["conversation_id"]
    evento = payload["evento"]

    cobranza = await session.get(Cobranza, conversation_id)
    if cobranza is None:
        # caso conocido: bulk del founder hizo cobranzas que no estan en nuestra
        # BD pero nos siguen llegando webhooks. logueamos y seguimos — no fallar
        # con 4xx porque kobra reintenta.
        log.warning("webhook para conversation_id desconocido", extra={"conversation_id": conversation_id, "evento": evento})
        session.add(EventoKobra(
            conversation_id=conversation_id,
            evento=evento,
            payload=payload,
            signature=signature,
        ))
        await session.commit()
        return

    cobranza.estado = _ESTADO.get(evento, evento)
    cobranza.actualizada_at = datetime.now(timezone.utc)

    if evento == "cobrado":
        ts = payload.get("timestamp", "").replace("Z", "+00:00")
        if ts:
            cobranza.cobrado_at = datetime.fromisoformat(ts)
        monto = payload.get("monto_cobrado")
        if monto is not None:
            cobranza.monto_cobrado = Decimal(str(monto))

    session.add(EventoKobra(
        conversation_id=conversation_id,
        evento=evento,
        payload=payload,
        signature=signature,
    ))
    await session.commit()
