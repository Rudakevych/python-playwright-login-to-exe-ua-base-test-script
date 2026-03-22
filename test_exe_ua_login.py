"""
Автоматизований тест входу на exe.ua
Облікові дані беруться з змінних середовища EXE_UA_EMAIL та EXE_UA_PASSWORD
(їх задає run_tests.sh — запитує в консолі перед запуском).
"""
import os
import re
import pytest
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError

# Константи
BASE_URL = "https://exe.ua/"
SUBMIT_BUTTON_XPATH = "//input[@value='Увійти']"
EMAIL_XPATH = "//input[@name='login']"
PASSWORD_XPATH = "//input[@name='password']"
LOGOUT_TEXT = "Вийти"
USER_PROFILE_HREF = "/my/"
DEFAULT_TIMEOUT_MS = 15_000

# Паттерни підозрілого вводу (SQL-injection)
SQL_INJECTION_PATTERNS = re.compile(
    r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|UNION|EXEC|EXECUTE|OR\s+1\s*=\s*1)\b|['\";]\s*--|/\*|\*/|;\s*DROP)",
    re.IGNORECASE,
)


def _get_and_validate_credentials() -> tuple[str, str]:
    """Читає EXE_UA_EMAIL та EXE_UA_PASSWORD з середовища; перевіряє порожні та SQL-injection."""
    email = (os.environ.get("EXE_UA_EMAIL") or "").strip()
    password = (os.environ.get("EXE_UA_PASSWORD") or "").strip()

    if not email or not password:
        pytest.fail(
            "Помилка: не задано облікові дані. Запустіть тести через ./run_tests.sh "
            "(скрипт запитає email та пароль) або встановіть EXE_UA_EMAIL та EXE_UA_PASSWORD."
        )

    if SQL_INJECTION_PATTERNS.search(email) or SQL_INJECTION_PATTERNS.search(password):
        pytest.fail(
            "Помилка: виявлено недозволені символи або підозрілий ввід (SQL-injection). "
            "Перевірте значення EXE_UA_EMAIL та EXE_UA_PASSWORD."
        )

    return email, password


def test_exe_ua_login_flow(page: Page):
    """
    1. Відкрити головну exe.ua
    2. Натиснути «Вхід» у хедері
    3. Заповнити email та password, натиснути «Увійти»
    4. Перевірити наявність «Вийти» та посилання з href /my/
    """
    page.set_default_timeout(DEFAULT_TIMEOUT_MS)
    try:
        email, password = _get_and_validate_credentials()

        # 1. Відкрити головну сторінку
        page.goto(BASE_URL, wait_until="domcontentloaded")
        page.wait_for_load_state("networkidle", timeout=DEFAULT_TIMEOUT_MS)

        # 2. Натиснути кнопку входу в хедері
        login_in_header = page.locator(
            f"a:has-text('Вхід'), button:has-text('Вхід')"
        ).first
        login_in_header.wait_for(state="visible", timeout=DEFAULT_TIMEOUT_MS)
        login_in_header.click()
        page.wait_for_load_state("domcontentloaded")

        # 3. Заповнити форму: email та password
        email_field = page.locator(EMAIL_XPATH)
        email_field.wait_for(state="visible", timeout=DEFAULT_TIMEOUT_MS)
        email_field.fill(email)

        password_field = page.locator(PASSWORD_XPATH)
        password_field.wait_for(state="visible", timeout=DEFAULT_TIMEOUT_MS)
        password_field.fill(password)

        # 4. Натиснути кнопку входу
        submit_btn = page.locator(SUBMIT_BUTTON_XPATH)
        submit_btn.wait_for(state="visible", timeout=DEFAULT_TIMEOUT_MS)
        submit_btn.click()

        # Чекати завершення навігації після відправки форми
        page.wait_for_load_state("networkidle", timeout=DEFAULT_TIMEOUT_MS)

        # 5. Перевірка успішного входу
        logout_el = page.get_by_text(LOGOUT_TEXT, exact=False).first
        try:
            logout_el.wait_for(state="visible", timeout=DEFAULT_TIMEOUT_MS)
        except PlaywrightTimeoutError:
            pytest.fail(
                f"Після входу не знайдено елемент з текстом «{LOGOUT_TEXT}». "
                "Можливо, логін не виконано або змінилася верстка."
            )

        profile_link = page.locator(f"a[href*='{USER_PROFILE_HREF}']").first
        try:
            profile_link.wait_for(state="visible", timeout=DEFAULT_TIMEOUT_MS)
        except PlaywrightTimeoutError:
            pytest.fail(
                f"Після входу не знайдено посилання з href, що містить «{USER_PROFILE_HREF}». "
                "Можливо, логін не виконано або змінилася панель."
            )

        current_url = page.url
        assert BASE_URL in current_url or USER_PROFILE_HREF in current_url, (
            f"Очікувалась сторінка exe.ua після входу, отримано: {current_url}"
        )

    except PlaywrightTimeoutError as e:
        pytest.fail(f"Таймаут очікування елемента або дії: {e.message}")
    except Exception as e:
        pytest.fail(
            f"Неочікувана помилка під час виконання тесту: {type(e).__name__}: {e}"
        )
