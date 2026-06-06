from kobra import Kobra
from kobra.api.cobranzas import (
    cancelar_cobranza_api_sdk_cobranzas_conversation_id_cancelar_post as _cancelar,
    iniciar_cobranza_api_sdk_cobranzas_post as _iniciar,
    iniciar_cobranzas_bulk_api_sdk_cobranzas_bulk_post as _bulk,
    obtener_cobranza_api_sdk_cobranzas_conversation_id_get as _obtener,
)
from kobra.models import CancelarCobranzaRequest, CobranzasBulkRequest, IniciarCobranzaRequest

from .config import get_settings

_client = Kobra(api_key=get_settings().kobra_api_key)


def iniciar_cobranza(deudor_id: str, nombre: str, telefono: str, monto: int, concepto: str) -> dict:
    body = IniciarCobranzaRequest(
        deudor_id=deudor_id,
        nombre=nombre,
        telefono=telefono,
        monto=monto,
        concepto=concepto,
    )
    resp = _iniciar.sync(client=_client, body=body)
    # v0.5.x — todavia hay que pasar por additional_properties.
    # cuando salga v0.6.0 reemplazar por .conversation_id directo.
    return dict(resp.additional_properties)


def iniciar_bulk(items: list[dict]) -> dict:
    body = CobranzasBulkRequest(
        cobranzas=[IniciarCobranzaRequest(**i) for i in items],
    )
    resp = _bulk.sync(client=_client, body=body)
    return dict(resp.additional_properties)


def obtener_cobranza(conversation_id: str) -> dict:
    resp = _obtener.sync(client=_client, conversation_id=conversation_id)
    return dict(resp.additional_properties)


def cancelar_cobranza(conversation_id: str, motivo: str) -> dict:
    body = CancelarCobranzaRequest(motivo=motivo)
    resp = _cancelar.sync(client=_client, conversation_id=conversation_id, body=body)
    return dict(resp.additional_properties)
