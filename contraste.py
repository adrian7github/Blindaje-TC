"""Pruebas cruzadas. Requiere Playwright con Chromium y el HTML de esta versión."""

from pathlib import Path
import os, json, random
from math import isclose
from playwright.sync_api import sync_playwright
from motor import evaluar, espesor, CURVAS

ROOT = Path(__file__).parent
html = ROOT / "Blindaje-TC-v1.0-RC9.html"
with sync_playwright() as engine:
    browser = engine.chromium.launch(executable_path=os.getenv("CHROMIUM") or None)
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(html.as_uri())
    # Se observa la salida nominal antes de formatearla para la pantalla.
    page.evaluate(
        """() => {const original=report;window.report=(rows,k,c)=>{window.measured=rows;original(rows,k,c)}; calc()}"""
    )
    for i in range(4):
        if i == 3:
            page.select_option("#route", index=1)
            page.evaluate(
                """() => {protocolos.replaceChildren();puntos.replaceChildren();
            add(true,'Cabeza',30,1820,'',true);add(true,'Cuerpo',45,1750);add(false,'Control B',4.5,1,.02)}"""
            )
        else:
            page.select_option("#route", index=i)
        p = page.evaluate("snapshot()")
        (ROOT / f"caso{i}.json").write_text(
            json.dumps(p, ensure_ascii=False, indent=2), encoding="utf8"
        )
        result = evaluar(p)[0]
        print(i, result)
        assert isclose(
            result["K"], [27.8168 / 9, 5.124, 3, 33.264 / 20.25][i], abs_tol=1e-10
        )
        assert isclose(page.evaluate("measured[0][1]"), result["K"], abs_tol=1e-10)
    rng = random.Random(147)
    max_k = max_x = 0.0
    n = 0
    for route in range(3):
        for kv in [120, 140]:
            p = json.loads((ROOT / f"caso{route}.json").read_text(encoding="utf8"))
            p["kv"] = str(kv)
            if route == 2:
                p["series"][2][0][4] = str(kv)
            for j in range(12):
                p["sites"][int(route == 2)] = []
                for m in range(4):
                    d, t, goal = [
                        str(rng.uniform(a, b))
                        for a, b in [(1.2, 8), (0.05, 1), (0.004, 0.15)]
                    ]
                    vals = [
                        f"Punto {m}",
                        d,
                        t,
                        goal,
                        ["Plomo", "Concreto"][m % 2],
                        str(rng.uniform(0, [3, 300][m % 2])),
                    ]
                    if route == 2:
                        vals.append(str(rng.uniform(0.002, 20)))
                    p["sites"][int(route == 2)].append([None, vals])
                for row in p["series"][route]:
                    row[1 if route == 2 else 2] = str(rng.randint(1, 300))
                js = page.evaluate(
                    "p=>{window.measured=null;restore(p);return window.measured}", p
                )
                py = evaluar(p)
                assert len(js) == len(py) == 4
                for a, b in zip(js, py):
                    n += 1
                    max_k = max(max_k, abs(a[1] - b["K"]))
                    for index, field in [(1, "K"), (2, "B"), (6, "residual")]:
                        assert isclose(a[index], b[field], rel_tol=1e-11, abs_tol=1e-14)
                    assert (a[7] > 1) == b["supera"]
                    for index, field, cap in [(3, "Pb", 3), (4, "concreto", 300)]:
                        if b[field] is None:
                            assert a[index] > cap
                        else:
                            max_x = max(max_x, abs(a[index] - b[field]))
                            assert abs(a[index] - b[field]) < 1.0e-9
    print(
        "Puntos contrastados", n, "máx. diferencia K", max_k, "máx. diferencia x", max_x
    )
    for kv, curves in CURVAS.items():
        for name, c in curves.items():
            for i in range(101):
                x = c[3] * i / 100
                tr = page.evaluate(
                    "([x,k,i])=>transmission(x,curves[k][i])",
                    [x, kv, int(name == "Concreto")],
                )
                sol = espesor(tr, c)
                if sol is None:
                    assert i == 100 and isclose(
                        tr,
                        page.evaluate(
                            "([k,i])=>transmission(i?300:3,curves[k][i])",
                            [kv, int(name == "Concreto")],
                        ),
                        rel_tol=1e-12,
                    )
                else:
                    assert abs(x - sol) < 1e-9
    assert not errors, errors
    browser.close()
