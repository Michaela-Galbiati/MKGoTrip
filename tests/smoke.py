"""Exercise the built static multipage experience in Chromium."""
import os
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

base = os.getenv("BASE_URL", "http://localhost:8000").rstrip("/")
options = {}
if os.getenv("CHROMIUM_PATH"):
    options["executable_path"] = os.environ["CHROMIUM_PATH"]
destinations = {
    "india": "Índia", "new-york": "New York", "londres": "Londres", "sao-paulo": "São Paulo",
    "fernando-de-noronha": "Fernando de Noronha", "rio-de-janeiro": "Rio de Janeiro",
    "buenos-aires": "Buenos Aires", "montevideo": "Montevidéu", "cidade-do-mexico": "Cidade do México",
    "santiago": "Santiago", "salvador": "Salvador", "foz-do-iguacu": "Foz do Iguaçu",
}
with sync_playwright() as p:
    browser = p.chromium.launch(**options)
    page = browser.new_page(viewport={"width": 1280, "height": 800}, reduced_motion="reduce")
    page.set_default_timeout(7000)
    errors, external, failed_responses = [], [], []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda req: external.append(req.url) if urlsplit(req.url).netloc != urlsplit(base).netloc else None)
    page.on("response", lambda res: failed_responses.append((res.status, res.url)) if res.status >= 400 else None)

    def path(route, heading):
        response = page.goto(base + route)
        assert response.ok, (route, response.status)
        expect(page.get_by_role("heading", name=heading, exact=True, level=1)).to_be_visible()
        assert page.locator("main h1").count() == 1
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    path("/", "O mundo é seu próximo destino.")
    page.keyboard.press("Tab")
    expect(page.get_by_role("link", name="Pular para o conteúdo")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.locator("main")).to_be_focused()
    page.get_by_role("link", name="Explorar destinos").click()
    expect(page).to_have_url(base + "/destinos/")
    expect(page.locator(".card:visible")).to_have_count(12)
    page.locator("#categoria").select_option("nacional")
    expect(page.locator(".card:visible")).to_have_count(5)
    page.locator("#busca").fill("sao paulo")
    expect(page.locator(".card:visible")).to_have_count(1)
    expect(page.get_by_role("heading", name="São Paulo")).to_be_visible()
    page.locator("#busca").fill("Índia")
    expect(page.locator(".card:visible")).to_have_count(0)
    expect(page.locator("#resultado")).to_contain_text("Nenhum")
    page.locator("#categoria").select_option("todos")
    expect(page.locator(".card:visible")).to_have_count(1)
    page.locator("#busca").fill("")
    for img in page.locator("img").all():
        img.scroll_into_view_if_needed()
        expect(img).to_be_visible()
        assert img.evaluate("(img) => img.complete && img.naturalWidth > 0")

    assert page.locator('.cards img[src$=".webp"]').count()==6
    assert page.locator('.cards img[src$=".svg"]').count()==0
    assert page.locator('.cards .photo-credit').count()==6
    page.get_by_role("button", name="Selecionar Índia para comparar").click()
    expect(page.get_by_role("button", name="Remover Índia da comparação")).to_have_attribute("aria-pressed", "true")
    page.get_by_role("button", name="Selecionar New York para comparar").click()
    page.get_by_role("button", name="Selecionar Londres para comparar").click()
    page.get_by_role("button", name="Selecionar São Paulo para comparar").click()
    expect(page.locator("#selection-status")).to_contain_text("Limite de três")
    expect(page.locator(".result-line [data-favorite-count]" )).to_have_text("3")
    page.locator(".result-line a[href='/comparar/']").click()
    expect(page.locator(".comparison:visible")).to_have_count(3)
    page.get_by_role("checkbox", name="New York").uncheck()
    expect(page.locator(".comparison:visible")).to_have_count(2)
    page.get_by_role("checkbox", name="São Paulo").check()
    expect(page.locator(".comparison:visible")).to_have_count(3)
    page.get_by_role("link", name="Detalhes de São Paulo").click()
    expect(page).to_have_url(base + "/destinos/sao-paulo/")
    expect(page.get_by_role("heading", name="São Paulo", level=1)).to_be_visible()
    expect(page.get_by_role("listitem")).to_have_count(3)
    page.get_by_role("link", name="Planejar este destino").click()
    expect(page.locator("#destino")).to_have_value("sao-paulo")
    page.locator("#dias").fill("5")
    page.locator("#budget").fill("2500")
    page.locator("#ritmo").select_option("tranquilo")
    page.get_by_role("button", name="Simular interesse e plano").click()
    expect(page.locator("#mensagem")).to_contain_text("Nenhum dado foi enviado")
    expect(page.locator("#plan-title")).to_have_text("São Paulo")
    expect(page.locator("#plan-daily")).to_contain_text("500,00")
    expect(page.locator("#plan-rhythm")).to_have_text("Tranquilo")
    page.locator("#dias").fill("0")
    assert not page.locator("#dias").evaluate("(e) => e.validity.valid")
    page.locator("#dias").fill("5")
    page.locator("#pessoas").fill("2")
    page.locator("#quartos").fill("1")
    for field,value in {"passagem":"200","hospedagem":"300","alimentacao":"100","transporte":"30","passeios":"50","extras":"100","reserva":"10"}.items():
        page.locator("#"+field).fill(value)
    page.get_by_role("button", name="Simular interesse e plano").click()
    # 400 + 1200 + 1000 + 300 + 500 + 100 = 3500; 10% = 350.
    expect(page.locator("#cost-total")).to_contain_text("3.850,00")
    expect(page.locator("#cost-per-person")).to_contain_text("1.925,00")
    expect(page.locator("#cost-status")).to_contain_text("faltam")
    expect(page.locator("#plan-stages > li")).to_have_count(5)
    expect(page.locator("#plan-stages")).to_contain_text("Paulista")
    with page.expect_download() as download_info:
        page.locator("#export-plan").click()
    assert download_info.value.suggested_filename=="mkgotrip-sao-paulo.txt"
    page.go_back()
    expect(page).to_have_url(base + "/destinos/sao-paulo/")
    page.go_forward()
    expect(page.locator("#plan-title")).to_have_text("São Paulo")
    page.reload()
    expect(page.locator("#plan-title")).to_have_text("São Paulo")
    expect(page.locator("#plan-daily")).to_contain_text("500,00")

    path("/roteiros/", "Roteiros para diferentes viajantes")
    expect(page.locator(".scenario-card")).to_have_count(8)
    page.locator(".scenario-card").filter(has_text="Escapada a dois").get_by_role("link", name="Simular roteiro").click()
    expect(page.locator("#plan-title")).to_have_text("Buenos Aires")
    expect(page.locator("#pessoas")).to_have_value("2")
    expect(page.locator("#plan-stages > li")).to_have_count(5)
    expect(page.locator("#cost-total")).not_to_have_text("Custos não informados")
    path("/", "O mundo é seu próximo destino.")
    expect(page.locator("#scenario-track .scenario-card")).to_have_count(8)
    page.get_by_role("button",name="Próximo cenário").click()
    assert page.locator("#scenario-track").evaluate("(e)=>e.scrollLeft")>0
    for slug, name in destinations.items():
        path("/destinos/" + slug + "/", name)
    path("/sobre/", "Viagens que começam com ideias")
    expect(page.locator("#creditos-fotos .credit-entry")).to_have_count(6)
    expect(page.locator("#foto-foz-do-iguacu")).to_contain_text("Flaviohmg")
    expect(page.locator("#foto-foz-do-iguacu")).to_contain_text("CC BY-SA 4.0")
    page.get_by_role("button", name="Limpar seleção e plano").click()
    expect(page.locator("#clear-status")).to_contain_text("limpos")
    path("/comparar/", "Compare os destinos escolhidos")
    expect(page.locator("#compare-empty")).to_be_visible()
    path("/planejar/", "Seu plano de viagem")
    expect(page.locator("#plan-title")).to_have_text("Ainda sem plano")

    if os.getenv("SCREENSHOT_DIR"):
        path("/", "O mundo é seu próximo destino.")
        page.screenshot(path=os.path.join(os.environ["SCREENSHOT_DIR"], "desktop.png"), full_page=True)
    for width in (320, 375, 768):
        page.set_viewport_size({"width": width, "height": 812})
        for route, heading in [
            ("/", "O mundo é seu próximo destino."), ("/destinos/", "Encontre seu próximo destino"),
            ("/destinos/rio-de-janeiro/", "Rio de Janeiro"), ("/comparar/", "Compare os destinos escolhidos"), ("/roteiros/", "Roteiros para diferentes viajantes"),
            ("/planejar/", "Seu plano de viagem"), ("/sobre/", "Viagens que começam com ideias")
        ]:
            path(route, heading)
    page.set_viewport_size({"width": 375, "height": 812})
    if os.getenv("SCREENSHOT_DIR"):
        path("/", "O mundo é seu próximo destino.")
        page.screenshot(path=os.path.join(os.environ["SCREENSHOT_DIR"], "mobile-home.png"), full_page=True)
        path("/planejar/", "Seu plano de viagem")
        page.screenshot(path=os.path.join(os.environ["SCREENSHOT_DIR"], "mobile-planner.png"), full_page=True)
    path("/destinos/", "Encontre seu próximo destino")
    if os.getenv("SCREENSHOT_DIR"):
        page.screenshot(path=os.path.join(os.environ["SCREENSHOT_DIR"], "mobile.png"), full_page=True)
    assert not errors, errors
    assert not external, external
    assert not failed_responses, failed_responses
    browser.close()

print("18 pages, 12 destinations, 8 scenarios, itemized budget, export, carousel, filters, session, responsive and no external requests: OK")
