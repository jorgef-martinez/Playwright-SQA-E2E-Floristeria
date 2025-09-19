# pages/categoria_page.py
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from typing import Dict, List
import re 

class CategoriaPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.page_title = self.page.get_by_role("heading", name="Amor")
        self.product_grid_item = self.page.locator(".product-block.grid") 
        self.product_detail_link = ".caption h3.name a" 
        self.product_price_selector = ".caption .price"

    def verify_category_title(self, category_name: str):
        """Verifica que el título de la página coincida con la categoría esperada."""
        expect(self.page_title).to_have_text(category_name)

    def get_product_info_by_index(self, index: int) -> Dict[str, str]:
        """
        Obtiene el nombre, precio y enlace de detalle de un producto por su índice 
        (empezando en 1).
        """
        product_locator = self.product_grid_item.nth(index - 1)
        expect(product_locator).to_be_visible()
        
        name = product_locator.locator(self.product_detail_link).text_content().strip()
        price = product_locator.locator(self.product_price_selector).text_content().strip()
        detail_url = product_locator.locator(self.product_detail_link).get_attribute("href")
        
        # Extraer el ID del producto de la URL para referencia
        product_id = product_locator.get_attribute("data-product-id")
        
        if product_id is None:
            print("Advertencia: No se pudo encontrar el 'data-product-id' en el contenedor del producto.")
            product_id = "N/A" # Asignar un valor seguro si el atributo no existe
        return {
            "name": name,
            "price_text": price,
            "detail_url": detail_url,
            "id": product_id
        }

    def go_to_product_detail(self, index: int):
        """Navega a la página de detalle de un producto por su índice."""
        product_locator = self.product_grid_item.nth(index - 1)
        product_locator.locator(self.product_detail_link).click()