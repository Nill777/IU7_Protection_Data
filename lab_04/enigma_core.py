def char_to_int(char):
    """Преобразует символ в число от 0 до 25."""
    return ord(char) - ord('A')

def int_to_char(num):
    """Преобразует число от 0 до 25 в символ."""
    return chr(num + ord('A'))

class EnigmaMachine:
    def __init__(self, rotors, reflector, keys):
        rotor_specs = {
            'I':   ("EKMFLGDQVZNTOWYHXUSPAIBRCJ", 'Q'),
            'II':  ("AJDKSIRUXBLHWTMCQGZNPYFVOE", 'V'),
            'III': ("BDFHJLCPRTXVZNYEIWGAKMUSQO", 'C'),
        }
        reflector_specs = {
            'B': "YRUHQSLDPXNGOKMIEBFZCWVJAT"
        }

        self.rotors = [rotor_specs[r][0] for r in rotors]
        self.notches = [char_to_int(rotor_specs[r][1]) for r in rotors]
        self.reflector = reflector_specs[reflector]
        self.positions = [char_to_int(k) for k in keys]

    def _step_rotors(self):
        if self.positions[1] == self.notches[1]:
            self.positions[0] = (self.positions[0] + 1) % 26
            self.positions[1] = (self.positions[1] + 1) % 26
        elif self.positions[2] == self.notches[2]:
            self.positions[1] = (self.positions[1] + 1) % 26
        self.positions[2] = (self.positions[2] + 1) % 26

    def process_char(self, char):
        self._step_rotors()
        char_idx = char_to_int(char)
        
        p2, p1, p0 = self.positions[0], self.positions[1], self.positions[2]
        
        # Прямой ход
        char_idx = (char_idx + p0) % 26
        char_idx = char_to_int(self.rotors[2][char_idx])
        diff1 = (p1 - p0 + 26) % 26
        char_idx = (char_idx + diff1) % 26
        char_idx = char_to_int(self.rotors[1][char_idx])
        diff2 = (p2 - p1 + 26) % 26
        char_idx = (char_idx + diff2) % 26
        char_idx = char_to_int(self.rotors[0][char_idx])
        char_idx = (char_idx - p2 + 26) % 26
        
        # Рефлектор
        char_idx = char_to_int(self.reflector[char_idx])
        
        # Обратный ход
        char_idx = (char_idx + p2) % 26
        char_idx = self.rotors[0].find(int_to_char(char_idx))
        char_idx = (char_idx - diff2 + 26) % 26
        char_idx = self.rotors[1].find(int_to_char(char_idx))
        char_idx = (char_idx - diff1 + 26) % 26
        char_idx = self.rotors[2].find(int_to_char(char_idx))
        char_idx = (char_idx - p0 + 26) % 26
        
        return int_to_char(char_idx)

    def process_text(self, text):
        result = ""
        clean_text = "".join(filter(str.isalpha, text)).upper()
        for char in clean_text:
            result += self.process_char(char)
        return result