import math
from typing import List, IO


def sieve_of_eratosthenes(limit: int) -> List[int]:
    """
    Решето Эратосфена для нахождения всех простых чисел до заданного предела.
    
    Args:
        limit: Верхняя граница для поиска простых чисел
        
    Returns:
        Список простых чисел до limit
    """
    if limit < 2:
        return []

    # Инициализируем массив, где True означает, что число простое
    is_prime = [True] * (limit + 1)
    is_prime[0] = is_prime[1] = False

    # Применяем решето Эратосфена
    for i in range(2, int(math.sqrt(limit)) + 1):
        if is_prime[i]:
            # Помечаем все кратные i как составные
            for j in range(i * i, limit + 1, i):
                is_prime[j] = False

    # Собираем все простые числа
    primes = [i for i in range(2, limit + 1) if is_prime[i]]
    return primes


def generate_primes(primes: List[int], pw: IO):
    """Генерация простых чисел путём многократного перемножения входного набора заведомо простых."""
    # Список простых чисел с остатком при делении по модулю 3 = 1
    mod3_1 = []
    # Список чисел признанных простыми функцией add_if_prime()
    l = []
    three = 3
    two = 2

    # Цикл обработки простых чисел из входного параметра
    for k in range(len(primes) - 1):
        # Рассматриваемое простое число (a)
        seed = primes[k]
        # Удвоенное простое число (2a)
        s2 = seed * 2
        # Остаток при делении `a` на 3
        r0 = seed % three

        # Проверка на остаток = 1
        if r0 == 1:
            mod3_1.append(seed)

        # Цикл по тем простым числам, с которыми данное число пока что не перемножалось
        for i in range(k + 1, len(primes)):
            p = primes[i]
            r = p % three

            # Если остатки от деления равны, пару игнорируем из-за делимости на 3
            if r == r0:
                continue
            else:
                add_if_prime(p, seed, s2, two, l)

    # Фиксируем ссылку на полученные результаты перемножений
    ps = l

    # Цикл перемножения ранее найденных простых с простыми ≡ 1 mod 3
    while True:
        if l:
            print(f"found {len(l)}, bits={l[0].bit_length()}")
        l = []

        for k in range(len(ps)):
            seed = ps[k]
            s2 = seed * 2

            # Перемножаем с простыми ≡ 1 mod 3
            for i in range(len(mod3_1)):
                add_if_prime(mod3_1[i], seed, s2, two, l)

            # Ограничение мощности генерации в зависимости от разрядности
            n = 100000
            if l:
                bit_length = l[0].bit_length()
                if bit_length < 700:
                    n = 10
                elif bit_length < 800:
                    n = 20
                elif bit_length < 900:
                    n = 40

            if len(l) > n:
                break

        # Записываем все полученные простые в выходной поток
        for prime in l:
            pw.write(str(prime) + '\n')
        pw.flush()

        if not l:
            break
        ps = l

    print("Done")


def add_if_prime(a: int, b: int, b2: int, two: int, l: List[int]):
    """Проверка числа на простоту и добавление в список если оно простое."""
    a2 = a * 2
    fp = b * a2  # = 2*a*b
    n = fp + 1   # probablyPrime = prime1*prime2*2+1

    r = None

    # Первая серия проверок псевдопростоты
    if a2 < b:
        r = pow(two, a2, n)
    elif a < b2:
        r = pow(two, a, n)

    if r is not None and r == 1:
        return

    r = None

    # Вторая серия проверок псевдопростоты
    if b2 < a:
        r = pow(two, b2, n)
    elif b < a2:
        r = pow(two, b, n)

    if r is not None and r == 1:
        return

    # Детерминированная проверка простоты
    r = pow(two, fp // 2, n)
    if r != 1:
        return

    l.append(n)

# Примеры использования с решетом Эратосфена


def example_usage():
    """Различные способы использования с генерацией начальных простых через решето"""

    print("Генерация начальных простых чисел решетом Эратосфена...")

    # Пример 1: Небольшой набор для тестирования
    print("\nПример 1: Малый набор (простые до 100)")
    small_primes = sieve_of_eratosthenes(100)
    print(f"Найдено {len(small_primes)} начальных простых: {small_primes}")

    with open("small_primes.txt", "w") as f:
        generate_primes(small_primes, f)

    # Пример 2: Больший набор для генерации более крупных простых
    print("\nПример 2: Средний набор (простые до 1000)")
    medium_primes = sieve_of_eratosthenes(1000)
    print(f"Найдено {len(medium_primes)} начальных простых")

    with open("medium_primes.txt", "w") as f:
        generate_primes(medium_primes, f)

    # Пример 3: Самый большой набор
    print("\nПример 3: Большой набор (простые до 10000)")
    large_primes = sieve_of_eratosthenes(10000)
    print(f"Найдено {len(large_primes)} начальных простых")

    with open("large_primes.txt", "w") as f:
        generate_primes(large_primes, f)


def generate_primes_with_sieve(limit: int, output_file: str):
    """
    Удобная функция для генерации простых чисел с автоматическим созданием начального набора.
    
    Args:
        limit: Верхняя граница для решета Эратосфена
        output_file: Имя файла для сохранения результатов
    """
    print(f"Генерация начальных простых до {limit}...")
    initial_primes = sieve_of_eratosthenes(limit)
    print(f"Найдено {len(initial_primes)} начальных простых чисел")

    print(f"Запуск основной генерации...")
    with open(output_file, "w") as f:
        generate_primes(initial_primes, f)

    print(f"Результаты сохранены в {output_file}")


# Быстрый тест
if __name__ == "__main__":
    # Быстрая генерация для демонстрации
    print("\nБыстрая демонстрация генерации:")
    demo_primes = sieve_of_eratosthenes(100000)
    with open("demo_primes.txt", "w") as f:
        # Используем только первые 10 для скорости
        generate_primes(demo_primes, f)

    # Чтение и вывод результатов
    with open("demo_primes.txt", "r") as f:
        generated = [line.strip() for line in f if line.strip()]

    if generated:
        print(f"Сгенерировано {len(generated)} простых чисел")
        print("Примеры сгенерированных простых:")
        for i, prime in enumerate(generated[-6:]):
            print(f"  {i+1}. {prime} (бит: {int(prime).bit_length()})")
    else:
        print("Не удалось сгенерировать простые числа")
