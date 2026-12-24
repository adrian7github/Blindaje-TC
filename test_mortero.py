from test_motor import caso
from motor import evaluar
import unittest
class Mortero(unittest.TestCase):
    def test_dos_curvas(self):
        p=caso(1)
        p['sites'][0][0][1][3]='0.05124'
        p['mortarData']=['M','sim','120','5/0.1 15/0.001']
        p['brickData']=['L','sim','120','10/0.1 30/0.001']
        r=evaluar(p)[0]
        self.assertAlmostEqual(r['mortero'],10)
        self.assertAlmostEqual(r['ladrillo'],20)
