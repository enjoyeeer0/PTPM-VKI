from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.ui import WebDriverWait


class SearchFilterPage:
    URL = "https://www.globalsqa.com/angularJs-protractor/SearchFilter/"

    _PAYEE = (By.ID, "input1")
    _ACCOUNT = (By.ID, "input2")
    _TYPE = (By.ID, "input3")
    _EXPENDITURE_PAYEE = (By.ID, "input4")
    _FIRST_ROW_NUMBER = (By.CSS_SELECTOR, "tbody tr:first-of-type td:first-child")
    _ROWS = (By.CSS_SELECTOR, "tbody tr")
    _CELLS = (By.TAG_NAME, "td")

    def __init__(self, driver: WebDriver):
        self._driver = driver

    def open(self) -> None:
        self._driver.set_page_load_timeout(30)
        self._driver.get(self.URL)
        WebDriverWait(self._driver, 15).until(
            lambda driver: driver.find_element(*self._FIRST_ROW_NUMBER).text.strip().isdigit(),
            message="Таблица Search Filter не загрузилась. Проверьте доступ к GlobalSQA и AngularJS.",
        )

    def search_by_payee(self, text: str) -> None:
        self._replace_text(self._PAYEE, text)

    def select_account(self, account: str) -> None:
        Select(self._driver.find_element(*self._ACCOUNT)).select_by_visible_text(account)

    def select_type(self, transaction_type: str) -> None:
        Select(self._driver.find_element(*self._TYPE)).select_by_visible_text(transaction_type)

    def search_by_expenditure_payee(self, text: str) -> None:
        self._replace_text(self._EXPENDITURE_PAYEE, text)

    def reset_filters(self) -> None:
        self.search_by_payee("")
        self.select_account("All Accounts")
        self.select_type("All Types")
        self.search_by_expenditure_payee("")

    def results(self) -> list[tuple[str, ...]]:
        rows = self._driver.find_elements(*self._ROWS)
        return [
            tuple(cell.text.strip() for cell in row.find_elements(*self._CELLS)[1:])
            for row in rows
        ]

    def _replace_text(self, locator: tuple[str, str], text: str) -> None:
        field = self._driver.find_element(*locator)
        # Очистка через клавиатуру вызывает событие ввода для AngularJS.
        field.send_keys(Keys.HOME, Keys.SHIFT, Keys.END, Keys.NULL, Keys.BACKSPACE)
        if text:
            field.send_keys(text)
