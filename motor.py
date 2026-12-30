"""Verificación numérica del modelo nominal, NCRP 147 (2004), §5.6 y figs. A.2–A.3."""

from math import exp, fsum, isfinite, hypot, isclose

CURVAS = {
    120: {
        "Plomo": (2.246, 5.73, 0.547, 3.0),
        "Concreto": (0.0383, 0.0142, 0.658, 300.0),
    },
    140: {
        "Plomo": (2.009, 3.99, 0.342, 3.0),
        "Concreto": (0.0336, 0.0122, 0.519, 300.0),
    },
}


def verificar(ok, mensaje):
    if not ok:
        raise ValueError(mensaje)


def positivo(x, cero=False):
    v = float(x)
    verificar(
        isfinite(v) and (v >= 0 if cero else v > 0),
        "Revise magnitudes, signos y unidades.",
    )
    return v


def conteo(x):
    v = positivo(x)
    verificar(
        v.is_integer() and v <= 2**53 - 1, "Se requiere un recuento entero positivo."
    )
    return int(v)


def transmision(x, curva):
    a, b, g, limite = curva
    verificar(0 <= x <= limite, "Espesor fuera del intervalo gráfico.")
    # Forma directa. La búsqueda del espesor no utiliza la inversa analítica del HTML.
    return ((1 + b / a) * exp(a * g * x) - b / a) ** (-1 / g) if x else 1.0


def espesor(B, curva):
    verificar(0 < B <= 1, "Transmisión no válida.")
    if B == 1:
        return 0.0
    lo, hi = 0.0, curva[3]
    if transmision(hi, curva) > B:
        return None
    for _ in range(65):
        medio = (lo + hi) / 2
        if transmision(medio, curva) > B:
            lo = medio
        else:
            hi = medio
    return hi


def carga(ruta, fila):
    nombre, fantoma, n, *v = fila
    verificar(
        nombre.strip() and fantoma in ("Cabeza", "Cuerpo"), "Revise el protocolo."
    )
    k = {"Cabeza": 0.00009, "Cuerpo": 0.0003}[fantoma]
    if ruta == 0:
        longitud, pitch, mas, indice = map(positivo, v[:4])
        return conteo(n) * longitud * mas * indice * k / pitch
    verificar(ruta == 1, "Método de carga no válido.")
    return conteo(n) * positivo(v[0]) * k * (1.2 if fantoma == "Cuerpo" else 1.0)


def mapa(fila, lectura, kv):
    nombre, n, ref, real, tension = fila
    verificar(nombre.strip() and float(tension) == kv, "Mapa o tensión incompatible.")
    return positivo(lectura) * 0.001 * conteo(n) * positivo(real) / positivo(ref)


def distancia(geo, pared):
    verificar(len(geo) == 20, "Abra el plano anterior en la calculadora y complete las medidas de cada planta.")
    w, h, alto, x, y, z, r, u, v, bajo, sup, inf, arriba, abajo, *esp = [
        positivo(n, True) for n in geo
    ]
    verificar(sup > 0 and inf > 0 and bajo > abajo, "Revise losas y altura libre inferior.")
    a, b, c, d, puerta, ventana = [r + e for e in esp]
    verificar(
        0 < x < w and 0 < y < h and 0 < z < alto and 0 < u < w and 0 < v < h,
        "Revise las posiciones del plano.",
    )
    verificar(pared in list("01234567"), "Barrera desconocida.")
    return [
        y + a,
        w - x + b,
        h - y + c,
        x + d,
        hypot(u - x, h + puerta - y),
        hypot(w + ventana - x, v - y),
        alto + sup - z + arriba,
        z + inf + bajo - abajo,
    ][int(pared)]


def evaluar(p, factor=1.0):
    verificar(
        p["format"] in ("TC07", "TC08", "TC09"), "Formato de proyecto no admitido."
    )
    ruta = p["active"]
    kv = float(p["kv"])
    verificar(ruta in (0, 1, 2) and kv in CURVAS, "Método o tensión no admitidos.")
    series, puntos = p["series"][ruta], p["sites"][int(ruta == 2)]
    verificar(series and puntos, "Faltan protocolos o barreras.")
    curvas, resultados = CURVAS[kv], []
    k1 = fsum(carga(ruta, f) for f in series) if ruta != 2 else None
    for pared, fila in puntos:
        nombre, d, t, objetivo, mat, x, *lecturas = fila
        d, t, objetivo, x = (
            positivo(d),
            positivo(t),
            positivo(objetivo),
            positivo(x, True),
        )
        verificar(
            nombre.strip() and t <= 1 and mat in curvas,
            "Revise nombre, ocupación y material.",
        )
        if pared is not None:
            verificar(
                ruta != 2 and isclose(d, distancia(p["geom"], pared), rel_tol=1e-12),
                "La distancia guardada difiere del plano. Vuelva a guardar el proyecto.",
            )
        if ruta == 2:
            verificar(len(lecturas) == len(series), "Lecturas incompletas.")
            kerma = fsum(mapa(a, b, kv) for a, b in zip(series, lecturas))
        else:
            kerma = k1 / d**2
        kerma = positivo(kerma * positivo(factor))
        B = min(1.0, objetivo / positivo(t * kerma))
        # El kerma con el espesor del extremo es una cota superior.
        usado = min(x, curvas[mat][3])
        residuo = positivo(t * kerma * transmision(usado, curvas[mat]))
        supera = None if x == 0 or (x > usado and residuo > objetivo) else residuo > objetivo
        resultados.append(
            dict(
                punto=nombre,
                d=d,
                T=t,
                P=objetivo,
                K=kerma,
                B=B,
                Pb=espesor(B, curvas["Plomo"]),
                concreto=espesor(B, curvas["Concreto"]),
                existente=mat,
                mm=x,
                residual=residuo,
                mm_evaluados=usado,
                cota=x > usado,
                supera=supera,
                estado=("Sin evaluar" if not x else "Requiere verificación adicional"
                        if supera is None else "No cumple P" if supera else "Cumple P"),
            )
        )
    for fila in resultados:
        fila["mortero"] = ladrillo(p.get("mortarData", ["","","120",""]), kv, fila["B"])
        fila["ladrillo"] = ladrillo(p.get("brickData", ["","","120",""]), kv, fila["B"])
    return resultados


def ladrillo(datos, kv, B):
    """Interpolación entre puntos de la curva declarada, sin extrapolación."""
    from math import log10
    import re
    mat, fuente, tension, texto = (x.strip() for x in datos)
    if not (mat or fuente or texto):
        return 'Sin datos'
    if not mat or not fuente or tension != str(int(kv)):
        return 'Revisar curva'
    pares = []
    for par in texto.split():
        partes = par.split('/')
        if len(partes)!=2 or not all(re.fullmatch(r'(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][-+]?[0-9]+)?', v) for v in partes):
            return 'Revisar curva'
        x,b = map(float, partes)
        if not isfinite(x) or not 0 < b <= 1 or (x==0 and b!=1):
            return 'Revisar curva'
        pares.append((x,b))
    pares.sort()
    if len(pares)<2 or any(x>=y or a<=b for (x,a),(y,b) in zip(pares,pares[1:])):
        return 'Revisar curva'
    if B==1:
        return 0.
    for x,a in pares:
        if B==a:
            return x
    for (x,a),(y,b) in zip(pares,pares[1:]):
        if b<B<a:
            den=log10(a)-log10(b)
            if den<=0:
                return 'Revisar curva'
            w=(log10(B)-log10(b))/den
            return w*x+(1-w)*y
    return 'Fuera de intervalo'
