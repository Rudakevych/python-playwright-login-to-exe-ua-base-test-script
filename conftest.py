"""
Pytest + Playwright: фікстури та налаштування для exe.ua тестів.
Браузер: Firefox (задано в pytest.ini: --browser firefox).
"""
import os
import pytest


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    """Запуск у headless або з вікном."""
    return {
        **browser_type_launch_args,
        "headless": os.environ.get("HEADLESS", "1") == "1",
    }


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """Розмір viewport для стабільності."""
    return {
        **browser_context_args,
        "viewport": {"width": 1920, "height": 1080},
    }
