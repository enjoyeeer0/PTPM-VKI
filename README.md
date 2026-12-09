# Лабораторная работа №6. UI-тесты Search Filter

Девять автоматизированных тестов проверяют страницу Search Filter на GlobalSQA с помощью Selenium WebDriver, `unittest` и паттерна Page Object Model. [Условие работы](https://github.com/Redsus228/PTPM-VKI/tree/Lab_6) · [Search Filter](https://www.globalsqa.com/angularJs-protractor/SearchFilter/)

## Запуск в Windows

Распакуй архив и дважды щёлкни `Run_Lab_6.cmd`. Понадобятся Python 3.11 или новее, Google Chrome и доступ к GlobalSQA. Первый запуск лучше сделать заранее. Скрипт установит Selenium и запустит девять проверок.

Для запуска вручную из PowerShell открой папку `Lab_6` и введи команды.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

По умолчанию Chrome запускается без видимого окна. Команда `Run_Lab_6.cmd show` запускает один сценарий с видимым браузером. Аналогичная команда для PowerShell приведена ниже.

```powershell
$env:SHOW_BROWSER = '1'
.\.venv\Scripts\python.exe -m unittest discover -s tests -v -k test_applies_account_and_payee_filters_together
Remove-Item Env:SHOW_BROWSER
```

Комплект для показа включает официальный ChromeDriver для Chrome `158.0.8127` на Windows 64-bit. Файл `Run_Lab_6.cmd` использует его при подходящей версии Chrome. Для другого Chrome Selenium пробует подобрать драйвер. Если автоматическая загрузка не удалась, скачай драйвер для установленной версии, распакуй `chromedriver.exe` рядом с `Run_Lab_6.cmd` и запусти скрипт снова. [Как подобрать версию ChromeDriver](https://developer.chrome.com/docs/chromedriver/downloads/version-selection)

```powershell
$env:CHROMEDRIVER = 'C:\Tools\chromedriver.exe'
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Проверки

| Сценарий | Ожидаемый результат |
|---|---|
| Открытие страницы | Видны все 5 операций. |
| Payee содержит `internet` | Две операции `InternetBill`. |
| Account = `Cash` | Три операции по наличному счёту. |
| Type = `INCOME` | Только `Salary`. |
| Type = `EXPENDITURE` | Четыре расходные операции. |
| Expenditure Payees содержит `Power` | Только `PowerBill`. |
| Account = `Bank Savings` и Payee содержит `Internet` | Одна операция `InternetBill` на 500. |
| Поиск по неизвестному имени | Таблица без строк результатов. |
| Сброс всех фильтров | Возвращаются все 5 операций. |

### Что объяснить на защите

1. `pages/search_filter_page.py` — объект страницы. Локаторы полей и строк таблицы хранятся внутри класса. Имена вроде `select_account` описывают действия пользователя.
2. `tests/test_search_filter.py` — сценарии. Тесты вызывают методы объекта страницы, затем сравнивают строки таблицы с ожидаемыми данными.
3. `setUp` открывает новый Chrome и ждёт загрузки таблицы. `tearDown` закрывает браузер после каждого теста. Если страница не загрузилась при открытии, браузер закрывается сразу.
4. Вручную на странице можно ввести `Internet`, выбрать `Bank Savings` и показать одну строку на 500. Затем очистить поле и выбрать `All Accounts`, чтобы вернуть таблицу целиком.
