"""OIEA, Diagnostic Radiology Physics, cap. 24, fig. 24.5, pp. 657-658.
La referencia publicada de K se comprueba en B. El resto son regresiones
analíticas bajo los supuestos ilustrativos del caso 4.
"""
import json
from pathlib import Path
import unittest
from motor import evaluar

class PuntosOIEA(unittest.TestCase):
    def setUp(self):
        self.p = json.loads(Path(__file__).with_name("caso4.json").read_text(encoding="utf8"))

    def test_kerma_control(self):
        self.assertAlmostEqual(evaluar(self.p)[1]["K"], 1.64, delta=.005)

    def test_cinco_puntos(self):
        for factor in (1, 2):
            puntos = evaluar(self.p, factor)
            self.assertEqual(len(puntos), 5)
            for i, d in enumerate((2.5, 4.5, 6.5, 4., 3.5)):
                with self.subTest(punto=i, factor=factor):
                    r = puntos[i]
                    t = .125 if i == 4 else 1.
                    k = 33.264 * factor / d**2
                    self.assertEqual(r["d"], d)
                    self.assertEqual(r["T"], t)
                    self.assertAlmostEqual(r["K"], k, places=11)
                    self.assertAlmostEqual(r["B"], .02/(k*t), places=11)
                    for material in ("Pb", "concreto"):
                        self.assertGreater(r[material], 0)

    def test_ocupacion_pasillo(self):
        antes = evaluar(self.p)[4]
        self.p["sites"][0][4][1][2] = "1"
        despues = evaluar(self.p)[4]
        self.assertEqual(antes["K"], despues["K"])
        self.assertAlmostEqual(antes["B"], 8*despues["B"])
        self.assertGreater(despues["Pb"], antes["Pb"])
        self.assertGreater(despues["concreto"], antes["concreto"])
