def generate_gamma(l, s, N=1024):
    register = [1] * l
    gamma = ""

    for _ in range(N):
        xor_result = register[0] ^ register[l - s]
        gamma += str(register[-1])
        register[1:] = register[:-1]
        register[0] = xor_result
    return gamma

def save_to_file(filename, data):
    try:
        with open(filename, 'w') as f:
            f.write(data)
        print(f"\nУспешная запись в файл '{filename}'")
    except IOError as e:
        print(f"\nОшибка при записи в файл: {e}")

def read_from_file(filename):
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"Ошибка: Файл '{filename}' не найден.")
        return None
    except IOError as e:
        print(f"Ошибка при чтении файла '{filename}': {e}")
        return None

def text_to_binary(text):
    # Кодируем строку в байты UTF-8, затем каждый байт представляем в виде 8-битной строки
    return ''.join(format(byte, '08b') for byte in text.encode('utf-8'))

def binary_to_text(binary_string):
    # Разбиваем бинарную строку на 8-битные чанки
    byte_chunks = [binary_string[i:i+8] for i in range(0, len(binary_string), 8)]
    # Преобразуем каждый чанк в целое число, а затем в байт
    byte_array = bytearray(int(chunk, 2) for chunk in byte_chunks)
    return byte_array.decode('utf-8')

def xor_cipher(binary_text, gamma):
    encrypted_bits = []
    gamma_len = len(gamma)
    for i, text_bit in enumerate(binary_text):
        gamma_bit = gamma[i % gamma_len]  # для циклического повторения гаммы
        xor_result = int(text_bit) ^ int(gamma_bit)
        encrypted_bits.append(str(xor_result))
    return "".join(encrypted_bits)

if __name__ == "__main__":
    L_LENGTH = 71
    S_OFFSET = 7
    N_ITERATIONS = 1024

    GAMMA_FILE = "lab_02/gamma.txt"
    INPUT_FILE = "lab_02/input.txt"
    ENCRYPTED_FILE = "lab_02/encrypted.txt"
    DECRYPTED_FILE = "lab_02/decrypted.txt"
    
    initial_text = read_from_file(INPUT_FILE)
    # initial_text = "One day a good King and his beautiful Queen have a baby"
    # save_to_file(INPUT_FILE, initial_text)

    generated_gamma = generate_gamma(l=L_LENGTH, s=S_OFFSET, N=N_ITERATIONS)
    save_to_file(GAMMA_FILE, generated_gamma)

    text_to_encrypt = read_from_file(INPUT_FILE)
    gamma_key = read_from_file(GAMMA_FILE)

    if text_to_encrypt and gamma_key:
        binary_original_text = text_to_binary(text_to_encrypt)
        encrypted_binary = xor_cipher(binary_original_text, gamma_key)
        save_to_file(ENCRYPTED_FILE, encrypted_binary)

    encrypted_data = read_from_file(ENCRYPTED_FILE)
    if encrypted_data and gamma_key:
        decrypted_binary = xor_cipher(encrypted_data, gamma_key)
        decrypted_text = binary_to_text(decrypted_binary)
        save_to_file(DECRYPTED_FILE, decrypted_text)
        
        print(f"Исходный текст: {initial_text}")
        print(f"Расшифрованный текст: {decrypted_text}")
        
        if initial_text == decrypted_text:
            print("\nУСПЕХ: Исходный и расшифрованный тексты совпадают!")
        else:
            print("\nОШИБКА: Тексты не совпадают!")
