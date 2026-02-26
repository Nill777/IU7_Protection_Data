import random

ALPHABET = 'абвгдеёжзийклмнопрстуфхцчшщъыьэюя'

def generate_key():
    alphabet_list = list(ALPHABET)
    shuffled_list = list(ALPHABET)
    random.shuffle(shuffled_list)
    
    key = dict(zip(alphabet_list, shuffled_list))
    
    try:
        with open('key.txt', 'w') as f:
            for original, encrypted in key.items():
                f.write(f'{original}:{encrypted}\n')
        print("Файл с ключом 'key.txt' успешно сгенерирован.")
        return key
    except IOError as e:
        print(f"Ошибка при записи файла ключа: {e}")
        return None

def read_key_from_file(key_file):
    key = {}
    try:
        with open(key_file, 'r', encoding='utf-8') as f:
            for line in f:
                if ':' in line:
                    original, encrypted = line.strip().split(':', 1)
                    key[original] = encrypted
        return key
    except FileNotFoundError:
        print(f"Ошибка: Файл ключа '{key_file}' не найден.")
        return None
    except Exception as e:
        print(f"Произошла ошибка при чтении файла ключа: {e}")
        return None
    
def encrypt(input_file, output_file, key):
    try:
        with open(input_file, 'r') as f_in:
            text = f_in.read()
            
        encrypted_text = ''
        for char in text:
            char_lower = char.lower()
            if char_lower in key:
                encrypted_char = key[char_lower]
                if char.isupper():
                    encrypted_text += encrypted_char.upper()
                else:
                    encrypted_text += encrypted_char
            else:
                encrypted_text += char
                
        with open(output_file, 'w') as f_out:
            f_out.write(encrypted_text)
            
        print(f"Текст из '{input_file}' зашифрован и сохранен в '{output_file}'.")
            
    except FileNotFoundError:
        print(f"Ошибка: Файл '{input_file}' не найден. Пожалуйста, создайте его и добавьте текст.")
    except Exception as e:
        print(f"Произошла ошибка при шифровании: {e}")


def decrypt(input_file, output_file, key_file):
    try:
        encryption_key = {}
        with open(key_file, 'r') as f:
            for line in f:
                original, encrypted = line.strip().split(':')
                encryption_key[original] = encrypted
        
        decryption_key = {v: k for k, v in encryption_key.items()}

        with open(input_file, 'r') as f_in:
            encrypted_text = f_in.read()

        decrypted_text = ''
        for char in encrypted_text:
            char_lower = char.lower()
            if char_lower in decryption_key:
                decrypted_char = decryption_key[char_lower]
                if char.isupper():
                    decrypted_text += decrypted_char.upper()
                else:
                    decrypted_text += decrypted_char
            else:
                decrypted_text += char
        
        with open(output_file, 'w') as f_out:
            f_out.write(decrypted_text)
            
        print(f"Текст из '{input_file}' расшифрован и сохранен в '{output_file}'.")

    except FileNotFoundError:
        print(f"Ошибка: Файл '{input_file}' или '{key_file}' не найден.")
    except Exception as e:
        print(f"Произошла ошибка при расшифровке: {e}")


def run_task1():
    print("--- Выполнение Задания 1 ---")
    
    # key = generate_key()
    key = read_key_from_file('key.txt')
    if key:
        encrypt('input.txt', 'encrypted.txt', key)
        decrypt('encrypted.txt', 'decrypted.txt', 'key.txt')
        
    print("--- Задание 1 завершено ---\n")


if __name__ == '__main__':
    run_task1()