import csv
import math
from datetime import datetime


def numero(valor):
    try:
        resultado = float(valor)
    except (ValueError, TypeError):
        return None
    return resultado if math.isfinite(resultado) else None


def importar(archivo, db):
    lector = csv.DictReader(archivo)
    if not {"date", "active_power", "temp"}.issubset(lector.fieldnames or []):
        raise ValueError("El CSV requiere las columnas date, active_power y temp.")
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS lecturas (fecha TEXT, minuto INTEGER, potencia REAL, temperatura REAL, PRIMARY KEY(fecha,minuto))")
        db.execute("DELETE FROM lecturas")
        for fila in lector:
            try:
                fecha = datetime.fromisoformat(fila["date"].strip())
            except (AttributeError, ValueError) as error:
                raise ValueError(f"Fecha inválida en la línea {lector.line_num}") from error
            potencia = numero(fila["active_power"])
            if potencia is not None and potencia < 0:
                potencia = None
            db.execute("""INSERT INTO lecturas VALUES (?, ?, ?, ?)
                          ON CONFLICT(fecha,minuto) DO UPDATE SET potencia=NULL, temperatura=NULL""",
                       (fecha.date().isoformat(), fecha.hour * 60 + fecha.minute,
                        potencia, numero(fila["temp"])))
        if not db.execute("SELECT 1 FROM lecturas LIMIT 1").fetchone():
            raise ValueError("El archivo solo contiene la cabecera.")


def consultar(db, fecha):
    return db.execute("SELECT minuto,potencia,temperatura FROM lecturas WHERE fecha=? ORDER BY minuto",
                      (fecha,)).fetchall()


def fechas_disponibles(db):
    return (fecha for fecha, in db.execute("SELECT DISTINCT fecha FROM lecturas ORDER BY fecha"))
