import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from cobranzas.handlers import aplicar_evento
from cobranzas.models import Base, Cobranza, EventoKobra


@pytest.fixture
async def session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    Session = async_sessionmaker(engine, expire_on_commit=False)
    async with Session() as s:
        yield s

    await engine.dispose()


@pytest.fixture
async def cobranza_seed(session):
    c = Cobranza(
        conversation_id="7dea29ca",
        deudor_id="SR-2046-072",
        nombre="Sergio Castro",
        telefono="+56942949490",
        monto=89500,
        concepto="Cuota septiembre 2026",
        estado="iniciada",
    )
    session.add(c)
    await session.commit()
    return c


async def test_evento_cobrado_actualiza_estado(session, cobranza_seed):
    payload = {
        "evento": "cobrado",
        "conversation_id": "7dea29ca",
        "deudor_id": "SR-2046-072",
        "timestamp": "2026-06-09T13:35:42Z",
        "monto_cobrado": 89500,
    }
    await aplicar_evento(session, payload, "sha256=abc")

    refreshed = await session.get(Cobranza, "7dea29ca")
    assert refreshed.estado == "cobrada"
    assert refreshed.monto_cobrado == 89500
    assert refreshed.cobrado_at is not None


async def test_evento_no_responde(session, cobranza_seed):
    payload = {
        "evento": "no_responde",
        "conversation_id": "7dea29ca",
        "deudor_id": "SR-2046-072",
        "timestamp": "2026-06-09T15:00:00Z",
    }
    await aplicar_evento(session, payload, "sha256=def")

    refreshed = await session.get(Cobranza, "7dea29ca")
    assert refreshed.estado == "no_responde"


async def test_evento_para_cobranza_desconocida_no_falla(session):
    # webhook que llega de una cobranza que no creamos nosotros (ej bulk del
    # founder durante el demo). debe guardar el evento y no romper.
    payload = {
        "evento": "cancelado",
        "conversation_id": "deadbeef",
        "deudor_id": "X-X-X",
        "motivo": "error_carga",
    }
    await aplicar_evento(session, payload, "sha256=ghi")
    # no asserts sobre Cobranza — solo verificamos que no haya excepcion
