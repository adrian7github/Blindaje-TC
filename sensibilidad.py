"""Sensibilidad de la carga DLP según OIEA, Diagnostic Radiology Physics, cap. 24."""
from math import fsum
from motor import CURVAS, espesor, evaluar, positivo

def comparar(proyecto, escala=1.0):
    if proyecto['active'] != 1:
        raise ValueError('Solo DLP por examen')
    puntos = evaluar(proyecto, escala)
    dosis = {a: fsum(float(n)*float(d) for _, f, n, d in proyecto['series'][1] if f == a)
             for a in ('Cabeza', 'Cuerpo')}
    curvas = CURVAS[int(proyecto['kv'])]
    salida = []
    for r in puntos:
        for nombre, h, c in [('NCRP 147', .09, .36), ('BIR · 0,30', .14, .30), ('BIR · 0,36', .14, .36)]:
            k = positivo((dosis['Cabeza']*h + dosis['Cuerpo']*c)*escala/1000/r['d']**2)
            b = min(1., r['P']/(r['T']*k))
            salida.append(dict(punto=r['punto'],escenario=nombre,K=k,B=b,
                delta_porcentaje=100*(k-r['K'])/r['K'],
                Pb_mm=espesor(b,curvas['Plomo']),concreto_mm=espesor(b,curvas['Concreto'])))
    return salida
