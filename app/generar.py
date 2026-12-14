import json
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import NamedTemporaryFile

from .consumo import resumir
from .repositorio import consultar, fechas_disponibles, importar


def generar(origen, destino):
    with origen.open(encoding="utf-8-sig", newline="") as archivo, closing(sqlite3.connect("")) as db:
        importar(archivo, db)
        temporal = None
        try:
            with NamedTemporaryFile(mode="w", encoding="utf-8", dir=destino.parent,
                                    delete=False) as salida:
                temporal = Path(salida.name)
                salida.write("{")
                for indice, fecha in enumerate(fechas_disponibles(db)):
                    filas = consultar(db, fecha)
                    potencia = [None] * 1440
                    for minuto, valor, _ in filas:
                        potencia[minuto] = valor
                    if indice:
                        salida.write(",")
                    salida.write(json.dumps(fecha) + ":")
                    json.dump([resumir(filas), potencia], salida, separators=(",", ":"), allow_nan=False)
                salida.write("}")
            temporal.replace(destino)
        finally:
            if temporal is not None:
                temporal.unlink(missing_ok=True)


if __name__ == "__main__":
    raiz = Path(__file__).resolve().parents[1]
    generar(raiz / "datos/energy_weather_raw_data.csv", raiz / "frontend/mediciones.json")
