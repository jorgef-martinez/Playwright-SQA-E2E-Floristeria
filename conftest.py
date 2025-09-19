import pytest, pytest_html
from playwright.sync_api import sync_playwright
import os

# Hook para añadir la opción de línea de comandos --headed
def pytest_addoption(parser):
    parser.addoption("--headed", action="store_true", default=False, help="run browser in headed mode")

@pytest.fixture(scope="session")
def browser(request):
    headed_mode = request.config.getoption("--headed")
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=not headed_mode,
            args=['--start-maximized']
        )
        yield browser
        browser.close()

@pytest.fixture(scope="function")
def page(browser, request):
    # Crear directorios si no existen
    os.makedirs("videos", exist_ok=True)
    os.makedirs("screenshots", exist_ok=True)
    os.makedirs("traces", exist_ok=True)

    # El nombre del video y screenshot se basará en el nombre del nodo de la prueba
    test_name = request.node.name
    
    # RUTA DEL VIDEO FINAL (será renombrado aquí si la prueba falla)
    video_output_path = f"videos/{test_name}.webm" 
    
    context = browser.new_context(
        viewport={'width': 1990, 'height': 1080},
        record_video_dir="videos/",
        record_video_size={'width': 1990, 'height': 1080}
    )
    
    # Iniciar el traceo para debugging
    context.tracing.start(screenshots=True, snapshots=True, sources=True)
    
    page = context.new_page()
    yield page
    
    # 🚨 LÓGICA DE CIERRE Y GUARDADO DE ARTEFACTOS
    
    # Definimos rutas
    trace_path_temp = f"traces/{test_name}_trace.zip"
    screenshot_path = f"screenshots/{test_name}.png"
    
    
    # --- ARTEFACTOS AL FALLAR ---
    if request.node.rep_call.failed:
        
        # 🟢 CAMBIO CLAVE 1: CAPTURAR SCREENSHOT PRIMERO
        # Mantenemos esta lógica DENTRO del bloque 'if failed' pero ANTES del context.close().
        print(f"📸 Intentando captura de pantalla...")
        try:
            page.screenshot(path=screenshot_path) 
            print(f"✅ Screenshot guardado en: {screenshot_path}")
        except Exception as e:
            # Capturamos cualquier error si la página ya se ha cerrado inesperadamente
            print(f"⚠️ Fallo al tomar screenshot ANTES de cerrar contexto: {e}")
            
        # 🟢 CAMBIO CLAVE 2: DETENER TRAZA ANTES DE CERRAR CONTEXTO
        # Ya que el screenshot falló, es mejor detener la traza ahora para asegurar su guardado.
        context.tracing.stop(path=trace_path_temp)
        print(f"✅ Traza guardada en: {trace_path_temp}")
        
    else:
        # Detener y descartar la traza si la prueba pasó
        context.tracing.stop()

    
    # 3. 🛑 CERRAR CONTEXTO (Esto finaliza el video temporal)
    context.close()
    
    # El video temporal se guarda en el directorio 'videos/'
    # Necesitamos obtener la RUTA REAL DEL VIDEO temporal *después* de context.close()
    video_temp_path = None
    try:
        video_temp_path = page.video.path()
    except Exception as e:
        print(f"Error al obtener la ruta del video: {e}")
        
    
    if request.node.rep_call.failed:
        # Renombrar y guardar el video
        if video_temp_path and os.path.exists(video_temp_path):
             # Renombra el video temporal al nombre final
            os.rename(video_temp_path, video_output_path) 
            print(f"✅ Video guardado en: {video_output_path}")

        # Adjuntar al reporte HTML si el plugin está activo 
        if hasattr(request.node, 'extra'):
             extra = getattr(request.node, 'extra', [])
             extra.append(pytest_html.extras.png(screenshot_path))
             request.node.extra = extra
             
    else:
        # --- B. Artefactos de Éxito: Limpieza ---
        # 1. Eliminar la traza (ya se detuvo y se guardó en el nombre temporal, pero no se usó)
        if os.path.exists(trace_path_temp):
             os.remove(trace_path_temp)
             
        # 2. Eliminar el video (ya que no se debe guardar si la prueba pasa)
        if video_temp_path and os.path.exists(video_temp_path):
             os.remove(video_temp_path)

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    # Guardamos el resultado de la fase 'call'
    if rep.when == "call":
        setattr(item, "rep_call", rep)