def read_config(filename="config.txt"):
    with open(filename, 'r') as f:
        return [int(line.strip()) for line in f if line.strip().isdigit()]

def circular_right_shift(binary_string, shift):
    if not binary_string:
        return ""
    shift = shift % len(binary_string)
    return binary_string[-shift:] + binary_string[:-shift]

def process_decryption_block(block, shifts):
    left = block[:24]
    right = block[24:]
    
    # Идем по коэффициентам и раундам в обратном порядке
    for i in range(len(shifts) - 1, -1, -1):
        shift_val = shifts[i]
        
        # Обратная операция для четного раунда шифрования
        # В этом раунде изменялась правая часть
        if i % 2 != 0:
            left_int = int(left, 2)
            right_int = int(right, 2)
            
            xor_res = left_int ^ right_int
            xor_bin = format(xor_res, '024b')
            
            # Восстанавливаем 'right', какой она была до этого раунда
            right = circular_right_shift(xor_bin, shift_val)
        
        # Обратная операция для нечетного раунда шифрования
        # В этом раунде изменялась левая часть
        else:
            left_int = int(left, 2)
            right_int = int(right, 2)

            xor_res = left_int ^ right_int
            xor_bin = format(xor_res, '024b')
            
            # Восстанавливаем 'left', какой она была до этого раунда
            left = circular_right_shift(xor_bin, shift_val)

    return left + right

def main_decrypt():
    try:
        with open("output_encrypted.txt", 'r', encoding='latin-1') as f:
            encrypted_text = f.read()
            
        shifts = read_config()

        if not shifts:
            print("Ошибка: Файл config.txt пуст или не содержит коэффициентов.")
            return

        if not encrypted_text:
            print("Зашифрованный файл пуст.")
            return
            
        binary_text = ''.join(format(ord(char), '08b') for char in encrypted_text)
        
        decrypted_binary_result = ""
        for i in range(0, len(binary_text), 48):
            block = binary_text[i:i+48]
            if len(block) < 48: continue
            decrypted_block = process_decryption_block(block, shifts)
            decrypted_binary_result += decrypted_block
            
        decrypted_text = ''.join(chr(int(decrypted_binary_result[i:i+8], 2)) for i in range(0, len(decrypted_binary_result), 8))
        
        with open("output_decrypted.txt", 'w', encoding='utf-8') as f:
            f.write(decrypted_text)
            
        print("Расшифровка успешно завершена. Результат записан в output_decrypted.txt.")

    except FileNotFoundError as e:
        print(f"Ошибка: Не найден файл {e.filename}")
    except Exception as e:
        print(f"Произошла ошибка: {e}")

if __name__ == "__main__":
    main_decrypt()