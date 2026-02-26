#include <bits/stdc++.h>
using namespace std;

static inline unsigned long long mulmod_ull(unsigned long long a, unsigned long long b, unsigned long long mod) {
    unsigned long long res = 0;
    while (b) {
        if (b & 1) {
            res = (res >= mod - a) ? (res - (mod - a)) : (res + a);
        }
        a = (a >= mod - a) ? (a - (mod - a)) : (a + a);
        b >>= 1;
    }
    return res % mod;
}

static inline unsigned long long powmod_ull(unsigned long long a, unsigned long long e, unsigned long long mod) {
    unsigned long long r = 1 % mod;
    while (e) {
        if (e & 1) r = mulmod_ull(r, a, mod);
        a = mulmod_ull(a, a, mod);
        e >>= 1;
    }
    return r;
}

// ---- Miller–Rabin для uint64_t (детерминированный набор оснований)
bool isPrime64(uint64_t n) {
    if (n < 2) return false;
    for (uint64_t p : {2ULL,3ULL,5ULL,7ULL,11ULL,13ULL,17ULL,19ULL,23ULL,29ULL,31ULL,37ULL}) {
        if (n % p == 0) return n == p;
    }
    uint64_t d = n - 1, s = 0;
    while ((d & 1) == 0) { d >>= 1; ++s; }
    auto check = [&](uint64_t a) {
        if (a % n == 0) return true;
        uint64_t x = powmod_ull(a, d, n);
        if (x == 1 || x == n - 1) return true;
        for (uint64_t i = 1; i < s; ++i) {
            x = mulmod_ull(x, x, n);
            if (x == n - 1) return true;
        }
        return false;
    };
    for (uint64_t a : {2ULL,3ULL,5ULL,7ULL,11ULL,13ULL,17ULL}) {
        if (!check(a)) return false;
    }
    return true;
}

// ---- расширенный Евклид и обратный элемент
long long egcd(long long a, long long b, long long &x, long long &y) {
    if (b == 0) { x = (a >= 0 ? 1 : -1); y = 0; return llabs(a); }
    long long x1, y1;
    long long g = egcd(b, a % b, x1, y1);
    x = y1;
    y = x1 - (a / b) * y1;
    return g;
}

optional<uint64_t> modInverse(uint64_t a, uint64_t m) {
    long long x, y;
    long long g = egcd((long long)a, (long long)m, x, y);
    if (g != 1) return nullopt;
    long long res = x % (long long)m;
    if (res < 0) res += (long long)m;
    return (uint64_t)res;
}

// ---- выбор e (обычно 65537), с откатом на ближайшее взаимно простое
uint64_t choosePublicExponent(uint64_t phi) {
    const uint64_t common = 65537ULL;
    if (std::gcd(common, phi) == 1) return common;
    for (uint64_t e = 3; e < (1ull << 20); e += 2) {
        if (std::gcd(e, phi) == 1) return e;
    }
    throw runtime_error("Не удалось подобрать e.");
}

// ---- генерация случайного 64-битного нечётного простого числа в заданном диапазоне бит
// minBits/maxBits управляют «размером» простого числа (сколько значащих бит).
// Для простоты сделаем одно число ~32-40 бит, другое ~32-40 бит, чтобы n влезало в 64 бита.
uint64_t random_odd_uint64(mt19937_64 &rng, int bits) {
    // генерируем число в [2^(bits-1), 2^bits)
    // и делаем его нечётным и не кратным 3 и 5, чтобы ускорить поиск.
    if (bits < 2 || bits > 62) bits = 32; // защита от абсурда
    uint64_t low = (bits == 64 ? 0ULL : (1ULL << (bits-1)));
    uint64_t high = (bits == 64 ? ~0ULL : ((1ULL << bits) - 1ULL));
    uniform_int_distribution<uint64_t> dist(low, high);

    while (true) {
        uint64_t x = dist(rng);
        x |= 1ULL; // нечётное
        if (x % 3 == 0) x += 2;
        if (x % 5 == 0) x += 2;
        if (x >= low && x <= high) return x;
    }
}

uint64_t generatePrime(mt19937_64 &rng, int bits) {
    while (true) {
        uint64_t cand = random_odd_uint64(rng, bits);
        // гарантируем, что cand не переполнит isPrime64 edge cases, и cand >= 3
        if (cand < 3) continue;
        if (isPrime64(cand)) return cand;
    }
}

// ---- удобный helper: сгенерировать пару (p,q)
pair<uint64_t,uint64_t> generateDistinctPrimes() {
    // ИНИЦИАЛИЗАЦИЯ RNG
    // Используем random_device как источник энтропии
    random_device rd;
    mt19937_64 rng(
        ((uint64_t)rd() << 32) ^ (uint64_t)rd() ^
        (chrono::high_resolution_clock::now().time_since_epoch().count())
    );

    // Чтобы n точно влез в uint64_t:
    // если оба простых примерно по 32-33 бита, то n ~64-66 бит, что может не влезть.
    // Поэтому возьмём ~31-32 бита для обоих (например 31 и 32 бита).
    // 32 бита => максимум ~4e9. 4e9 * 4e9 ~ 1.6e19 < 2^64 (~1.84e19). Ок.
    uint64_t p = generatePrime(rng, 32);
    uint64_t q;
    do {
        q = generatePrime(rng, 32);
    } while (q == p);

    return {p, q};
}

int main(int argc, char** argv) {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    uint64_t p = 0, q = 0, user_e = 0;
    string msgArg;
    bool haveUserPQ = false;

    if (argc >= 3) {
        // пробуем считать argv[1], argv[2] как числа
        {
            std::stringstream ss1(argv[1]), ss2(argv[2]);
            if ( (ss1 >> p) && ss1.eof() && (ss2 >> q) && ss2.eof() ) {
                haveUserPQ = true;
                if (argc >= 4) {
                    msgArg = argv[3];
                }
                if (argc >= 5) {
                    std::stringstream ss3(argv[4]);
                    (ss3 >> user_e);
                }
            }
        }
    }

    if (!haveUserPQ) {
        // пользователь не дал валидные p и q -> генерируем
        auto pq = generateDistinctPrimes();
        p = pq.first;
        q = pq.second;

        // если argc >= 2, то единственный аргумент после имени программы
        // трактуем как сообщение для шифрования
        if (argc >= 2) {
            msgArg = argv[1];
        }
    }

    // проверка простоты/равенства (на случай пользовательских чисел)
    if (!isPrime64(p) || !isPrime64(q)) {
        cerr << "Ошибка: p и q должны быть простыми числами.\n";
        return 1;
    }
    if (p == q) {
        cerr << "Ошибка: p и q должны отличаться.\n";
        return 1;
    }

    __uint128_t n128 = (__uint128_t)p * (__uint128_t)q;
    if (n128 > std::numeric_limits<uint64_t>::max()) {
        cerr << "Ошибка: n=p*q не помещается в 64-бит. Попробуйте снова (будут сгенерированы другие простые).\n";
        return 1;
    }
    uint64_t n = (uint64_t)n128;
    uint64_t phi = (p - 1) * (q - 1);

    uint64_t e;
    if (haveUserPQ) 
        e= user_e;
    else 
        e = choosePublicExponent(phi);
    auto dOpt = modInverse(e, phi);
    if (!dOpt) {
        cerr << "Не существует обратного к e по модулю phi(n). Попробуйте ещё раз, чтобы получить другие p и q.\n";
        return 1;
    }
    uint64_t d = *dOpt;

    cout << "p = " << p << "\n";
    cout << "q = " << q << "\n";
    cout << "n = p*q = " << n << "\n";
    cout << "phi(n) = " << phi << "\n";
    cout << "Публичный ключ (n, e): (" << n << ", " << e << ")\n";
    cout << "Секретный ключ (n, d): (" << n << ", " << d << ")\n";

    if (!msgArg.empty()) {
        // Попробуем распарсить как число
        bool numeric = true;
        unsigned long long m = 0;
        {
            std::stringstream ss(msgArg);
            ss >> m;
            if (!ss || !ss.eof()) numeric = false;
        }

        if (numeric) {
            if (m == 0 || m >= n) {
                cerr << "Для числового сообщения m нужно 0 < m < n.\n";
                return 1;
            }
            uint64_t c = powmod_ull(m, e, n);
            uint64_t m2 = powmod_ull(c, d, n);
            cout << "m (вход): " << m << "\n";
            cout << "c = m^e mod n: " << c << "\n";
            cout << "m' = c^d mod n: " << m2 << "\n";
        } else {
            // строка: шифруем каждый байт (нужно n > 255)
            string msg = msgArg;
            if (n <= 255) {
                cerr << "Для шифрования текста требуется n > 255 (перезапусти, получишь другие простые побольше).\n";
                return 1;
            }
            vector<uint64_t> cipher;
            cipher.reserve(msg.size());
            for (unsigned char ch : msg) {
                cipher.push_back(powmod_ull((uint64_t)ch, e, n));
            }
            cout << "Шифротекст (числа через пробел):\n";
            for (size_t i = 0; i < cipher.size(); ++i) {
                if (i) cout << ' ';
                cout << cipher[i];
            }
            cout << "\n";

            string recovered;
            recovered.reserve(msg.size());
            for (uint64_t ciph : cipher) {
                uint64_t mbyte = powmod_ull(ciph, d, n);
                recovered.push_back((char)(unsigned char)mbyte);
            }
            cout << "Расшифровано: " << recovered << "\n";
        }
    } else {
        cout << "1) Задать p q и сообщение:\n";
        cout << "   " << argv[0] << " 397 401 \"hello\"\n";
        cout << "2) Задать p q и число m (0 < m < n):\n";
        cout << "   " << argv[0] << " 397 401 1314\n";
    }

    return 0;
}
