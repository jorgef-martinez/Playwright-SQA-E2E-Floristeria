# pages/carrito_page.py
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from typing import Dict, List
from utils.helpers import clean_and_convert_price
import re

class CarritoPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        
        self.cart_url_segment = "carrito"
        self.cart_products = self.page.locator("table.woocommerce-cart-form__contents tbody tr.cart_item")
        self.cart_item_rows = self.cart_products
        self.cart_subtotal = self.page.locator("tr.cart-subtotal td .woocommerce-Price-amount")

    def navigate_to_cart(self):
        """Navega a la página del carrito."""
        self.navigate(self.cart_url_segment)
        expect(self.page).to_have_url(re.compile(self.cart_url_segment))

    def get_number_of_items(self) -> int:
        """
        Obtiene el número de productos únicos en el carrito contando las filas de la tabla.
        """
        # Usa el localizador unificado y correcto.
        count = self.cart_products.count()
        return count

    def get_items_details(self) -> List[Dict]:
        """Obtiene los detalles (nombre, precio, cantidad) de cada producto en el carrito."""
        items_details = []
        # Usa el localizador unificado y correcto.
        count = self.cart_products.count() 

        for i in range(count):
            item_locator = self.cart_products.nth(i)
            
            name = item_locator.locator(".product-name a").text_content().strip()
            price_text = item_locator.locator(".product-price .woocommerce-Price-amount").text_content().strip()
            
            quantity_locator = item_locator.locator("td.product-quantity input.qty")
            quantity_value = quantity_locator.get_attribute("value")
            
            quantity = float(quantity_value) if quantity_value else 1.0 
            
            items_details.append({
                "name": name,
                "price_text": price_text,
                "price_float": clean_and_convert_price(price_text),
                "quantity": quantity
            })
        return items_details


    def get_cart_subtotal_float(self) -> float:
        """
        Obtiene el valor del subtotal del carrito y lo convierte a float.
        """
        # Esperamos a que el elemento sea visible antes de obtener el texto
        self.page.wait_for_selector("tr.cart-subtotal td .woocommerce-Price-amount")
        
        # Obtenemos el texto del localizador actualizado
        subtotal_text = self.cart_subtotal.text_content().strip()
        
        return clean_and_convert_price(subtotal_text)