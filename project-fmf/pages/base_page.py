# pages/base_page.py
from playwright.sync_api import Page, expect

class BasePage:
    def __init__(self, page: Page):
        self.page = page
        self.base_url = "https://www.floristeriamundoflor.com/"

    def navigate(self, path=""):
        """Navega a una página específica del sitio."""
        self.page.goto(f"{self.base_url}{path}")

    def take_screenshot(self, name: str):
        """Toma una captura de pantalla."""
        self.page.screenshot(path=f"screenshots/{name}.png")

    def wait_for_element(self, selector: str, timeout: int = 10000):
        """Espera a que un elemento sea visible."""
        return self.page.wait_for_selector(selector, timeout=timeout)

    def verify_url_contains(self, text: str, timeout: int = 15000):
        """Verifica que la URL actual contenga un texto específico."""
        expect(self.page).to_have_url(text, timeout=timeout)