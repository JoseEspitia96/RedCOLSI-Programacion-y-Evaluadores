import time
from pathlib import Path

from openpyxl import load_workbook
from playwright.sync_api import Playwright, sync_playwright, TimeoutError as PlaywrightTimeoutError

EXCEL_PATH = Path(
    r"C:\Users\Investigador-2\Documents\Proyectos Desarrollo redcolsi\Programar_Jornadas\REDCOLSI_2026_Asignacion.xlsx")
SHEET_NAME = "Jornada_Miercoles_Mañana"
LOG_PATH = Path(__file__).with_name("asignacion_log.txt")


def log(msg: str) -> None:
    print(msg)
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(msg + "\n")


def leer_proyectos_y_evaluadores(excel_path: Path, sheet_name: str):
    wb = load_workbook(excel_path, data_only=True)
    ws = wb[sheet_name]

    for row in range(2, ws.max_row + 1):
        codigo = ws.cell(row, 1).value  # Columna A
        evaluador = ws.cell(row, 11).value  # Columna K

        if codigo is None or evaluador is None:
            continue

        codigo = str(codigo).strip()
        evaluador = str(evaluador).strip()

        if not codigo or not evaluador:
            continue

        yield row, codigo, evaluador


def buscar_y_asignar(page, codigo_proyecto: str, evaluador: str) -> None:
    # Buscar proyecto
    proyecto_search = page.get_by_role("searchbox", name="Buscar:")
    proyecto_search.click()
    proyecto_search.fill(codigo_proyecto)

    # Abrir el proyecto encontrado
    page.get_by_role("button", name="➕").click()

    # Buscar evaluador
    evaluador_search = page.locator(
        "#Tbxxl_filter").get_by_role("searchbox", name="Buscar:")
    evaluador_search.click()
    evaluador_search.fill(evaluador)

    # Seleccionar evaluador encontrado
    page.get_by_role("link", name="➕").click()

    # Confirmar
    page.get_by_role("button", name="Aceptar").click()
    page.get_by_role("button", name="Close").click()


def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.set_default_timeout(60000)

    page.goto(
        "https://www.redcolsiplataforma.org/login.php?idPoison=ThePrincess6a01e9a1e893d8.276445611778510241")

    page.get_by_role("textbox", name="Documento").fill("1143453344")
    page.get_by_role("textbox", name="Contraseña").fill("SemillaPCA2024")
    page.get_by_role("button", name="Inicia Sesión").click()
    page.get_by_role("link", name=":: Ingresar ::.").nth(1).click()
    page.get_by_role("link", name="   Eventos").click()
    page.get_by_role("link", name="2").click()
    page.locator(
        "tr:nth-child(11) > td:nth-child(8) > .dropdown > #dropdownMenuButton").click()
    page.get_by_role("link", name="   Editar").click()
    page.get_by_role("tab", name="Proyectos inscritos").click()


# Esperar hasta que aparezca el buscador de proyectos
page.get_by_role("searchbox", name="Buscar:").wait_for(
    state="visible",
    timeout=60000  # hasta 60 segundos
)

print("Pestaña 'Proyectos inscritos' cargada correctamente.")

   for fila, codigo, evaluador in leer_proyectos_y_evaluadores(EXCEL_PATH, SHEET_NAME):
        try:
            log(f"Fila {fila}: proyecto {codigo} -> evaluador {evaluador}")
            buscar_y_asignar(page, codigo, evaluador)
            log(f"Fila {fila}: OK")
            time.sleep(0.5)
        except PlaywrightTimeoutError as e:
            log(f"Fila {fila}: TIMEOUT al procesar {codigo} -> {evaluador}: {e}")
        except Exception as e:
            log(f"Fila {fila}: ERROR al procesar {codigo} -> {evaluador}: {e}")

    context.close()
    browser.close()


with sync_playwright() as playwright:
    run(playwright)
