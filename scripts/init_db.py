"""crea las tablas en la BD configurada en DATABASE_URL.

para piloto/dev nomas. cuando vayamos a prod migrar a alembic.
"""
import asyncio

from cobranzas.db import get_engine
from cobranzas.models import Base


async def main() -> None:
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await engine.dispose()
    print("tablas creadas.")


if __name__ == "__main__":
    asyncio.run(main())
