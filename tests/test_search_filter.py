import os
import unittest

from selenium import webdriver
from selenium.webdriver.chrome.service import Service

from pages.search_filter_page import SearchFilterPage


RENT = ("Cash", "EXPENDITURE", "HouseRent", "1000")
INTERNET_BANK = ("Bank Savings", "EXPENDITURE", "InternetBill", "500")
INTERNET_CASH = ("Cash", "EXPENDITURE", "InternetBill", "1200")
SALARY = ("Bank Savings", "INCOME", "Salary", "5000")
POWER = ("Cash", "EXPENDITURE", "PowerBill", "200")
ALL_TRANSACTIONS = [RENT, INTERNET_BANK, INTERNET_CASH, SALARY, POWER]


class SearchFilterTests(unittest.TestCase):
    def setUp(self):
        options = webdriver.ChromeOptions()
        if os.environ.get("SHOW_BROWSER") != "1":
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1280,900")
        options.page_load_strategy = "eager"
        service = Service(executable_path=os.environ.get("CHROMEDRIVER"))
        self.driver = webdriver.Chrome(service=service, options=options)
        self.page = SearchFilterPage(self.driver)
        try:
            self.page.open()
        except Exception:
            self.driver.quit()
            raise

    def tearDown(self):
        self.driver.quit()

    def test_shows_all_transactions_by_default(self):
        self.assertEqual(self.page.results(), ALL_TRANSACTIONS)

    def test_filters_by_partial_payee_name(self):
        self.page.search_by_payee("internet")
        self.assertEqual(self.page.results(), [INTERNET_BANK, INTERNET_CASH])

    def test_filters_by_account(self):
        self.page.select_account("Cash")
        self.assertEqual(self.page.results(), [RENT, INTERNET_CASH, POWER])

    def test_filters_by_income_type(self):
        self.page.select_type("INCOME")
        self.assertEqual(self.page.results(), [SALARY])

    def test_filters_by_expenditure_type(self):
        self.page.select_type("EXPENDITURE")
        self.assertEqual(self.page.results(), [RENT, INTERNET_BANK, INTERNET_CASH, POWER])

    def test_filters_by_expenditure_payee(self):
        self.page.search_by_expenditure_payee("Power")
        self.assertEqual(self.page.results(), [POWER])

    def test_applies_account_and_payee_filters_together(self):
        self.page.select_account("Bank Savings")
        self.page.search_by_payee("Internet")
        self.assertEqual(self.page.results(), [INTERNET_BANK])

    def test_shows_empty_results_for_unknown_payee(self):
        self.page.search_by_payee("NoSuchPayee9876")
        self.assertEqual(self.page.results(), [])

    def test_reset_restores_all_transactions(self):
        self.page.search_by_payee("Internet")
        self.page.select_account("Bank Savings")
        self.page.select_type("EXPENDITURE")
        self.page.search_by_expenditure_payee("Power")
        self.assertEqual(self.page.results(), [])

        self.page.reset_filters()

        self.assertEqual(self.page.results(), ALL_TRANSACTIONS)
