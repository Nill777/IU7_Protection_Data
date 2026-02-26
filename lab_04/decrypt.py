from enigma_core import EnigmaMachine

def main():
    ROTOR_ORDER = ['III', 'II', 'I']
    ROTOR_KEYS = ['C', 'V', 'Q']
    REFLECTOR = 'B'

    INPUT_FILE = "encrypted.txt"
    OUTPUT_FILE = "decrypted.txt"
    
    machine = EnigmaMachine(rotors=ROTOR_ORDER, reflector=REFLECTOR, keys=ROTOR_KEYS)
    
    try:
        with open(INPUT_FILE, "r", encoding="utf-8") as f:
            ciphertext = f.read()
    except FileNotFoundError:
        print(f"Ошибка: Файл '{INPUT_FILE}' не найден.")
        print("Сначала запустите скрипт 'encrypt.py' для создания зашифрованного файла.")
        return

    plaintext = machine.process_text(ciphertext)
    
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(plaintext)
        
    print(f"Сообщение успешно расшифровано.")
    print(f"Зашифрованный текст из файла: '{INPUT_FILE}'")
    print(f"Результат сохранен в файл: '{OUTPUT_FILE}'")

if __name__ == "__main__":
    main()