# pages/producto_page.py
from playwright.sync_api import Page, expect
from pages.base_page import BasePage

class ProductoPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.product_name = self.page.get_by_role("heading", level=1)
        self.product_price = self.page.locator(".current-price span[itemprop='price']")
        self.add_to_cart_button = self.page.get_by_role("button", name="Añadir al carrito").first
        self.modal_continue_shopping_button = self.page.get_by_role("link", name="Seguir comprando")
        self.success_message = self.page.locator(".woocommerce-message") 

    def verify_product_name(self, expected_name: str):
        """Verifica que el nombre del producto en la página de detalle coincida."""
        expect(self.product_name).to_contain_text(expected_name)

    def get_product_price(self) -> str:
        """Obtiene el precio del producto."""
        return self.product_price.text_content().strip()

    def add_product_to_cart(self):
        """Hace clic en 'Añadir al carrito'."""
        self.add_to_cart_button.click()
        
    def continue_shopping_from_modal(self):
        """Cierra el modal de confirmación haciendo clic en 'Continuar Comprando'."""
        expect(self.modal_continue_shopping_button).to_be_visible(timeout=5000)
        self.modal_continue_shopping_button.click()
        expect(self.modal_continue_shopping_button).to_be_hidden(timeout=5000)