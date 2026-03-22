## Сценарій тесту

1. Відкрити головну сторінку exe.ua
2. Натиснути в хедері кнопку «Вхід»
3. Заповнити форму: email та пароль
4. Натиснути кнопку входу
5. Перевірити успішний вхід

## Встановлення

### 1. Створити віртуальне середовище та встановити залежності

```bash
cd exe_ua_playwright
python3 -m venv venv
source venv/bin/activate     
pip install -r requirements.txt
```

### 2. Встановити браузери Playwright

```bash
playwright install firefox
```

Браузер **Firefox** задано в `pytest.ini` (`--browser firefox`).

## Облікові дані та запуск

**Рекомендовано:** запускати тести через скрипт — він запитає email та пароль у консолі і перевірить їх (порожні значення, SQL-injection):

```bash
chmod +x run_tests.sh
./run_tests.sh -v
```

Скрипт запитує «Введіть email» та «Введіть пароль», експортує їх у `EXE_UA_EMAIL` та `EXE_UA_PASSWORD` і запускає pytest. Додаткові аргументи передаються в pytest, наприклад:

```bash
./run_tests.sh -v -s
HEADLESS=0 ./run_tests.sh -v -s
```

Альтернатива — задати змінні вручну (не комітити паролі):

```bash
export EXE_UA_EMAIL="your@email.com"
export EXE_UA_PASSWORD="your_password"
pytest test_exe_ua_login.py -v
```

## Запуск тестів

Звичайний запуск (headless; потрібні EXE_UA_EMAIL та EXE_UA_PASSWORD):

```bash
pytest test_exe_ua_login.py -v
```

З виводом логів:

```bash
pytest test_exe_ua_login.py -v -s
```

У **видимому** вікні Firefox (для відлагодження):

```bash
HEADLESS=0 pytest test_exe_ua_login.py -v -s
```

## Структура проєкту

| Файл | Опис |
|------|------|
| `run_tests.sh` | BASH-скрипт: запитує email та пароль у консолі, перевіряє їх, запускає pytest |
| `test_exe_ua_login.py` | Тест сценарію входу |
| `conftest.py` | Фікстури pytest (Firefox, viewport, headless) |
| `requirements.txt` | Залежності Python |
| `README.md` | Ця інструкція |

## Обробка помилок

У тесті перехоплюються:

- **PlaywrightTimeoutError** — таймаут очікування елемента або дії (зрозуміле повідомлення через `pytest.fail`)
- Інші винятки — перетворюються на повідомлення тесту

Браузер завжди закривається після тесту за рахунок фікстури `page` з pytest-playwright.
