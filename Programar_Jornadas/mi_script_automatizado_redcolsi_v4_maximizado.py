import time
from pathlib import Path

from openpyxl import load_workbook
from playwright.sync_api import Playwright, sync_playwright, TimeoutError as PlaywrightTimeoutError

# ==========================================================
# CONFIGURACIÓN
# ==========================================================
EXCEL_PATH = Path(
    r"C:\Users\Investigador-2\Documents\Proyectos Desarrollo redcolsi\Programar_Jornadas\REDCOLSI_2026_Asignacion.xlsx"
)

# Cambia este nombre por la hoja que deseas procesar
SHEET_NAME = "Jornada_Miercoles_Mañana"

# Archivo de log
LOG_PATH = Path(__file__).with_name("asignacion_log.txt")


# ==========================================================
# FUNCIONES AUXILIARES
# ==========================================================
def log(msg: str) -> None:
    print(msg)
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(msg + "\n")


def leer_proyectos_y_evaluadores(excel_path: Path, sheet_name: str):
    """
    Lee:
      - Columna A = código del proyecto
      - Columna K = evaluador
    """
    wb = load_workbook(excel_path, data_only=True)
    ws = wb[sheet_name]

    for row in range(2, ws.max_row + 1):
        codigo = ws.cell(row, 1).value   # Columna A
        evaluador = ws.cell(row, 11).value  # Columna K

        if codigo is None or evaluador is None:
            continue

        codigo = str(codigo).strip()
        evaluador = str(evaluador).strip()

        if not codigo or not evaluador:
            continue

        yield row, codigo, evaluador


def buscar_y_asignar(page, codigo_proyecto: str, evaluador: str) -> None:
    """
    Realiza el proceso de:
    1. Buscar proyecto.
    2. Abrir asignación.
    3. Buscar evaluador.
    4. Seleccionar evaluador.
    5. Confirmar.
    """

    # ------------------------------------------------------
    # Buscar proyecto
    # ------------------------------------------------------
    proyecto_search = page.get_by_role("searchbox", name="Buscar:")
    proyecto_search.wait_for(state="visible", timeout=60000)
    proyecto_search.click()
    proyecto_search.fill("")
    time.sleep(1)

    proyecto_search.fill(codigo_proyecto)
    time.sleep(3)

    # Abrir el proyecto encontrado
    boton_agregar_proyecto = page.get_by_role("button", name="➕")
    boton_agregar_proyecto.wait_for(state="visible", timeout=60000)
    boton_agregar_proyecto.click()
    time.sleep(3)

    # ------------------------------------------------------
    # Buscar evaluador
    # ------------------------------------------------------
    evaluador_search = (
        page.locator("#Tbxxl_filter")
        .get_by_role("searchbox", name="Buscar:")
    )

    evaluador_search.wait_for(state="visible", timeout=60000)
    evaluador_search.click()
    evaluador_search.fill("")
    time.sleep(1)

    evaluador_search.fill(evaluador)
    time.sleep(3)

    # Seleccionar evaluador encontrado
    boton_agregar_evaluador = page.get_by_role("link", name="➕")
    boton_agregar_evaluador.wait_for(state="visible", timeout=60000)
    boton_agregar_evaluador.click()
    time.sleep(3)

    # ------------------------------------------------------
    # Confirmar
    # ------------------------------------------------------
    boton_aceptar = page.get_by_role("button", name="Aceptar")
    boton_aceptar.wait_for(state="visible", timeout=60000)
    boton_aceptar.click()
    time.sleep(5)

    boton_close = page.get_by_role("button", name="Close")
    boton_close.wait_for(state="visible", timeout=60000)
    boton_close.click()
    time.sleep(3)


# ==========================================================
# PROCESO PRINCIPAL
# ==========================================================
def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(
        headless=False,
        slow_mo=500,  # ralentiza ligeramente cada acción
        args=["--start-maximized"]
    )

    # Usa el tamaño real de la ventana maximizada
    context = browser.new_context(no_viewport=True)
    page = context.new_page()

    # Timeout global de 60 segundos
    page.set_default_timeout(60000)

    # ------------------------------------------------------
    # Login
    # ------------------------------------------------------
    page.goto(
        "https://www.redcolsiplataforma.org/login.php"
        "?idPoison=ThePrincess6a01e9a1e893d8.276445611778510241"
    )

    page.get_by_role("textbox", name="Documento").fill("1143453344")
    page.get_by_role("textbox", name="Contraseña").fill("SemillaPCA2024")
    page.get_by_role("button", name="Inicia Sesión").click()

    # ------------------------------------------------------
    # Navegación hasta la ventana de edición del evento
    # ------------------------------------------------------
    page.get_by_role("link", name=":: Ingresar ::.").nth(1).click()
    page.get_by_role("link", name="   Eventos").click()
    page.get_by_role("link", name="2").click()
    page.locator(
        "tr:nth-child(11) > td:nth-child(8) > "
        ".dropdown > #dropdownMenuButton"
    ).click()
    page.get_by_role("link", name="   Editar").click()

    # ------------------------------------------------------
    # ESPERA FIJA IMPORTANTE
    # ------------------------------------------------------
    log("Esperando 15 segundos para que la plataforma termine de cargar...")
    time.sleep(15)

    # Abrir pestaña Proyectos inscritos
    page.get_by_role("tab", name="Proyectos inscritos").click()

    # Espera adicional para que el buscador quede disponible
    time.sleep(5)

    log("Pestaña 'Proyectos inscritos' abierta correctamente.")

    # ------------------------------------------------------
    # Procesar Excel
    # ------------------------------------------------------
    for fila, codigo, evaluador in leer_proyectos_y_evaluadores(
        EXCEL_PATH, SHEET_NAME
    ):
        try:
            log(
                f"Fila {fila}: proyecto {codigo} "
                f"-> evaluador {evaluador}"
            )

            buscar_y_asignar(page, codigo, evaluador)

            log(f"Fila {fila}: OK")

            # Pausa entre registros
            time.sleep(2)

        except PlaywrightTimeoutError as e:
            log(
                f"Fila {fila}: TIMEOUT al procesar "
                f"{codigo} -> {evaluador}: {e}"
            )

        except Exception as e:
            log(
                f"Fila {fila}: ERROR al procesar "
                f"{codigo} -> {evaluador}: {e}"
            )

    log("Proceso finalizado.")

    context.close()
    browser.close()


if __name__ == "__main__":
    with sync_playwright() as playwright:
        run(playwright)
