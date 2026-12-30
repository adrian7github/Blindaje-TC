"""Aplicación local de contraste para los proyectos del calculador HTML."""

from pathlib import Path
import json
import streamlit as st
from motor import evaluar

ROOT = Path(__file__).parent
st.set_page_config(page_title="CALC-TC - Blindajes en tomografía", layout="wide")
st.markdown("""<style>
.block-container {padding-top: 3.4rem; padding-bottom: 1rem}
div.stButton > button, div.stDownloadButton > button {
  border: 1px solid #aaa; border-bottom: 3px solid #898e95; border-radius: 12px;
  box-shadow: 0 4px 9px rgba(0,0,0,.12);
}
</style>""",unsafe_allow_html=True)
st.title("Blindajes en tomografía computarizada")
from streamlit.components.v1 import declare_component

def registrar_visita():
    """Solo se conserva el total. Cada sesión de Streamlit cuenta una vez."""
    import sqlite3
    from contextlib import closing
    from http.client import HTTPException
    from urllib.request import Request, urlopen

    clave = "visitas_calc_tc"
    if clave in st.session_state:
        return st.session_state[clave]
    remoto = 0
    try:
        url = "https://countapi.mileshilliard.com/api/v1/hit/calc_tc_blindaje_tc_streamlit_20261230"
        req = Request(url, headers={"User-Agent": "CALC-TC/1.0", "Accept": "application/json"})
        with urlopen(req, timeout=5) as respuesta:
            valor = int(json.loads(respuesta.read(2048))["value"])
        if 0 < valor < 2**63 - 1:
            remoto = valor
    except (OSError, HTTPException, ValueError, TypeError, KeyError, OverflowError) as error:
        print("Contador", type(error).__name__, getattr(error, "code", ""))
    total = remoto
    try:
        with closing(sqlite3.connect(Path.home() / ".calc_tc_visitas.sqlite")) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS contador (id INTEGER PRIMARY KEY, total INTEGER NOT NULL)")
            db.execute("INSERT OR IGNORE INTO contador VALUES (1, 0)")
            db.execute("UPDATE contador SET total = max(total + 1, ?) WHERE id = 1", (remoto,))
            total = db.execute("SELECT total FROM contador WHERE id = 1").fetchone()[0]
    except (sqlite3.Error, OSError):
        pass
    st.session_state[clave] = (total, bool(remoto))
    return st.session_state[clave]


visitas = st.empty()

editor = declare_component("editor_tc", path=str(ROOT / "editor"))
revision = st.query_params.get("revision") == "1"
enviado = editor(key="tc", default=None, revision=revision)
if not revision:
    total, remoto = registrar_visita()
    if total:
        etiqueta = "Visitas acumuladas" if remoto else "Visitas registradas en este servidor"
        visitas.caption(f"{etiqueta}: {total:,}".replace(",", "."))
    else:
        visitas.caption("Contador de visitas temporalmente no disponible")
if revision:
    st.header("Revisión numérica independiente")
    st.caption(
        "La revisión usa una copia. Los cambios posteriores requieren un nuevo envío desde la calculadora."
    )
    enviado = (
        enviado if enviado and st.checkbox("Usar el último envío", value=True) else None
    )
    if enviado:
        st.success(
            "Proyecto recibido desde la calculadora. Tiene prioridad sobre el ejemplo y el archivo."
        )
    st.header("Proyecto")
    archivo = st.file_uploader(
        "Abrir JSON del calculador", type="json", disabled=bool(enviado)
    )
    casos = [
        "CTDI₁₀₀ — NCRP 147",
        "DLP — NCRP 147",
        "Mapa manual — simulación",
        "DLP — OIEA, punto B",
        "DLP — OIEA, cinco puntos A–E",
    ]
    caso = st.selectbox("Ejemplo", casos, disabled=bool(enviado) or archivo is not None)
    factor = st.slider("Carga respecto al registro (%)", 10, 300, 100, 5)
    st.caption(
        "100 % reproduce el registro. El factor modifica la carga de todas las filas durante esta consulta."
    )
    st.download_button(
        "Obtener calculadora HTML",
        (ROOT / "Blindaje-TC-v1.0-RC9.html").read_bytes(),
        "Blindaje-TC-v1.0-RC9.html",
        "text/html",
    )
    try:
        p = enviado or (
            json.loads(archivo.getvalue())
            if archivo
            else json.loads(
                (ROOT / ("caso" + str(casos.index(caso)) + ".json")).read_text(
                    encoding="utf8"
                )
            )
        )
        if enviado:
            p = enviado
        filas = evaluar(p, factor / 100)
    except (
        ValueError,
        KeyError,
        IndexError,
        TypeError,
        ArithmeticError,
        AttributeError,
    ) as exc:
        st.error(
            "Proyecto inválido o incompleto. Revise los campos y las unidades en el HTML."
        )
        st.stop()
    metodo = ["CTDI₁₀₀", "DLP", "Mapa manual"][p["active"]]
    st.subheader(f"{metodo} — {p['kv']} kVp")
    if not enviado and not archivo and caso == casos[4]:
        st.info("OIEA — Cap. 24, fig. 24.5, pp. 657–658. Se usaron las distancias y ocupaciones del ejercicio. El DLP incluye 1,4 una sola vez. P = 0,02 mGy/sem, 120 kVp y 0 mm existentes son supuestos ilustrativos. Los espesores se recalculan y no son especificaciones de obra.")
        st.write("La ocupación del pasillo (T = 1/8) reduce el kerma ponderado sin cambiar el kerma incidente.")
        st.table([{"Punto": f["punto"], "K (mGy/sem)": round(f["K"], 6), "T": f["T"], "K × T (mGy/sem)": round(f["K"]*f["T"],6)} for f in filas])
        st.download_button("Descargar ejemplo base al 100 %", json.dumps(p,ensure_ascii=False,indent=2).encode(),"OIEA-TC-A-E.json","application/json")
    elif not enviado and not archivo and "OIEA" in caso:
        st.info(
            "El ejercicio del OIEA contrasta solo el kerma en B. Se incluye 1,4 en el DLP de entrada. P y la curva de 120 kVp se usan para ilustrar el resto."
        )
    if enviado and factor == 100:
        from math import isclose

        def matches(row, ref):
            for field, idx in [
                ("K", 1),
                ("B", 2),
                ("Pb", 3),
                ("concreto", 4),
                ("residual", 6),
            ]:
                if row[field] is None:
                    if ref[idx] <= (3 if idx == 3 else 300):
                        return False
                elif not isclose(
                    row[field],
                    ref[idx],
                    rel_tol=1e-11,
                    abs_tol=1e-9 if idx in (3, 4) else 1e-14,
                ):
                    return False
            estado = None if not ref[9] or (ref[9] > (300 if ref[8] else 3) and ref[7] > 1) else ref[7] > 1
            return row["supera"] == estado

        ref = enviado["reference"]
        if len(filas) == len(ref) and all(matches(a, b) for a, b in zip(filas, ref)):
            st.success(
                f"Coincidencia numérica en {len(filas)} punto(s) entre HTML y Python."
            )
        else:
            st.error(
                "Discrepancia entre motores. Revise el proyecto antes de usar los resultados."
            )
    if factor != 100:
        st.warning(
            "Escenario modificado. Vuelva a 100 % para contrastar el registro original."
        )
    a, b, c = st.columns(3)
    a.metric("Puntos", len(filas))
    b.metric("Superan P", sum(f["supera"] is True for f in filas))
    c.metric("Carga relativa", f"{factor} %")

    def mostrar(n):
        return "Fuera de curva" if n is None else f"{n:.7g}"

    tabla = [
        {
            "Punto": f["punto"],
            "d (m)": f["d"],
            "T": f["T"],
            "P": f["P"],
            "K": f["K"],
            "B": mostrar(f["B"]),
            "Pb (mm)": mostrar(f["Pb"]),
            "Concreto (mm)": mostrar(f["concreto"]),
            "Existente": f"{f['mm']} mm — {f['existente']}",
            "K ponderado (mGy/sem)": ("≤ " if f["cota"] else "") + mostrar(f["residual"]) if f["mm"] else "—",
            "Evaluación": f["estado"],
        }
        for f in filas
    ]
    for registro, fila in zip(tabla, filas):
        m = fila["mortero"]
        registro["Mortero (mm)"] = m if isinstance(m,str) else mostrar(m)
        valor = fila["ladrillo"]
        registro["Ladrillo (mm)"] = valor if isinstance(valor, str) else mostrar(valor)
    st.caption("Ladrillo usa la curva declarada en el proyecto. El contraste automático de espesores se limita al plomo y al concreto.")
    st.dataframe(tabla, hide_index=True, width="stretch")
    st.caption(
        "P, K sin blindaje y K ponderado tras la barrera en mGy/sem. Cada material representa una alternativa homogénea."
    )
    st.download_button(
        "Exportar resultados JSON",
        json.dumps(
            {"metodo": metodo, "kVp": p["kv"], "porcentaje": factor, "puntos": filas},
            ensure_ascii=False,
            indent=2,
        ).encode(),
        "resultados-TC.json",
        "application/json",
    )
    with st.expander("Alcance del contraste"):
        st.write(
            "Se recalcula la ruta activa del proyecto. La transmisión se evalúa con Archer y se busca el espesor por bisección en 0–3 mm de Pb o 0–300 mm de concreto. Las lecturas de mapa corresponden al punto. No se aplica otra corrección de distancia."
        )
        st.write(
            "La geometría vinculada se coteja con el plano. Los anexos de demanda, incertidumbre, materiales adicionales y la memoria se gestionan en el HTML. No se certifica cumplimiento normativo."
        )

    if p["active"] == 1:
        from sensibilidad import comparar
        st.subheader("DLP — Sensibilidad a los factores de dispersión")
        st.write("Factores a 1 m en µGy por mGy cm. NCRP 147 usa 0,09 para cabeza y 0,36 para cuerpo. Se exploran los extremos BIR con 0,14 para cabeza y 0,30 o 0,36 para cuerpo.")
        st.caption("Comparación parcial con curvas NCRP comunes. Sin asignación angular ni correcciones por gantry. No constituye un diseño BIR completo ni un intervalo de confianza. El porcentaje compara el kerma con NCRP.")
        datos = comparar(p, factor / 100)
        st.table([{"Punto": x["punto"], "Escenario": x["escenario"], "K (mGy/sem)": mostrar(x["K"]), "Δ K (%)": round(x["delta_porcentaje"], 2), "B": mostrar(x["B"]), "Pb (mm)": mostrar(x["Pb_mm"]), "Concreto (mm)": mostrar(x["concreto_mm"])} for x in datos])
        st.download_button("Descargar sensibilidad DLP", json.dumps({"kVp":p["kv"],"carga_porcentaje":factor,"resultados":datos},ensure_ascii=False,indent=2).encode(), "sensibilidad-DLP.json","application/json")
        st.markdown("[OIEA — Diagnostic Radiology Physics, capítulo 24](https://www.proteccionradiologica.cl/wp-content/uploads/2016/08/5-Pub1564-Libro-handbook-Fisica-para-imagenes-radiologicas.pdf#page=683)")

        with st.expander("Dispersión angular — frontal, posterior y gantry"):
            from angular_tc import sectores
            st.write("Ángulo desde el plano de exploración. El frente es negativo y la parte posterior positiva. Se simulan tres orientaciones para cada punto, sin asignarlas al plano.")
            st.warning("Comparación exploratoria. No reduzca el blindaje por la sombra del gantry sin verificar cobertura y datos del equipo. En −20° y +40° use el sector adyacente de mayor dispersión. No se altera la memoria nominal.")
            st.caption("Factores a 1 m en µGy por mGy cm, cabeza / cuerpo. Frontal de −90° a −20° — 0,14 / 0,36. Gantry entre −20° y +40° — 0,014 / 0,04. Posterior de +40° a +90° — 0,14 / 0,30. Se mantienen las curvas de transmisión NCRP.")
            ang = sectores(p, factor / 100)
            st.table([{"Punto":x["punto"],"Sector supuesto":x["sector"],"K (mGy/sem)":mostrar(x["K"]),"B":mostrar(x["B"]),"Pb (mm)":mostrar(x["Pb"]),"Concreto (mm)":mostrar(x["concreto"])} for x in ang])
            st.download_button("Descargar escenarios angulares",json.dumps({"kVp":p["kv"],"porcentaje":factor,"escenarios":ang},ensure_ascii=False,indent=2).encode(),"escenarios-TC.json","application/json")
            st.markdown("[Factores de dispersión — AAPM, diapositiva 21](https://amos3.aapm.org/abstracts/pdf/155-55110-1531640-161130-419053356.pdf#page=21)")

