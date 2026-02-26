def read_config(filename="config.txt"):
    with open(filename, 'r') as f:
        return [int(line.strip()) for line in f if line.strip().isdigit()]

def circular_left_shift(binary_string, shift):
    shift = shift % len(binary_string)
    return binary_string[shift:] + binary_string[:shift]

def process_encryption_block(block, shifts):
    left = block[:24]
    right = block[24:]
    
    for i, shift_val in enumerate(shifts):
        left_int = int(left, 2)
        right_int = int(right, 2)
        
        if i % 2 == 0:
            shifted_left = circular_left_shift(left, shift_val)
            new_left_int = int(shifted_left, 2) ^ right_int
            left = format(new_left_int, '024b')
        else:
            shifted_right = circular_left_shift(right, shift_val)
            new_right_int = left_int ^ int(shifted_right, 2)
            right = format(new_right_int, '024b')
            
    return left + right

def main_encrypt():
    try:
        with open("input.txt", 'r', encoding='utf-8') as f:
            input_text = f.read()
            
        shifts = read_config()
        
        if not shifts:
            print("Ошибка: Файл config.txt пуст или не содержит коэффициентов.")
            return

        num_blocks = len(input_text) // 6
        if num_blocks == 0:
            print("В исходном файле недостаточно данных для обработки (менее 6 символов).")
            return
            
        text_to_process = input_text[:num_blocks * 6]
        
        binary_text = ''.join(format(ord(char), '08b') for char in text_to_process)
        
        encrypted_binary_result = ""
        for i in range(0, len(binary_text), 48):
            block = binary_text[i:i+48]
            encrypted_block = process_encryption_block(block, shifts)
            encrypted_binary_result += encrypted_block
        encrypted_text = ''.join(chr(int(encrypted_binary_result[i:i+8], 2)) for i in range(0, len(encrypted_binary_result), 8))
        
        with open("output_encrypted.txt", 'w', encoding='latin-1') as f:
            f.write(encrypted_text)
            
        print(f"Шифрование успешно завершено. Обработано блоков: {num_blocks}. Результат записан в output_encrypted.txt.")

    except FileNotFoundError as e:
        print(f"Ошибка: Не найден файл {e.filename}")
    except Exception as e:
        print(f"Произошла ошибка: {e}")

if __name__ == "__main__":
    main_encrypt()