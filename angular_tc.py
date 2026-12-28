"""Sensibilidad angular para comparación, sin alterar el diseño nominal."""
from motor import evaluar, CURVAS, espesor, positivo
from math import fsum

def sectores(p, escala=1.):
    if p["active"] != 1:
        raise ValueError("Solo DLP por examen")
    filas = evaluar(p, escala)
    curvas = CURVAS[int(p["kv"])]
    cabeza, cuerpo = [fsum(float(n)*float(d) for _,a,n,d in p["series"][1] if a==tipo)
                      for tipo in ("Cabeza","Cuerpo")]
    resultados = []
    for r in filas:
        for zona,h,c in [("Frontal",.14,.36),("Posterior",.14,.30),("Gantry",.014,.04)]:
            k = positivo((h*cabeza+c*cuerpo)*escala/(1000*r["d"]**2))
            b = min(1., r["P"]/(r["T"]*k))
            resultados.append(dict(punto=r["punto"],sector=zona,cabeza=h,cuerpo=c,
                K=k,B=b,Pb=espesor(b,curvas["Plomo"]),concreto=espesor(b,curvas["Concreto"])))
    return resultados
