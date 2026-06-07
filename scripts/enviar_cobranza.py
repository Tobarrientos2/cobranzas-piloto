"""manda una cobranza individual a kobra.

uso:
    python scripts/enviar_cobranza.py SR-2046-072 "Sergio Castro" +56942949490 89500 "Cuota septiembre 2026"
"""
import sys

from cobranzas.kobra_client import iniciar_cobranza


def main() -> int:
    if len(sys.argv) != 6:
        print(__doc__)
        return 2

    _, deudor_id, nombre, telefono, monto, concepto = sys.argv
    resp = iniciar_cobranza(deudor_id, nombre, telefono, int(monto), concepto)

    print(f"conversation_id: {resp['conversation_id']}")
    print(f"link_pago:       {resp['link_pago']}")
    print(f"primer_mensaje:  {resp['primer_mensaje']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
