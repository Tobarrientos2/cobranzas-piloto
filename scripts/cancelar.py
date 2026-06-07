"""cancela una cobranza activa.

motivos validos (los exige kobra): deuda_disputada, deudor_fallecido,
error_carga, otro, pago_externo_verificado.

uso:
    python scripts/cancelar.py 7dea29ca pago_externo_verificado
"""
import sys

from cobranzas.kobra_client import cancelar_cobranza


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2

    _, conv_id, motivo = sys.argv
    resp = cancelar_cobranza(conv_id, motivo)
    print(resp)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
