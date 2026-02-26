from enigma_core import EnigmaMachine

def main():
    ROTOR_ORDER = ['III', 'II', 'I']
    ROTOR_KEYS = ['C', 'U', 'Q']
    REFLECTOR = 'B'
    
    INPUT_FILE = "input.txt"
    OUTPUT_FILE = "encrypted.txt"
    
    machine = EnigmaMachine(rotors=ROTOR_ORDER, reflector=REFLECTOR, keys=ROTOR_KEYS)
    
    try:
        with open(INPUT_FILE, "r", encoding="utf-8") as f:
            plaintext = f.read()
    except FileNotFoundError:
        print(f"Ошибка: Файл '{INPUT_FILE}' не найден. Создайте его и поместите в него текст.")
        with open(INPUT_FILE, "w", encoding="utf-8") as f:
            f.write("This is a secret message for testing the Enigma machine.")
        print(f"Создан пример файла '{INPUT_FILE}'. Запустите скрипт еще раз.")
        return

    ciphertext = machine.process_text(plaintext)
    
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(ciphertext)
        
    print(f"Сообщение успешно зашифровано.")
    print(f"Исходный текст из файла: '{INPUT_FILE}'")
    print(f"Результат сохранен в файл: '{OUTPUT_FILE}'")
    print(f"Настройки: Роторы={ROTOR_ORDER}, Ключи={ROTOR_KEYS}")


if __name__ == "__main__":
    main()