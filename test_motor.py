"""Casos de control publicados, límites del modelo y validación de entradas."""

import unittest
import json
from pathlib import Path
from motor import evaluar, espesor, transmision, CURVAS


def caso(i):
    return json.loads(
        Path(__file__).with_name(f"caso{i}.json").read_text(encoding="utf8")
    )


class Pruebas(unittest.TestCase):
    def test_ctdi(self):
        p = evaluar(caso(0))[0]
        self.assertAlmostEqual(p["K"], 3.1, delta=0.05)
        self.assertAlmostEqual(p["Pb"], 1.3, delta=0.05)
        self.assertAlmostEqual(p["K"], 27.8168 / 9, places=12)

    def test_dlp(self):
        p = evaluar(caso(1))[0]
        self.assertAlmostEqual(p["K"], 5.124, places=12)
        self.assertAlmostEqual(p["Pb"], 1.5, delta=0.05)
        self.assertAlmostEqual(p["B"], 0.0039, delta=0.00005)

    def test_oiea(self):
        p = evaluar(caso(3))[0]
        self.assertAlmostEqual(p["K"], 1.64, delta=0.005)

    def test_mapa(self):
        p = caso(2)
        p["sites"][1][0][1][1] = "6"
        self.assertAlmostEqual(evaluar(p)[0]["K"], 3.0)

    def test_sin_blindaje(self):
        p = evaluar(caso(0), 0.001)[0]
        self.assertEqual((p["B"], p["Pb"], p["concreto"]), (1, 0, 0))

    def test_limites_curvas(self):
        for curvas in CURVAS.values():
            for c in curvas.values():
                b = transmision(c[3], c)
                self.assertAlmostEqual(espesor(b, c), c[3])
                self.assertIsNone(espesor(0.99 * b, c))

    def test_espesor_real(self):
        p = caso(1)
        for esp, supera in [("1.5", True), ("1.6", False)]:
            p["sites"][0][0][1][5] = esp
            self.assertEqual(evaluar(p)[0]["supera"], supera)

    def test_distancia(self):
        p = caso(0)
        k = evaluar(p)[0]["K"]
        p["sites"][0][0][1][1] = "6"
        self.assertAlmostEqual(k / 4, evaluar(p)[0]["K"])

    def test_ocupacion(self):
        p = caso(0)
        res = evaluar(p)[0]
        p["sites"][0][0][1][2] = "0.5"
        self.assertAlmostEqual(2 * res["B"], evaluar(p)[0]["B"])

    def test_rechazo(self):
        for index, x in [
            (1, "0"),
            (1, "nan"),
            (2, "1.1"),
            (2, "0"),
            (3, "-1"),
            (5, "-1"),
            (5, "inf"),
        ]:
            p = caso(0)
            p["sites"][0][0][1][index] = x
            with self.assertRaises(ValueError):
                evaluar(p)

    def test_barrera_gruesa(self):
        for material, instalado, extremo in [
            ("Plomo", 3.2, 3), ("Plomo", 4, 3), ("Plomo", 10, 3),
            ("Concreto", 1000, 300)
        ]:
            p = caso(0)
            fila = p["sites"][0][0][1]
            fila[4:6] = [material, str(instalado)]
            r = evaluar(p)[0]
            self.assertEqual((r["mm"], r["mm_evaluados"]), (instalado, extremo))
            self.assertTrue(r["cota"])
            self.assertEqual(r["estado"], "Cumple P")
            fila[3] = "1e-10"
            r = evaluar(p)[0]
            self.assertIsNone(r["supera"])
            self.assertEqual(r["estado"], "Requiere verificación adicional")

    def test_pitch(self):
        p = caso(0)
        p["series"][0][0][4] = "0"
        with self.assertRaises(ValueError):
            evaluar(p)

    def test_tension_mapa(self):
        p = caso(2)
        p["kv"] = "140"
        with self.assertRaises(ValueError):
            evaluar(p)

    def test_incoherencia_plano(self):
        p = caso(1)
        p["sites"][0][0][0] = "1"
        with self.assertRaises(ValueError):
            evaluar(p)


if __name__ == "__main__":
    unittest.main()
