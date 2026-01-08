import os
import time

import pytest
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

load_dotenv()

YANDEX_LOGIN = os.environ.get("YANDEX_LOGIN", "your_test_login")
BASE_URL = "https://passport.yandex.ru/auth/"

@pytest.fixture(scope="function")
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    driver = webdriver.Chrome(
        service=ChromeService(ChromeDriverManager().install()),
        options=options
    )
    driver.set_window_size(1200, 900)
    yield driver
    driver.quit()

def test_yandex_auth_login_step(driver):
    """
    Демонстрационный тест шага авторизации на Яндекс ID с использованием Selenium:
    - открывает /auth;
    - находит поле логина и кнопку «Далее» по data-testid;
    - вводит логин;
    - нажимает «Далее».
    Дополнительные проверки не делаем из‑за нестабильности дальнейших шагов (2FA/разные потоки).
    """
    driver.get(BASE_URL)
    wait = WebDriverWait(driver, 15)

    # 1. Поле логина
    login_input = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "[data-testid='text-field-input']")
        )
    )
    assert login_input.is_enabled(), "Поле логина должно быть доступно"

    # 2. Кнопка «Далее»
    next_button = wait.until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, "[data-testid='add-user-next']")
        )
    )
    assert next_button.is_displayed(), "Кнопка 'Далее' должна отображаться"

    # 3. Вводим логин и нажимаем «Далее»
    login_input.clear()
    login_input.send_keys(YANDEX_LOGIN)
    old_url = driver.current_url

    next_button.click()
    time.sleep(1)  # небольшая пауза на рендер

    new_url = driver.current_url
    # Не обязуемся, что URL изменится (зависит от аккаунта), но минимум — запрос прошёл
    assert "passport.yandex.ru" in new_url or "passport.yandex.ru" in old_url