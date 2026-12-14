import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from app.consumo import resumir
from app.generar import generar


class ConsumoTest(unittest.TestCase):
    def test_busqueda_equivale_a_suma_directa(self):
        serie = [(m * m + 7) % 389 for m in range(1440)]
        ventanas = [sum(serie[i:i + 30]) for i in range(1411)]
        inicio, energia, validos, temperatura = resumir(
            (m, w, 20) for m, w in enumerate(serie)
        )
        self.assertEqual(inicio, ventanas.index(max(ventanas)))
        self.assertAlmostEqual(energia, max(ventanas) / 60000)
        self.assertEqual((validos, temperatura), (1440, 20))

    def test_empate_y_tramos_interrumpidos(self):
        self.assertEqual(resumir((m, 2000, 20) for m in range(1440)), (0, 1, 1440, 20))
        self.assertEqual(resumir((m, 2000, 20) for m in range(41) if m != 20),
                         (None, None, 40, None))

    def test_publicacion_duplicados_y_carga_fallida(self):
        with TemporaryDirectory() as carpeta:
            csv = Path(carpeta) / "entrada.csv"
            salida = Path(carpeta) / "mediciones.json"
            cabecera = "date,active_power,temp\n"
            filas = [f"2024-01-01 00:{m:02},2000,20\n" for m in range(30)]
            csv.write_text(cabecera + "".join(filas) + filas[-1])
            generar(csv, salida)
            publicado = salida.read_text()
            datos = json.loads(publicado)
            resumen, serie = datos["2024-01-01"]
            self.assertEqual(resumen, [None, None, 29, None])
            self.assertEqual(len(serie), 1440)
            self.assertIsNone(serie[29])
            csv.write_text(cabecera + "fecha-invalida,0,0\n")
            with self.assertRaises(ValueError):
                generar(csv, salida)
            self.assertEqual(salida.read_text(), publicado)
