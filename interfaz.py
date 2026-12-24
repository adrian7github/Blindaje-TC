import tempfile, os
from pathlib import Path

html = Path(__file__).resolve().with_name("Blindaje-TC-v1.0-RC9.html")
temp = tempfile.TemporaryDirectory()
os.chdir(temp.name)
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(
        executable_path=os.getenv("CHROMIUM") or None, args=["--no-sandbox"]
    )
    t = b.new_page()
    errors = []
    t.on("pageerror", lambda e: errors.append(e))
    t.goto(html.as_uri())
    o = lambda: t.inner_text("#out")
    print(o())
    assert "3.09076" in o() and "1.334830" in o()
    pitch = t.locator("#protocolos input").nth(3)
    pitch.fill("0")
    assert t.is_disabled("#pdf")
    pitch.fill("2.7")
    assert "16.31680" in o()
    t.select_option("#route", index=1)
    t.select_option("#route", index=0)
    assert "16.31680" in o()
    t.select_option("#route", index=1)
    f = lambda i, v: t.locator("#puntos input").nth(i).fill(str(v))
    f(1, 6)
    assert "1.28100" in o()
    f(1, 3)
    f(4, 1.5)
    print(o())
    assert "Supera" in o()
    f(4, 1.6)
    print(o())
    assert "Dentro" in o()
    for k in ["120", "140"]:
        t.select_option("#kv", k)
        for i in range(2):
            t.select_option("#puntos select", index=i)
            for frac in [0.1, 0.2, 0.3, 0.4, 0.5]:
                x = frac * [3, 300][i]
                f(4, x)
                tr = float(o().split("existente ")[1].split()[0])
                f(3, 5.124 * tr)
                val = float(t.inner_text("#out strong").split("　o　")[i].split()[0])
                print(k, i, x, val)
                assert abs(val - x) < 0.001
    f(2, 2)
    assert t.is_disabled("#pdf")
    f(2, 1)
    f(4, 301)
    assert t.is_disabled("#pdf")
    t.reload()
    t.evaluate("add(false,'Pasillo',4,.25,.02)")
    assert "Pasillo" in o()
    t.set_viewport_size(dict(width=375, height=850))
    print(t.evaluate("document.documentElement.scrollWidth"))
    t.pdf(path="test.pdf")
    assert not errors, errors
    t.select_option("#route", index=2)
    print(o())
    assert "3.00000" in o()
    f(1, 5)
    assert t.is_disabled("#pdf")
    t.fill(".readings input", "1.5")
    assert "3.00000" in o()
    t.evaluate("add(true,'B',500,100,100)")
    t.locator(".readings input").nth(1).fill("2")
    assert "4.00000" in o()
    t.select_option("#kv", "140")
    assert t.is_disabled("#pdf")
    t.select_option("#kv", "120")
    t.select_option("#route", index=0)
    assert "Pasillo" in o()
    t.select_option("#route", index=2)
    assert "4.00000" in o()
    t.locator("#protocolos button").first.click()
    assert "1.00000 mGy/sem" in o()
    assert not errors, errors
    assert not t.is_visible("#plan")
    t.reload()
    t.set_default_timeout(2500)
    for i, x in enumerate([2.8, 3.3, 2.8, 3.3, 3.32866, 3.44819, 2.3, 1.3]):
        t.locator("#choices button").nth(i).click()
        t.click("#linker")
        print(t.inner_text("#measure"))
        assert (
            abs(
                float(t.locator("[data-wall] input[readonly]").nth(i).input_value()) - x
            )
            < 0.001
        )
    t.locator("#geom input").nth(3).fill("2")
    assert t.locator("[data-wall] input[readonly]").nth(1).input_value() == "4.3"
    t.locator("#geom input").nth(3).fill("7")
    assert t.is_disabled("#pdf")
    t.locator("#geom input").nth(3).fill("3")
    assert not t.is_disabled("#pdf")
    assert not errors, errors
    t.locator("#room").scroll_into_view_if_needed()
    box = t.locator("#room").bounding_box()
    t.mouse.click(box["x"] + box["width"] * 0.58, box["y"] + box["height"] * 0.31)
    assert float(t.locator("#geom input").nth(3).input_value()) > 3
    t.select_option("#route", index=2)
    assert not t.is_visible("#plan")
    t.select_option("#route", index=1)
    assert t.locator("[data-wall]").count() == 8 and "Pared A" in o()
    assert not errors, errors
    t.reload()
    t.select_option("#route", index=2)
    assert "1.5 × 1000" in t.text_content("#memory")
    t.select_option("#route", index=1)
    assert "46.116" in t.text_content("#memory")
    t.select_option("#route", index=0)
    t.click("#linker")
    t.locator("#puntos article").first.locator("button").click()
    t.evaluate("selected=1;calc();linkPoint()")
    t.locator("#puntos article").last.locator("input").nth(4).fill("1.6")
    for i, v in enumerate(
        [
            "Centro de demostración",
            "Sala de TC · Ejercicio académico",
            "Equipo hipotético de 120 kVp",
            "Ejemplo 01",
            "24/12/2026",
            "Sin asignar",
            "NCRP 147, pp. 96–97. Geometría ficticia",
            "P y T del ejemplo de área no controlada",
        ]
    ):
        t.locator("#metaFields input").nth(i).fill(v)
    assert not errors, errors
    t.pdf(path="test7.pdf", prefer_css_page_size=True, print_background=True)
    print(t.inner_text("#auditBox"))
    assert "206 / 206" in t.text_content("#auditBox")
    t.locator("#protocolos article").first.locator("input").last.fill("700")
    t.locator("#protocolos article").last.locator("input").last.fill("1200")
    print(t.inner_text("#compared"))
    assert "19.44" in t.inner_text("#compared")
    for i in [0, 1, 2]:
        t.select_option("#route", index=i)
        before = t.evaluate("snapshot()")
        old = o()
        t.evaluate("p=>restore(p)", before)
        assert t.evaluate("snapshot()") == before and old == o()
    assert not errors, errors
    t.select_option("#route", index=0)
    before = t.evaluate("snapshot()")
    with t.expect_download() as file:
        t.click('button[onclick="saveProject()"]')
    file.value.save_as("roundtrip.json")
    t.reload()
    t.on("dialog", lambda d: d.accept())
    t.set_input_files("#importFile", "roundtrip.json")
    t.wait_for_function("msg.textContent.includes('recuperado')")
    assert before == t.evaluate("snapshot()")
    t.set_input_files(
        "#importFile",
        {
            "name": "bad.json",
            "mimeType": "application/json",
            "buffer": b'{"format":"TC07"}',
        },
    )
    t.wait_for_function("msg.textContent.includes('No se pudo')")
    assert before == t.evaluate("snapshot()") and not errors
    t.pdf(path="comparison.pdf", prefer_css_page_size=True)
    t.select_option("#route", index=1)
    old = o()
    t.check("#projectOn")
    t.fill("#growth", "100")
    t.fill("#horizon", "1")
    print(t.inner_text("#scenarioView")[:800])
    assert "11.7643" in t.inner_text("#scenarioView") and old == o()
    t.fill("#volume", "900")
    t.fill("#periodDays", "35")
    assert "11.7643" in t.inner_text("#scenarioView")
    before = t.evaluate("snapshot()")
    t.evaluate("p=>restore(p)", before)
    assert t.evaluate("snapshot()") == before
    t.fill("#growth", "-100")
    assert "omitido" in t.inner_text("#scenarioView")
    t.fill("#growth", "5")
    assert "Crecimiento compuesto" in t.text_content("#memory")
    t.click("#templates button")
    assert t.is_disabled("#pdf")
    t.select_option("#route", index=2)
    assert not t.is_checked("#projectOn")
    t.check("#projectOn")
    assert "rotaciones" in t.inner_text("#scenarioView")
    assert not errors, errors
    t.select_option("#route", index=1)
    assert t.is_checked("#projectOn") and t.input_value("#volume") == "900"
    t.locator("#protocolos article button").last.click()
    assert not t.is_disabled("#pdf")
    t.fill("#growth", "100")
    t.locator("#metaFields input").nth(6).fill(
        "NCRP 147, p. 100. Geometría y crecimiento hipotéticos"
    )
    t.locator("#metaFields input").nth(7).fill(
        "Ejercicio de sensibilidad con T = 1 y P = 0,02 mGy/sem"
    )
    t.pdf(path="growth.pdf", prefer_css_page_size=True, print_background=True)
    t.evaluate("()=>{let p=snapshot();p.format='TC07';delete p.scenarios;restore(p)}")
    assert not t.is_checked("#projectOn")
    assert not errors, errors
    t.check("#designOn")
    a = t.locator("#specs input")
    for i, v in enumerate(["10", "0.1", "2 1.5 1", "100 125 150"]):
        a.nth(i).fill(v)
    print(t.inner_text("#review"))
    assert not t.is_disabled("#pdf")
    t.pdf(path="check9.pdf", prefer_css_page_size=True, print_background=True)
    a.nth(1).fill("2.8")
    assert t.is_disabled("#pdf")
    a.nth(1).fill("0")
    t.click("#specs summary")
    for i, v in enumerate(["Prueba", "Simulación", "10/0.5 20/0.001"], 4):
        a.nth(i).fill(v)
    assert not t.is_disabled("#pdf")
    assert (
        t.locator("#review tbody tr").nth(2).locator("td").nth(3).inner_text() == "20"
    )
    before = t.evaluate("snapshot()")
    t.evaluate("p=>restore(p)", before)
    assert before == t.evaluate("snapshot()")
    a.nth(6).fill("10/0.1 20/0.2")
    assert t.is_disabled("#pdf")
    assert not errors, errors
    t.evaluate("()=>{let p=snapshot();p.format='TC08';delete p.design;restore(p)}")
    assert not t.is_checked("#designOn") and not t.is_disabled("#pdf")
    t.select_option("#route", index=2)
    t.check("#designOn")
    assert "en el punto del mapa" in t.inner_text("#review")
    assert not errors, errors

    t.reload()
    t.locator("#protocolos article").first.locator("input").last.fill("-2")
    assert t.is_disabled("#pdf")
    t.reload()
    t.check("#projectOn")
    t.fill("#growth", "-100")
    assert t.is_disabled("#pdf") and "Corrija" in t.text_content("#memory")
    assert not errors, errors
    print("Interfaz verificada")
