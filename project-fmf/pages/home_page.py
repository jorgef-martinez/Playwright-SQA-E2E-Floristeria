# pages/home_page.py
from playwright.sync_api import Page
from pages.base_page import BasePage

class HomePage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.amor_category_link = self.page.get_by_role("link", name="Amor", exact=True).filter(has_text="Amor").first
        self.cumple_category_link = self.page.get_by_role("link", name="Cumpleaños", exact=True).filter(has_text="Cumpleaños").first
        self.cart_icon = self.page.get_by_role("link", name="Carrito").first # Selector más semántico

    def go_to_amor_category(self):
        """Hace clic en el enlace de la categoría 'Amor'."""
        self.amor_category_link.click()