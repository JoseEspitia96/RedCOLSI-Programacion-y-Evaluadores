import re
from playwright.sync_api import Playwright, sync_playwright, expect


def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto("https://www.redcolsiplataforma.org/login.php?idPoison=ThePrincess6a01e9a1e893d8.276445611778510241")
    page.get_by_role("textbox", name="Documento").click()
    page.get_by_role("textbox", name="Documento").fill("1143453344")
    page.get_by_role("textbox", name="Contraseña").click()
    page.get_by_role("textbox", name="Contraseña").fill("SemillaPCA2024")
    page.get_by_role("button", name="Inicia Sesión").click()
    page.get_by_role("link", name=":: Ingresar ::.").nth(1).click()
    page.get_by_role("link", name="   Eventos").click()
    page.get_by_role("link", name="2").click()
    page.locator("tr:nth-child(11) > td:nth-child(8) > .dropdown > #dropdownMenuButton").click()
    page.get_by_role("link", name="   Editar").click()
    page.get_by_role("tab", name="Proyectos inscritos").click()
    page.get_by_role("searchbox", name="Buscar:").click()
    page.get_by_role("searchbox", name="Buscar:").click()
    page.get_by_role("searchbox", name="Buscar:").fill("18374")
    page.get_by_role("button", name="➕").click()
    page.locator("#Tbxxl_filter").get_by_role("searchbox", name="Buscar:").click()
    page.locator("#Tbxxl_filter").get_by_role("searchbox", name="Buscar:").click()
    page.locator("#Tbxxl_filter").get_by_role("searchbox", name="Buscar:").fill("DANIEL BOLIVAR PIMIENTO")
    page.get_by_role("link", name="➕").click()
    page.get_by_role("button", name="Aceptar").click()
    page.get_by_role("button", name="Close").click()

    # ---------------------
    context.close()
    browser.close()


with sync_playwright() as playwright:
    run(playwright)
