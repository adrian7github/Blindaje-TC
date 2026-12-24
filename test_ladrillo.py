import unittest
from motor import ladrillo
class Ladrillo(unittest.TestCase):
    def test_intervalo(self):
        datos=['simulación','sintético','120','10/0.1 30/0.001']
        for b,x in [(1,0),(.1,10),(.01,20),(.001,30)]:
            self.assertAlmostEqual(ladrillo(datos,120,b),x)
        for b in [.2,.0001]:
            self.assertEqual(ladrillo(datos,120,b),'Fuera de intervalo')
        self.assertEqual(ladrillo(datos,140,.01),'Revisar curva')
        for par in ['10/0.1 10/0.01','10/0.1 20/0.2','10/0 30/0.001']:
            self.assertEqual(ladrillo(datos[:3]+[par],120,.01),'Revisar curva')
