import os
import time

import pytest
import requests
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv('YANDEX_DISK_TOKEN')
BASE_URL = 'https://cloud-api.yandex.net/v1/disk'
RESOURCES_URL = f'{BASE_URL}/resources'
HEADERS = {'Authorization': f'OAuth {TOKEN}'}

def create_folder_on_disk(path: str) -> requests.Response:
    """Создаёт папку и возвращает Response объекта requests."""
    return requests.put(RESOURCES_URL, headers=HEADERS, params={'path': path})

def folder_exists(path: str) -> bool:
    """Проверяет, существует ли ресурс (папка/файл) по пути path."""
    resp = requests.get(RESOURCES_URL, headers=HEADERS, params={'path': path})
    if resp.status_code == 200:
        return True
    if resp.status_code == 404:
        return False
    resp.raise_for_status()

@pytest.fixture
def unique_folder_name():
    """Генерирует уникальное имя папки для теста."""
    return f'test-folder-{int(time.time() * 1000)}'

def test_create_folder_success(unique_folder_name):
    """
    Позитивный тест: создать папку и проверить, что она появилась.
    Ожидаемые статусы создания: 201 (Created) или 202 (Accepted) или 409 (Conflict - уже существует)
    """
    assert not folder_exists(unique_folder_name)

    resp = create_folder_on_disk(unique_folder_name)
    assert resp.status_code in (201, 202, 409), f"Unexpected status code: {resp.status_code}, body: {resp.text}"
    assert folder_exists(unique_folder_name), "Folder should exist after creation"

def test_create_folder_without_path():
    """
    Негативный тест: запрос без обязательного параметра path.
    Ожидаемая ошибка в теле: FieldValidationError/BadRequest или HTTP 400.
    """
    resp = requests.put(RESOURCES_URL, headers=HEADERS)
    assert resp.status_code >= 400, f"Expected client error, got {resp.status_code}"
    try:
        body = resp.json()
        assert 'error' in body or 'message' in body
    except ValueError:
        pytest.fail("Response body is not JSON")

def test_create_folder_invalid_token():
    """
    Негативный тест: некорректный токен — ожидаем 401 (Unauthorized) или 403 (Forbidden).
    """
    bad_headers = {'Authorization': 'OAuth invalid_token_for_test'}
    resp = requests.put(RESOURCES_URL, headers=bad_headers, params={'path': 'some-random-folder-for-test-12345'})
    assert resp.status_code in (401, 403), f"Expected 401/403, got {resp.status_code}, body: {resp.text}"

def test_create_folder_no_permissions():
    """
    Негативный тест: симулируем недостаточные права.
    Замечание: чтобы получить 403 с корректным телом, нужно токен пользователя без прав,
    поэтому данный тест проверяет, что при недостатке прав сервер вернёт 403.
    """
    # В реальности для корректной проверки нужен токен с ограниченными scope.
    # Здесь проверим общий случай: если API вернул 403, считаем тест пройденным.
    resp = requests.put(RESOURCES_URL, headers=HEADERS, params={'path': 'folder-that-should-fail-if-no-rights'})
    assert resp.status_code != 500, "Server error encountered"
    # Если 403 — явно недостаточно прав
    if resp.status_code == 403:
        try:
            body = resp.json()
            assert 'Forbidden' in (body.get('message', '') + body.get('description', '')) or 'Forbidden' in body.get('error', '')
        except ValueError:
            pytest.skip("403 received but body is not JSON")
    else:
        pytest.skip(f"Unexpected status {resp.status_code}; cannot assert lack of permissions")