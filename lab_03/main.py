import math
from collections import Counter

# Попытка импортировать SciPy для вычисления p-value
try:
    from scipy.stats import chi2, norm
except ImportError:
    print("Ошибка: для выполнения тестов требуется библиотека SciPy.")
    print("Пожалуйста, установите ее с помощью команды: pip install scipy")
    exit()

# Уровень значимости (альфа) для принятия решения
SIGNIFICANCE_LEVEL = 0.05

def serial_test(binary_sequence):
    """
    Сериальный тест (two-bit test).
    Проверяет равномерность распределения пар "00", "01", "10", "11".
    """
    print("--- 1. Сериальный тест ---")
    n = len(binary_sequence)
    if n < 2:
        print("Последовательность слишком коротка для теста.")
        return

    # Используем непересекающиеся пары
    num_pairs = n // 2
    
    # Подсчет количества каждой пары
    counts = {
        "00": binary_sequence.count("00", 0, num_pairs * 2),
        "01": binary_sequence.count("01", 0, num_pairs * 2),
        "10": binary_sequence.count("10", 0, num_pairs * 2),
        "11": binary_sequence.count("11", 0, num_pairs * 2)
    }
    # Примечание: простой .count() может считать пересекающиеся, 
    # лучше сделать это вручную для непересекающихся.
    c = Counter(binary_sequence[i:i+2] for i in range(0, num_pairs * 2, 2))
    counts = {"00": c.get("00",0), "01": c.get("01",0), "10": c.get("10",0), "11": c.get("11",0)}

    if num_pairs == 0:
        print("Недостаточно данных для формирования пар.")
        return

    # Ожидаемое количество каждой пары в случайной последовательности
    expected_count = num_pairs / 4.0
    
    # Расчет статистики хи-квадрат
    chi2_statistic = sum([(count - expected_count)**2 / expected_count for count in counts.values()])
    
    # Степени свободы: количество категорий (4) минус 1
    df = 3
    
    # P-value: вероятность получить такую же или более экстремальную статистику
    p_value = chi2.sf(chi2_statistic, df)
    
    passed = p_value >= SIGNIFICANCE_LEVEL

    print(f"Количество пар для анализа: {num_pairs}")
    print(f"Подсчет пар: {counts}")
    print(f"Статистика хи-квадрат (χ²): {chi2_statistic:.4f}")
    print(f"P-value: {p_value:.4f}")
    print(f"Результат: {'Тест пройден' if passed else 'Тест НЕ пройден'} (при α = {SIGNIFICANCE_LEVEL})")
    print("-" * 26 + "\n")


def correlation_test(binary_sequence, gap=1):
    """
    Корреляционный тест.
    Проверяет зависимость между битами на заданном расстоянии (gap).
    """
    print(f"--- 2. Корреляционный тест (сдвиг = {gap}) ---")
    n = len(binary_sequence)
    if n <= gap:
        print("Последовательность слишком коротка для теста с таким сдвигом.")
        return
        
    # Количество совпадений битов A(d)
    matches = sum(1 for i in range(n - gap) if binary_sequence[i] == binary_sequence[i + gap])
    
    # Расчет Z-статистики
    n_minus_gap = n - gap
    numerator = matches - (n_minus_gap / 2.0)
    denominator = math.sqrt(n_minus_gap / 4.0)
    
    if denominator == 0:
        print("Невозможно рассчитать статистику (нулевой знаменатель).")
        return
        
    z_score = numerator / denominator
    
    # Двусторонний тест, поэтому p-value = 2 * (1 - CDF(|Z|))
    p_value = 2 * norm.sf(abs(z_score))
    
    passed = p_value >= SIGNIFICANCE_LEVEL

    print(f"Количество сравниваемых пар: {n_minus_gap}")
    print(f"Количество совпадений: {matches}")
    print(f"Статистика (Z-score): {z_score:.4f}")
    print(f"P-value: {p_value:.4f}")
    print(f"Результат: {'Тест пройден' if passed else 'Тест НЕ пройден'} (при α = {SIGNIFICANCE_LEVEL})")
    print("-" * 26 + "\n")


def poker_test(binary_sequence, m=4):
    """
    Покер-тест.
    Проверяет равномерность распределения блоков заданной длины (m).
    """
    print(f"--- 3. Покер-тест (длина блока m = {m}) ---")
    n = len(binary_sequence)
    num_blocks = n // m
    
    if num_blocks == 0:
        print(f"Последовательность слишком коротка для формирования блоков длины {m}.")
        return

    # Подсчет количества каждого уникального блока
    counts = Counter(binary_sequence[i:i+m] for i in range(0, num_blocks * m, m))
    
    # Сумма квадратов количеств
    sum_of_squares = sum(count**2 for count in counts.values())
    
    # Расчет статистики хи-квадрат
    chi2_statistic = ((2**m / num_blocks) * sum_of_squares) - num_blocks
    
    # Степени свободы: 2^m - 1
    df = 2**m - 1
    
    # P-value
    p_value = chi2.sf(chi2_statistic, df)
    
    passed = p_value >= SIGNIFICANCE_LEVEL

    print(f"Количество блоков для анализа: {num_blocks}")
    print(f"Статистика хи-квадрат (χ²): {chi2_statistic:.4f}")
    print(f"P-value: {p_value:.4f}")
    print(f"Результат: {'Тест пройден' if passed else 'Тест НЕ пройден'} (при α = {SIGNIFICANCE_LEVEL})")
    print("-" * 26 + "\n")


def run_all_tests():
    """
    Главная функция для запуска всех тестов.
    """
    try:
        # Читаем зашифрованный файл, используя 'latin-1' для корректной обработки байтов
        with open("output_encrypted.txt", 'r', encoding='latin-1') as f:
            encrypted_text = f.read()
    except FileNotFoundError:
        print("Ошибка: Файл 'output_encrypted.txt' не найден.")
        print("Пожалуйста, сначала запустите ваш скрипт шифрования, чтобы сгенерировать этот файл.")
        return

    if not encrypted_text:
        print("Файл 'output_encrypted.txt' пуст. Нечего анализировать.")
        return

    # Преобразуем текст в единую бинарную последовательность
    # binary_sequence = ''.join(format(ord(char), '08b') for char in encrypted_text)
    binary_sequence = ''.join(format(ord(char), 'b') for char in encrypted_text)
    print(f"Анализ файла 'output_encrypted.txt'")
    print(f"Длина бинарной последовательности: {len(binary_sequence)} бит.\n")
    
    # Запускаем тесты
    serial_test(binary_sequence)
    correlation_test(binary_sequence, gap=1) # Можно изменить gap, например, на 2 или 8
    poker_test(binary_sequence, m=4) # Стандартный размер блока - 4 бита


if __name__ == "__main__":
    run_all_tests()