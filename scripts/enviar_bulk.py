"""manda varias cobranzas a kobra leyendo un csv.

pensado para los vencimientos de fin de mes — esperan ~800 filas/mes en
regimen pleno, segun lo que charlamos en el kickoff.

columnas esperadas: deudor_id, nombre, telefono, monto, concepto.
telefono en formato E.164 (con +56...).

uso:
    python scripts/enviar_bulk.py data/cartera_ejemplo.csv
"""
import csv
import sys
from pathlib import Path

from cobranzas.kobra_client import iniciar_bulk


def parse_csv(path: Path) -> list[dict]:
    # OJO encoding — si el sheet viene de excel chileno probablemente sea
    # latin1 / cp1252. el dev de turno que ajuste si el utf-8 explota.
    items = []
    with path.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, start=2):  # +1 por header
            try:
                items.append({
                    "deudor_id": row["deudor_id"].strip(),
                    "nombre": row["nombre"].strip(),
                    "telefono": row["telefono"].strip(),
                    "monto": int(row["monto"]),
                    "concepto": row["concepto"].strip(),
                })
            except (KeyError, ValueError) as e:
                print(f"fila {i} malformada, salto: {e}", file=sys.stderr)
    return items


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2

    items = parse_csv(Path(sys.argv[1]))
    if not items:
        print("nada para enviar.", file=sys.stderr)
        return 1

    print(f"enviando {len(items)} cobranzas...")
    resp = iniciar_bulk(items)
    print(f"iniciadas:  {resp.get('iniciadas')}")
    print(f"duplicadas: {resp.get('duplicadas')}")
    print(f"errores:    {resp.get('errores')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
