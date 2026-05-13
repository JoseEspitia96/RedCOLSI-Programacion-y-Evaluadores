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
    proyecto_search.wait_for(state="visible", timeout=60000)
    proyecto_search.click()
    proyecto_search.fill("")
    time.sleep(1)
    proyecto_search.fill(codigo_proyecto)
    time.sleep(2)

    # Abrir el proyecto encontrado
    page.get_by_role("button", name="➕").wait_for(
        state="visible", timeout=60000)
    page.get_by_role("button", name="➕").click()
    time.sleep(2)

    # Buscar evaluador
    evaluador_search = page.locator(
        "#Tbxxl_filter").get_by_role("searchbox", name="Buscar:")
    evaluador_search.wait_for(state="visible", timeout=60000)
    evaluador_search.click()
    evaluador_search.fill("")
    time.sleep(1)
    evaluador_search.fill(evaluador)
    time.sleep(2)

    # Seleccionar evaluador encontrado
    page.get_by_role("link", name="➕").wait_for(state="visible", timeout=60000)
    page.get_by_role("link", name="➕").click()
    time.sleep(2)

    # Confirmar
    page.get_by_role("button", name="Aceptar").wait_for(
        state="visible", timeout=60000)
    page.get_by_role("button", name="Aceptar").click()
    time.sleep(3)

    page.get_by_role("button", name="Close").wait_for(
        state="visible", timeout=60000)
    page.get_by_role("button", name="Close").click()
    time.sleep(2)


def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False, slow_mo=500)
    context = browser.new_context()
    page = context.new_page()

    # Tiempo de espera global de 60 segundos
    page.set_default_timeout(60000)

    # Navegación inicial y login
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
    page.get_by_role("link", name="   Editar").click()


# Esperar 15 segundos para que la plataforma termine de procesar
print("Esperando 15 segundos para que la página termine de cargar...")
time.sleep(15)

# Ahora sí ingresar a la pestaña
page.get_by_role("tab", name="Proyectos inscritos").click()

# Esperar 5 segundos adicionales
time.sleep(5)

print("Pestaña 'Proyectos inscritos' abierta correctamente.")

# Entrar a la pestaña y esperar a que realmente cargue
page.get_by_role("tab", name="Proyectos inscritos").click()

 # Esperar hasta que aparezca el buscador de proyectos
 page.get_by_role("searchbox", name="Buscar:").wait_for(
      state="visible",
      timeout=60000
      )

  log("Pestaña 'Proyectos inscritos' cargada correctamente.")

   # Procesar cada fila del Excel
   for fila, codigo, evaluador in leer_proyectos_y_evaluadores(EXCEL_PATH, SHEET_NAME):
        try:
            log(f"Fila {fila}: proyecto {codigo} -> evaluador {evaluador}")
            buscar_y_asignar(page, codigo, evaluador)
            log(f"Fila {fila}: OK")
            time.sleep(2)
        except PlaywrightTimeoutError as e:
            log(f"Fila {fila}: TIMEOUT al procesar {codigo} -> {evaluador}: {e}")
        except Exception as e:
            log(f"Fila {fila}: ERROR al procesar {codigo} -> {evaluador}: {e}")

    log("Proceso finalizado.")
    context.close()
    browser.close()


with sync_playwright() as playwright:
    run(playwright)
