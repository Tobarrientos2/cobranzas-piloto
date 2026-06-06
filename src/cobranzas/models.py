from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import JSON, DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class Cobranza(Base):
    __tablename__ = "cobranzas"

    conversation_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    deudor_id: Mapped[str] = mapped_column(String(64), index=True)
    nombre: Mapped[str] = mapped_column(String(200))
    telefono: Mapped[str] = mapped_column(String(20), index=True)
    monto: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    concepto: Mapped[str] = mapped_column(String(500))
    estado: Mapped[str] = mapped_column(String(40), default="iniciada", index=True)
    link_pago: Mapped[str | None] = mapped_column(String(500), nullable=True)
    cobrado_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    monto_cobrado: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    creada_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    actualizada_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )
    extra: Mapped[dict] = mapped_column("metadata", JSON, default=dict)

    eventos: Mapped[list["EventoKobra"]] = relationship(
        back_populates="cobranza", cascade="all, delete-orphan"
    )


class EventoKobra(Base):
    __tablename__ = "eventos_kobra"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    conversation_id: Mapped[str] = mapped_column(
        ForeignKey("cobranzas.conversation_id", ondelete="CASCADE"), index=True
    )
    evento: Mapped[str] = mapped_column(String(40))
    payload: Mapped[dict] = mapped_column(JSON)
    signature: Mapped[str] = mapped_column(String(200))
    recibido_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    cobranza: Mapped[Cobranza] = relationship(back_populates="eventos")
