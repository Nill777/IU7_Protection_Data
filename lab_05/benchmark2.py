import time
import os
import statistics

s_box = (
    0x63, 0x7c, 0x77, 0x7b, 0xf2, 0x6b, 0x6f, 0xc5, 0x30, 0x01, 0x67, 0x2b, 0xfe, 0xd7, 0xab, 0x76,
    0xca, 0x82, 0xc9, 0x7d, 0xfa, 0x59, 0x47, 0xf0, 0xad, 0xd4, 0xa2, 0xaf, 0x9c, 0xa4, 0x72, 0xc0,
    0xb7, 0xfd, 0x93, 0x26, 0x36, 0x3f, 0xf7, 0xcc, 0x34, 0xa5, 0xe5, 0xf1, 0x71, 0xd8, 0x31, 0x15,
    0x04, 0xc7, 0x23, 0xc3, 0x18, 0x96, 0x05, 0x9a, 0x07, 0x12, 0x80, 0xe2, 0xeb, 0x27, 0xb2, 0x75,
    0x09, 0x83, 0x2c, 0x1a, 0x1b, 0x6e, 0x5a, 0xa0, 0x52, 0x3b, 0xd6, 0xb3, 0x29, 0xe3, 0x2f, 0x84,
    0x53, 0xd1, 0x00, 0xed, 0x20, 0xfc, 0xb1, 0x5b, 0x6a, 0xcb, 0xbe, 0x39, 0x4a, 0x4c, 0x58, 0xcf,
    0xd0, 0xef, 0xaa, 0xfb, 0x43, 0x4d, 0x33, 0x85, 0x45, 0xf9, 0x02, 0x7f, 0x50, 0x3c, 0x9f, 0xa8,
    0x51, 0xa3, 0x40, 0x8f, 0x92, 0x9d, 0x38, 0xf5, 0xbc, 0xb6, 0xda, 0x21, 0x10, 0xff, 0xf3, 0xd2,
    0xcd, 0x0c, 0x13, 0xec, 0x5f, 0x97, 0x44, 0x17, 0xc4, 0xa7, 0x7e, 0x3d, 0x64, 0x5d, 0x19, 0x73,
    0x60, 0x81, 0x4f, 0xdc, 0x22, 0x2a, 0x90, 0x88, 0x46, 0xee, 0xb8, 0x14, 0xde, 0x5e, 0x0b, 0xdb,
    0xe0, 0x32, 0x3a, 0x0a, 0x49, 0x06, 0x24, 0x5c, 0xc2, 0xd3, 0xac, 0x62, 0x91, 0x95, 0xe4, 0x79,
    0xe7, 0xc8, 0x37, 0x6d, 0x8d, 0xd5, 0x4e, 0xa9, 0x6c, 0x56, 0xf4, 0xea, 0x65, 0x7a, 0xae, 0x08,
    0xba, 0x78, 0x25, 0x2e, 0x1c, 0xa6, 0xb4, 0xc6, 0xe8, 0xdd, 0x74, 0x1f, 0x4b, 0xbd, 0x8b, 0x8a,
    0x70, 0x3e, 0xb5, 0x66, 0x48, 0x03, 0xf6, 0x0e, 0x61, 0x35, 0x57, 0xb9, 0x86, 0xc1, 0x1d, 0x9e,
    0xe1, 0xf8, 0x98, 0x11, 0x69, 0xd9, 0x8e, 0x94, 0x9b, 0x1e, 0x87, 0xe9, 0xce, 0x55, 0x28, 0xdf,
    0x8c, 0xa1, 0x89, 0x0d, 0xbf, 0xe6, 0x42, 0x68, 0x41, 0x99, 0x2d, 0x0f, 0xb0, 0x54, 0xbb, 0x16,
)
r_con = (0x00, 0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1b, 0x36)

def gmul(a, b):
    p = 0
    for _ in range(8):
        if b & 1: p ^= a
        hi_bit_set = a & 0x80
        a = (a << 1) & 0xff
        if hi_bit_set: a ^= 0x1b
        b >>= 1
    return p

T0, T1, T2, T3 = [], [], [], []
for i in range(256):
    s = s_box[i]
    T0.append(gmul(s, 2) << 24 | s << 16 | s << 8 | gmul(s, 3))
    T1.append(gmul(s, 3) << 24 | gmul(s, 2) << 16 | s << 8 | s)
    T2.append(s << 24 | gmul(s, 3) << 16 | gmul(s, 2) << 8 | s)
    T3.append(s << 24 | s << 16 | gmul(s, 3) << 8 | gmul(s, 2))
T0, T1, T2, T3 = tuple(T0), tuple(T1), tuple(T2), tuple(T3)

T4 = tuple(s_box)

class FastAESCipher:
    def __init__(self, key):
        self.block_size = 16
        self.round_keys = self._key_expansion(key)

    def _key_expansion(self, key):
        key_words = [int.from_bytes(key[i:i+4], 'big') for i in range(0, 16, 4)]
        
        for i in range(4, 44):
            temp = key_words[i-1]
            if i % 4 == 0:
                temp = (temp << 8) & 0xffffffff | (temp >> 24)
                temp = (T4[(temp >> 24) & 0xff] << 24 |
                        T4[(temp >> 16) & 0xff] << 16 |
                        T4[(temp >> 8) & 0xff] << 8 |
                        T4[temp & 0xff])
                temp ^= r_con[i // 4] << 24
            
            key_words.append(key_words[i-4] ^ temp)
            
        return [tuple(key_words[i:i+4]) for i in range(0, 44, 4)]

    def _encrypt_block(self, block):
        s = [int.from_bytes(block[i:i+4], 'big') for i in range(0, 16, 4)]

        s[0] ^= self.round_keys[0][0]
        s[1] ^= self.round_keys[0][1]
        s[2] ^= self.round_keys[0][2]
        s[3] ^= self.round_keys[0][3]

        # 9 основных раундов
        for i in range(1, 10):
            k = self.round_keys[i]
            s0 = T0[(s[0] >> 24) & 0xff] ^ T1[(s[1] >> 16) & 0xff] ^ T2[(s[2] >> 8) & 0xff] ^ T3[s[3] & 0xff] ^ k[0]
            s1 = T0[(s[1] >> 24) & 0xff] ^ T1[(s[2] >> 16) & 0xff] ^ T2[(s[3] >> 8) & 0xff] ^ T3[s[0] & 0xff] ^ k[1]
            s2 = T0[(s[2] >> 24) & 0xff] ^ T1[(s[3] >> 16) & 0xff] ^ T2[(s[0] >> 8) & 0xff] ^ T3[s[1] & 0xff] ^ k[2]
            s3 = T0[(s[3] >> 24) & 0xff] ^ T1[(s[0] >> 16) & 0xff] ^ T2[(s[1] >> 8) & 0xff] ^ T3[s[2] & 0xff] ^ k[3]
            s = [s0, s1, s2, s3]

        # Последний, 10-й раунд
        k = self.round_keys[10]
        b0 = (T4[(s[0] >> 24) & 0xff] << 24 | T4[(s[1] >> 16) & 0xff] << 16 |
              T4[(s[2] >> 8) & 0xff] << 8 | T4[s[3] & 0xff]) ^ k[0]
        b1 = (T4[(s[1] >> 24) & 0xff] << 24 | T4[(s[2] >> 16) & 0xff] << 16 |
              T4[(s[3] >> 8) & 0xff] << 8 | T4[s[0] & 0xff]) ^ k[1]
        b2 = (T4[(s[2] >> 24) & 0xff] << 24 | T4[(s[3] >> 16) & 0xff] << 16 |
              T4[(s[0] >> 8) & 0xff] << 8 | T4[s[1] & 0xff]) ^ k[2]
        b3 = (T4[(s[3] >> 24) & 0xff] << 24 | T4[(s[0] >> 16) & 0xff] << 16 |
              T4[(s[1] >> 8) & 0xff] << 8 | T4[s[2] & 0xff]) ^ k[3]

        return b0.to_bytes(4, 'big') + b1.to_bytes(4, 'big') + b2.to_bytes(4, 'big') + b3.to_bytes(4, 'big')

def _pad_pkcs7(data, block_size):
    padding_len = block_size - (len(data) % block_size)
    padding = bytes([padding_len] * padding_len)
    return data + padding

def _xor_bytes(b1, b2):
    return bytes(a ^ b for a, b in zip(b1, b2))

def encrypt_cbc(cipher, plaintext, iv):
    padded_plaintext = _pad_pkcs7(plaintext, cipher.block_size)
    ciphertext = bytearray()
    previous_block = iv
    
    for i in range(0, len(padded_plaintext), cipher.block_size):
        block = padded_plaintext[i:i + cipher.block_size]
        block_to_encrypt = _xor_bytes(block, previous_block)
        encrypted_block = cipher._encrypt_block(block_to_encrypt)
        ciphertext.extend(encrypted_block)
        previous_block = encrypted_block
        
    return bytes(ciphertext)

def benchmark():
    message_sizes = {
        "16 Байт": 16,
        "1 КБ": 1024,
        "100 КБ": 100 * 1024,
        "1 МБ": 1024 * 1024
    }
    num_runs = 5
    key = os.urandom(16)
    
    cipher = FastAESCipher(key)
    print(f"Количество замеров для каждого размера: {num_runs}\n")

    for name, size in message_sizes.items():
        print(f"Тестирование размера сообщения: {name} ({size} байт)")
        plaintext = os.urandom(size)
        timings = []
        for i in range(num_runs):
            iv = os.urandom(16)
            start_time = time.perf_counter()
            _ = encrypt_cbc(cipher, plaintext, iv)
            end_time = time.perf_counter()
            duration = end_time - start_time
            timings.append(duration)
            print(f"  Замер {i + 1}: {duration:.6f} секунд")
            
        avg_time = statistics.mean(timings)
        speed_mbps = (size / avg_time) / (1024 * 1024) if avg_time > 0 else float('inf')

        print(f"Среднее время: {avg_time:.6f} секунд")
        print(f"Скорость шифрования: {speed_mbps:.2f} МБ/с\n")

if __name__ == '__main__':
    benchmark()