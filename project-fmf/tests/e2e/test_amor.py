# tests/e2e/test_amor.py
import pytest
from playwright.sync_api import Page, expect, Response
from pages.home_page import HomePage
from pages.categoria_page import CategoriaPage
from pages.producto_page import ProductoPage
from pages.carrito_page import CarritoPage
from fixtures.test_data import TestData
from utils.helpers import clean_and_convert_price

@pytest.mark.e2e
@pytest.mark.parametrize("product_indices", [(1, 2)])
def test_comprar_dos_productos_amor(page: Page, product_indices: tuple):
    """
    Escenario E2E: Seleccionar dos productos de 'Amor' y agregarlos al carrito con validaciones completas.
    """
    
    # 1. Inicialización de Page Objects y almacenamiento de datos
    home_page = HomePage(page)
    categoria_page = CategoriaPage(page)
    producto_page = ProductoPage(page)
    carrito_page = CarritoPage(page)
    
    # Almacenar la información de los productos seleccionados para validaciones posteriores
    selected_products_info = []

    # 2. Navegar a la Home y a la categoría 'Amor'
    home_page.navigate()
    home_page.go_to_amor_category()
    categoria_page.verify_category_title(TestData.CATEGORIA_AMOR)
    
    

    # 3. Iterar y agregar los dos productos
    for index in product_indices:
        # 3.1. Obtener info del producto en el grid de categoría
        product_info = categoria_page.get_product_info_by_index(index)
        selected_products_info.append(product_info)
        
        # 3.3. Navegar al detalle del producto y validar el nombre
        # PRIMERO NAVEGAMOS para tener la URL actual
        categoria_page.go_to_product_detail(index)
        producto_page.verify_product_name(product_info['name'])

        # 3.2. Interceptar la llamada de red de 'Agregar al Carrito'
        expected_product_id = product_info['id']
        
        # 🎯 NUEVA ESTRATEGIA: Interceptar la respuesta POST a la URL actual
        # Capturamos la URL actual antes de hacer clic
        current_product_url = page.url
        
        # Usamos una función de predicado (lambda) para verificar la URL COMPLETA
        # Y que el método sea POST, ya que la acción del botón genera un POST.
        def check_product_post_response(response: Response):
             # Debe ser un POST a la URL de la página del producto y debe ser 2xx
             return response.url.startswith(current_product_url) and response.request.method == "POST"

        # Esperamos la respuesta que cumpla con la función de predicado
        with page.expect_response(check_product_post_response, timeout=10000) as response_info:
            
            # 3.4. Agregar al carrito
            producto_page.add_product_to_cart()
            # El clic dispara el POST, que lleva el ID y devuelve la respuesta.
        
        # 3.5. Validar la llamada de red interceptada
        response = response_info.value
        
        ## Aserción 1: Status 2xx (ya implícito en el predicado, pero lo validamos por si acaso)
        assert 200 <= response.status <= 399, f"FALLO: Status de la llamada 'Add to Cart' no es 2xx/3xx. Status: {response.status}. URL: {response.url}"
        
        ## Aserción 2: Respuesta contiene el ID del producto (En este flujo, el ID va en el request, 
        ## por lo que validamos que el REQUEST contenía el ID)
        
        # Verificamos que el formulario POST enviado contenga el ID del producto.
        # Este es un aserto más fuerte que solo verificar la respuesta.
        request_body = response.request.post_data
        assert request_body is not None and expected_product_id in request_body, \
               f"FALLO: ID de producto {expected_product_id} no encontrado en el cuerpo del POST request."

        print(f"✅ Add to Cart (POST) de ID {expected_product_id} exitoso.")

        # 3.6. Continuar comprando para volver al listado
        producto_page.continue_shopping_from_modal()
        
        # Volver al listado de la categoría para seleccionar el siguiente producto.
        home_page.go_to_amor_category() 
        categoria_page.verify_category_title(TestData.CATEGORIA_AMOR) 
        
        
    # 4. Validar en el carrito
    carrito_page.navigate_to_cart()
    
    ## 4.1. Que haya exactamente 2 ítems
    expected_items = len(product_indices)
    actual_items = carrito_page.get_number_of_items()
    print(f"✅ Cantidad de carritos {actual_items}.")
    assert actual_items == expected_items, f"FALLO: Ítems esperados: {expected_items}, Ítems en carrito: {actual_items}"

    ## 4.2. Nombre y precio unitario
    cart_items = carrito_page.get_items_details()
    expected_subtotal_float = 0.0

    for i, cart_item in enumerate(cart_items):
        expected_item = selected_products_info[i]
        expected_price_float = clean_and_convert_price(expected_item['price_text'])
        print(f"✅ Nombre del producto {i} {cart_item['name']}.")
        print(f"✅ Precio del producto {i} {cart_item['price_float']}.")
        # Validar Nombre
        assert expected_item['name'] in cart_item['name'], f"FALLO: Nombre esperado '{expected_item['name']}' no coincide con el real '{cart_item['name']}'."
        
        # Validar Precio Unitario (float)
        # Usamos una aserción flexible para floats
        assert abs(cart_item['price_float'] - expected_price_float) < 0.01, \
               f"FALLO: Precio esperado {expected_price_float} no coincide con el real {cart_item['price_float']}."
        # ACUMULACIÓN CORRECTA:
        # **Asegúrate de que 'cart_item['quantity']' es 1.0 (o un float) y no None o 0.**
        expected_subtotal_float += expected_price_float * cart_item['quantity'] # <--- DEBE ESTAR DENTRO DEL BUCLE

    ## 4.3. Subtotal = suma de precios (con tolerancia)
    actual_subtotal_float = carrito_page.get_cart_subtotal_float()
    print(f"✅ Subtotal del productos: {actual_subtotal_float}")
    # Tolerancia por posibles redondeos y formato de miles/decimales
    tolerance = 0.01
    assert abs(actual_subtotal_float - expected_subtotal_float) < tolerance, \
           f"FALLO: Subtotal esperado: {expected_subtotal_float}, Subtotal en carrito: {actual_subtotal_float}. (Tolerancia: {tolerance})"

    print("\n✅ ¡El escenario E2E de compra de dos productos se completó con éxito y todas las validaciones pasaron!")