"""Exercise the built static entrypoint with Chromium."""
import os
from playwright.sync_api import sync_playwright, expect

base = os.getenv("BASE_URL", "http://localhost:8000")
options = {}
if os.getenv("CHROMIUM_PATH"):
    options["executable_path"] = os.environ["CHROMIUM_PATH"]
with sync_playwright() as p:
    browser = p.chromium.launch(**options)
    page = browser.new_page(viewport={"width": 1280, "height": 800})
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(base)
    expect(page.get_by_role("heading", level=1)).to_be_visible()
    expect(page.locator(".card:visible")).to_have_count(6)
    page.locator("#categoria").select_option("nacional")
    expect(page.locator(".card:visible")).to_have_count(3)
    page.locator("#busca").fill("sao paulo")
    expect(page.locator(".card:visible")).to_have_count(1)
    expect(page.get_by_role("heading", name="São Paulo")).to_be_visible()
    page.locator("#busca").fill("Índia")
    expect(page.locator(".card:visible")).to_have_count(0)
    expect(page.locator("#resultado")).to_contain_text("Nenhum")
    page.locator("#categoria").select_option("todos")
    expect(page.locator(".card:visible")).to_have_count(1)
    page.get_by_role("link", name="Tenho interesse em Índia").click()
    expect(page.locator("#destino")).to_have_value("Índia")
    page.get_by_role("button", name="Simular interesse").click()
    expect(page.locator("#mensagem")).to_contain_text("Nenhum dado foi enviado")
    page.locator("#busca").fill("")
    expect(page.locator(".card:visible")).to_have_count(6)
    for img in page.locator("img").all():
        img.scroll_into_view_if_needed()
        expect(img).to_be_visible()
        assert img.evaluate("(img) => img.complete && img.naturalWidth > 0")
    page.evaluate("window.scrollTo(0, 0)")
    if os.getenv("SCREENSHOT_DIR"):
        page.screenshot(path=os.path.join(os.environ["SCREENSHOT_DIR"],"desktop.png"),full_page=True)
    for width in (375, 768):
        page.set_viewport_size({"width": width, "height": 812})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.set_viewport_size({"width": 375, "height": 812})
    if os.getenv("SCREENSHOT_DIR"):
        page.screenshot(path=os.path.join(os.environ["SCREENSHOT_DIR"],"mobile.png"),full_page=True)
    assert not errors, errors
    browser.close()
print("Desktop, mobile, images, filters and enquiry: OK")
