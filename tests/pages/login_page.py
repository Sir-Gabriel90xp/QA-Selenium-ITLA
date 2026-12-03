"""Page Object: pantalla de inicio de sesión."""
from __future__ import annotations

from .base_page import BasePage, testid


class LoginPage(BasePage):
    PATH = "/login"

    TITLE = testid("login-title")
    USERNAME = testid("username-input")
    PASSWORD = testid("password-input")
    SUBMIT = testid("login-button")
    LOGIN_ERROR = testid("login-error")
    LOGIN_ERROR_MESSAGE = testid("login-error-message")
    DEMO_CREDENTIALS = testid("demo-credentials")

    def open(self) -> "LoginPage":
        super().open()
        self.wait_loaded()
        return self

    def wait_loaded(self) -> "LoginPage":
        self.find_visible(self.TITLE)
        self.find_visible(self.USERNAME)
        return self

    def login(self, username: str, password: str) -> None:
        """Completa el formulario y lo envía, esperando la respuesta del servidor."""
        self.type(self.USERNAME, username)
        self.type(self.PASSWORD, password)
        self.click_and_wait_reload(self.SUBMIT)

    def login_error(self) -> str:
        self.find_visible(self.LOGIN_ERROR)
        return self.find_visible(self.LOGIN_ERROR_MESSAGE).text

    def username_value(self) -> str:
        return self.find_visible(self.USERNAME).get_attribute("value")

    def password_value(self) -> str:
        return self.find_visible(self.PASSWORD).get_attribute("value")
