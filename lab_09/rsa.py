import argparse
import math
import os
import random

# Статические параметры простых чисел для генерации ключей
P = 698516047048107676516949799683604343610531331202910977244920145367906212943851858873181245842440341286402193876679578773794976277643432994771357996055539617861603790655925613977534877101463575024808765998378277341134135085194505141447
Q = 702858387032036565789411333711911922650144236688180376276665351779426916320110042564384958634025908645228528266745657778159771969247876354975910715241106137445894250102381216289941198539768517625748344099635330154676624812922436004247


def mod_pow(base, exp, mod):
    """Модульное возведение в степень для больших чисел"""
    result = 1
    base %= mod
    while exp > 0:
        if exp & 1:
            result = (result * base) % mod
        base = (base * base) % mod
        exp >>= 1
    return result


def extended_gcd(a, b):
    """Расширенный алгоритм Евклида (итеративная версия для больших чисел)"""
    x0, x1 = 1, 0
    y0, y1 = 0, 1
    while b:
        q = a // b
        a, b = b, a % b
        x0, x1 = x1, x0 - q * x1
        y0, y1 = y1, y0 - q * y1
    return a, x0, y0


def mod_inverse(e, phi):
    """Нахождение обратного элемента по модулю"""
    gcd, x, _ = extended_gcd(e, phi)
    if gcd != 1:
        raise ValueError("Обратный элемент не существует")
    return (x % phi + phi) % phi


def find_public_exponent(phi):
    """Находит подходящую публичную экспоненту e"""
    # Сначала пробуем стандартные значения
    for e in [65537, 17, 3]:
        if e < phi and math.gcd(e, phi) == 1:
            return e

    # Если стандартные не подошли, ищем случайное
    for _ in range(1000):
        e = random.randint(3, min(phi-1, 2**256))
        if e % 2 == 1 and math.gcd(e, phi) == 1:
            return e

    # Последний вариант - последовательный поиск
    e = 3
    while e < phi:
        if math.gcd(e, phi) == 1:
            return e
        e += 2

    raise ValueError("Не удалось найти подходящее e")


def text_to_int(text):
    """Преобразует текст в большое целое число"""
    # Кодируем текст в байты
    text_bytes = text.encode('utf-8')
    # Преобразуем байты в целое число
    return int.from_bytes(text_bytes, byteorder='big')


def int_to_text(number):
    """Преобразует большое целое число обратно в текст"""
    # Определяем количество байтов
    byte_length = (number.bit_length() + 7) // 8
    # Преобразуем число в байты
    text_bytes = number.to_bytes(byte_length, byteorder='big')
    # Декодируем байты в текст
    return text_bytes.decode('utf-8')


def generate_keys():
    """Возвращает ключи RSA на базе фиксированных простых чисел."""
    if P.bit_length() < 512 or Q.bit_length() < 512:
        raise ValueError("p и q должны быть не менее 512 бит для безопасности")

    n = P * Q
    phi = (P - 1) * (Q - 1)
    e = find_public_exponent(phi)
    d = mod_inverse(e, phi)
    return {
        "p": P,
        "q": Q,
        "n": n,
        "phi": phi,
        "e": e,
        "d": d,
    }


def encrypt_message(message, *, e, n):
    """Шифрует строку и возвращает целое число."""
    message_int = text_to_int(message)
    if message_int >= n:
        raise ValueError("сообщение слишком велико для шифрования данным ключом")
    return mod_pow(message_int, e, n), message_int


def decrypt_message(cipher_int, *, d, n):
    """Расшифровывает целое число RSA в строку."""
    decrypted_int = mod_pow(cipher_int, d, n)
    return decrypted_int, int_to_text(decrypted_int)


def run_rsa(message):
    """Выполняет полный цикл RSA для строки и возвращает результаты."""
    keys = generate_keys()
    encrypted_int, message_int = encrypt_message(message, e=keys["e"], n=keys["n"])
    decrypted_int, decrypted_message = decrypt_message(
        encrypted_int, d=keys["d"], n=keys["n"]
    )
    return {
        "message": message,
        "message_int": message_int,
        "encrypted_int": encrypted_int,
        "decrypted_int": decrypted_int,
        "decrypted_message": decrypted_message,
        "keys": keys,
    }


def main():
    parser = argparse.ArgumentParser(description="Простая демонстрация RSA.")
    parser.add_argument(
        "--message",
        "-m",
        help="Сообщение для шифрования",
        default=os.environ.get("RSA_MESSAGE", "ARBUZIKI"),
    )
    args = parser.parse_args()

    try:
        result = run_rsa(args.message)
    except ValueError as err:
        print(f"Ошибка: {err}")
        return

    keys = result["keys"]
    n = keys["n"]
    phi = keys["phi"]

    print(f"\nВычисленные параметры:")
    print(f"n (первые 50 цифр): {str(n)}")
    print(f"Длина n в битах: {n.bit_length()}")
    print(f"φ(n) = (p-1)*(q-1) = {phi}")
    print(f"φ(n) (первые 50 цифр): {str(phi)[:50]}...")

    print(f"\nКлючи:")
    print(f"Открытый ключ (e, n):")
    print(f"e = {keys['e']}")
    print(f"n = {str(n)[:50]}...")

    print(f"\nСекретный ключ (d, n):")
    print(f"d = {str(keys['d'])[:50]}...")
    print(f"n = {str(n)[:50]}...")

    print(f"\nИсходное сообщение как число: {result['message_int']}")
    print(f"Зашифрованное число: {result['encrypted_int']}")
    print(f"Расшифрованное число: {result['decrypted_int']}")
    print(f"\nРезультаты:")
    print(f"Исходное сообщение: {result['message']}")
    print(f"Расшифрованное сообщение: {result['decrypted_message']}")


if __name__ == "__main__":
    main()
