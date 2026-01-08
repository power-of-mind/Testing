import re
import pytest

def check_month(month: int) -> str:
    """
    Ищет сезон по порядковому номеру месяца.
    Возвращает название сезона. При некорректно введенных данных возвращает
    'Некорректный номер месяца'
    """
    if not isinstance(month, int) or not (1 <= month <= 12):
        return 'Некорректный номер месяца'
    if month in (12, 1, 2):
        return 'Зима'
    elif 3 <= month <= 5:
        return 'Весна'
    elif 6 <= month <= 8:
        return 'Лето'
    else:
        return 'Осень'

@pytest.mark.parametrize('month', [12, 1, 2])
def test_winter(month):
    assert check_month(month) == 'Зима'

@pytest.mark.parametrize('month', [3, 4, 5])
def test_spring(month):
    assert check_month(month) == 'Весна'

@pytest.mark.parametrize('month', [6, 7, 8])
def test_summer(month):
    assert check_month(month) == 'Лето'

@pytest.mark.parametrize('month', [9, 10, 11])
def test_autumn(month):
    assert check_month(month) == 'Осень'

@pytest.mark.parametrize('month', [0, 13, 100])
def test_invalid(month):
    assert check_month(month) == 'Некорректный номер месяца'

def check_distance(hare_distance: list[float], turtle_distance: list[float]) -> str:
    """
    Определяет победителя по сумме пройденных дистанций.

    Аргументы:
    - hare_distance: список чисел для зайца
    - turtle_distance: список чисел для черепахи

    Возвращает:
    строку с результатом: 'Победил заяц', 'Победила дружба', 'Победила черепаха'
    или 'Список не может быть пустым', если один из списков пустой.
    """
    if not hare_distance or not turtle_distance:
        return 'Список не может быть пустым'

    hare_all = sum(hare_distance)
    turtle_all = sum(turtle_distance)

    if hare_all > turtle_all:
        return 'Победил заяц'
    if hare_all == turtle_all:
        return 'Победила дружба'
    return 'Победила черепаха'

@pytest.mark.parametrize(
    'hare_distance, turtle_distance, expected',
    [
        ([4, 5, 6], [1, 2, 3], 'Победил заяц'),
        ([1, 2, 4], [7, 8, 9], 'Победила черепаха'),
        ([1, 2, 3], [1, 2, 3], 'Победила дружба'),
        ([], [1, 2, 3], 'Список не может быть пустым'),
    ],
)

def test_check_distance(hare_distance, turtle_distance, expected):
    assert check_distance(hare_distance, turtle_distance) == expected

def palindrome(phrases: list[str]) -> list[str]:
    """
    Возвращает список тех фраз из входного списка, которые являются палиндромами,
    если игнорировать пробелы, регистр и любые небуквенно-цифровые символы.
    """
    result: list[str] = []
    for phrase in phrases:
        cleaned = re.sub(r'[^0-9A-Za-zА-Яа-яёЁ]', '', phrase).lower()
        if cleaned and cleaned == cleaned[::-1]:
            result.append(phrase)
    return result

@pytest.mark.parametrize(
    "phrases, expected",
    [
        (
            [
                'нажал кабан на баклажан',
                'ДОМ как комод',
                'рвал дед, лавр',
                'азот калий и лактоза',
                'а собака боса',
                'тонет енот',
                'карман МРАК',
                'пуст суп',
            ],
            [
                'нажал кабан на баклажан',
                'рвал дед, лавр',
                'азот калий и лактоза',
                'а собака боса',
                'тонет енот',
                'пуст суп',
            ],
        ),
    ],
)
def test_palindrome(phrases, expected):
    assert palindrome(phrases) == expected