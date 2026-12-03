"""Page Objects de StockPilot."""
from .base_page import BasePage
from .dashboard_page import DashboardPage, DeleteModal
from .login_page import LoginPage
from .product_form_page import ProductFormPage

__all__ = ["BasePage", "DashboardPage", "DeleteModal", "LoginPage", "ProductFormPage"]
