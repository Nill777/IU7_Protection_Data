#include <algorithm>
#include <array>
#include <cstdint>
#include <exception>
#include <fstream>
#include <iostream>
#include <numeric>
#include <queue>
#include <stdexcept>
#include <string>
#include <vector>
#include <sstream>

using namespace std;

// ===================== Вспомогательные функции для I/O =====================

template<typename T>
void write_binary(ostream& os, const T& value) {
    os.write(reinterpret_cast<const char*>(&value), sizeof(T));
}

template<typename T>
void read_binary(istream& is, T& value) {
    is.read(reinterpret_cast<char*>(&value), sizeof(T));
}

// ===================== Алгоритм Барроуза–Уиллера (BWT) =====================

struct BWTResult {
    vector<uint8_t> data;
    uint64_t primary_index;
};

BWTResult bwt_transform(const vector<uint8_t>& input) {
    BWTResult res;
    size_t n = input.size();
    if (n == 0) {
        res.data = {};
        res.primary_index = 0;
        return res;
    }

    vector<size_t> idx(n);
    iota(idx.begin(), idx.end(), 0);

    sort(idx.begin(), idx.end(), [&](size_t a, size_t b) {
        // сравнение циклических сдвигов
        for (size_t i = 0; i < n; ++i) {
            uint8_t ca = input[(a + i) % n];
            uint8_t cb = input[(b + i) % n];
            if (ca < cb) return true;
            if (ca > cb) return false;
        }
        return false; // равны
    });

    res.data.resize(n);
    for (size_t i = 0; i < n; ++i) {
        size_t pos = idx[i];
        res.data[i] = input[(pos + n - 1) % n];
        if (pos == 0) {
            res.primary_index = static_cast<uint64_t>(i);
        }
    }

    return res;
}

vector<uint8_t> bwt_inverse(const vector<uint8_t>& last_col, uint64_t primary_index) {
    size_t n = last_col.size();
    if (n == 0) return {};

    const int ALPH = 256;
    vector<uint64_t> count(ALPH, 0);

    for (uint8_t c : last_col) {
        count[c]++;
    }

    // стартовые позиции каждого символа в F (отсортированной первой колонке)
    vector<uint64_t> start(ALPH, 0);
    uint64_t sum = 0;
    for (int c = 0; c < ALPH; ++c) {
        start[c] = sum;
        sum += count[c];
    }

    vector<uint64_t> occ(ALPH, 0);
    vector<uint64_t> T(n);

    for (size_t i = 0; i < n; ++i) {
        uint8_t c = last_col[i];
        T[i] = start[c] + occ[c];
        occ[c]++;
    }

    vector<uint8_t> res(n);
    uint64_t idx = primary_index;
    for (size_t i = 0; i < n; ++i) {
        res[n - 1 - i] = last_col[idx];
        idx = T[idx];
    }

    return res;
}

// ===================== Move-To-Front (MTF) =====================

vector<uint8_t> mtf_encode(const vector<uint8_t>& input) {
    vector<uint8_t> res;
    res.reserve(input.size());

    array<uint8_t, 256> table;
    for (int i = 0; i < 256; ++i) table[i] = static_cast<uint8_t>(i);

    for (uint8_t c : input) {
        uint8_t pos = 0;
        for (; pos < 256; ++pos) {
            if (table[pos] == c) break;
        }
        res.push_back(pos);

        // перемещаем символ в начало
        for (int i = pos; i > 0; --i) {
            table[i] = table[i - 1];
        }
        table[0] = c;
    }

    return res;
}

vector<uint8_t> mtf_decode(const vector<uint8_t>& input) {
    vector<uint8_t> res;
    res.reserve(input.size());

    array<uint8_t, 256> table;
    for (int i = 0; i < 256; ++i) table[i] = static_cast<uint8_t>(i);

    for (uint8_t pos : input) {
        uint8_t c = table[pos];
        res.push_back(c);

        // перемещаем символ в начало
        for (int i = pos; i > 0; --i) {
            table[i] = table[i - 1];
        }
        table[0] = c;
    }

    return res;
}

// ===================== Алгоритм Хаффмана =====================

struct HuffmanNode {
    uint64_t freq;
    int symbol;        // 0..255 или -1 для внутреннего узла
    HuffmanNode* left;
    HuffmanNode* right;

    HuffmanNode(uint64_t f, int s, HuffmanNode* l = nullptr, HuffmanNode* r = nullptr)
        : freq(f), symbol(s), left(l), right(r) {}
};

struct NodeCmp {
    bool operator()(const HuffmanNode* a, const HuffmanNode* b) const {
        return a->freq > b->freq;
    }
};

struct HuffCode {
    uint64_t bits;
    uint8_t len;
};

void free_tree(HuffmanNode* node) {
    if (!node) return;
    free_tree(node->left);
    free_tree(node->right);
    delete node;
}

void build_codes(HuffmanNode* node, uint64_t bits, uint8_t len, array<HuffCode, 256>& codes) {
    if (!node) return;
    if (!node->left && !node->right) { // лист
        if (len == 0) { // один уникальный символ
            len = 1;
            bits = 0;
        }
        codes[node->symbol] = {bits, len};
        return;
    }
    build_codes(node->left,  (bits << 1),     uint8_t(len + 1), codes);
    build_codes(node->right, (bits << 1) | 1, uint8_t(len + 1), codes);
}

HuffmanNode* build_huffman_tree(const array<uint64_t, 256>& freq) {
    priority_queue<HuffmanNode*, vector<HuffmanNode*>, NodeCmp> pq;

    for (int i = 0; i < 256; ++i) {
        if (freq[i] > 0) {
            pq.push(new HuffmanNode(freq[i], i));
        }
    }

    if (pq.empty()) return nullptr;

    // если один символ, просто возвращаем корень
    while (pq.size() > 1) {
        HuffmanNode* a = pq.top(); pq.pop();
        HuffmanNode* b = pq.top(); pq.pop();
        HuffmanNode* parent = new HuffmanNode(a->freq + b->freq, -1, a, b);
        pq.push(parent);
    }
    return pq.top();
}

class BitWriter {
public:
    explicit BitWriter(ostream& os) : os(os), buffer(0), bits_filled(0) {}

    void write_bit(int bit) {
        buffer = (buffer << 1) | (bit & 1);
        bits_filled++;
        if (bits_filled == 8) {
            flush_byte();
        }
    }

    void write_code(const HuffCode& code) {
        // выводим биты от старшего к младшему
        for (int i = code.len - 1; i >= 0; --i) {
            int bit = (code.bits >> i) & 1;
            write_bit(bit);
        }
    }

    void flush() {
        if (bits_filled > 0) {
            buffer <<= (8 - bits_filled);
            flush_byte();
        }
    }

private:
    ostream& os;
    uint8_t buffer;
    int bits_filled;

    void flush_byte() {
        os.put(static_cast<char>(buffer));
        bits_filled = 0;
        buffer = 0;
    }
};

class BitReader {
public:
    explicit BitReader(istream& is) : is(is), buffer(0), bits_left(0), eof(false) {}

    int read_bit() {
        if (bits_left == 0) {
            int ch = is.get();
            if (ch == EOF) {
                eof = true;
                return -1;
            }
            buffer = static_cast<uint8_t>(ch);
            bits_left = 8;
        }
        int bit = (buffer & 0x80) ? 1 : 0;
        buffer <<= 1;
        bits_left--;
        return bit;
    }

    bool is_eof() const { return eof; }

private:
    istream& is;
    uint8_t buffer;
    int bits_left;
    bool eof;
};

void huffman_encode(const vector<uint8_t>& data, ostream& os,
                    array<uint64_t, 256>& freq_out) {
    freq_out.fill(0);
    for (uint8_t b : data) {
        freq_out[b]++;
    }

    HuffmanNode* root = build_huffman_tree(freq_out);
    if (!root) {
        // пустые данные — ничего не пишем
        return;
    }

    array<HuffCode, 256> codes;
    for (auto& c : codes) {
        c.bits = 0;
        c.len = 0;
    }
    build_codes(root, 0, 0, codes);

    BitWriter bw(os);
    for (uint8_t b : data) {
        bw.write_code(codes[b]);
    }
    bw.flush();

    free_tree(root);
}

vector<uint8_t> huffman_decode(istream& is,
                               const array<uint64_t, 256>& freq,
                               uint64_t expected_size) {
    vector<uint8_t> result;
    result.reserve(expected_size);

    HuffmanNode* root = build_huffman_tree(freq);
    if (!root) {
        return result;
    }

    // специальный случай: только один символ
    bool single_symbol = (!root->left && !root->right);
    if (single_symbol) {
        uint8_t c = static_cast<uint8_t>(root->symbol);
        result.assign(expected_size, c);
        free_tree(root);
        return result;
    }

    BitReader br(is);
    HuffmanNode* node = root;

    while (result.size() < expected_size) {
        int bit = br.read_bit();
        if (bit == -1) {
            // битов не хватает — файл поврежден или некорректен
            break;
        }
        node = (bit == 0) ? node->left : node->right;
        if (!node->left && !node->right) { // лист
            result.push_back(static_cast<uint8_t>(node->symbol));
            node = root;
        }
    }

    free_tree(root);
    return result;
}

// ===================== Формат файла =====================
// [4 байта] magic "HBM1" (0x314D4248)
// [8 байт] original_size (uint64_t)
// [8 байт] primary_index (uint64_t)
// [256 * 8 байт] freq таблица (uint64_t для каждого символа)
// [остальное] битовый поток Хаффмана

// ===================== Сжатие =====================

void compress_file(const string& in_path, const string& out_path) {
    ifstream ifs(in_path, ios::binary);
    if (!ifs) {
        throw runtime_error("Не удалось открыть входной файл");
    }

    // читаем весь файл в память
    vector<uint8_t> input;
    ifs.seekg(0, ios::end);
    streampos len = ifs.tellg();
    ifs.seekg(0, ios::beg);
    if (len > 0) {
        input.resize(static_cast<size_t>(len));
        ifs.read(reinterpret_cast<char*>(input.data()), len);
    }

    uint64_t original_size = static_cast<uint64_t>(input.size());

    // BWT
    BWTResult bwt_res = bwt_transform(input);

    // MTF
    vector<uint8_t> mtf_data = mtf_encode(bwt_res.data);

    // Хаффман + запись
    ofstream ofs(out_path, ios::binary);
    if (!ofs) {
        throw runtime_error("Не удалось открыть выходной файл");
    }

    // заголовок (часть с частотами сначала заполним позже)
    uint32_t magic = 0x314D4248; // 'H''B''M''1'
    write_binary(ofs, magic);
    write_binary(ofs, original_size);
    write_binary(ofs, bwt_res.primary_index);

    // временно запишем нули для таблицы частот (потом можно было бы пересечься),
    // но проще — сначала посчитать частоты в памяти
    array<uint64_t, 256> freq;
    // Хаффман-кодирование в отдельный буфер, чтобы сначала записать частоты
    stringstream tmp_stream(ios::in | ios::out | ios::binary);
    huffman_encode(mtf_data, tmp_stream, freq);

    // теперь записываем частоты
    for (int i = 0; i < 256; ++i) {
        write_binary(ofs, freq[i]);
    }

    // а затем копируем битовый поток
    tmp_stream.seekg(0, ios::beg);
    ofs << tmp_stream.rdbuf();
}

// ===================== Разжатие =====================

void decompress_file(const string& in_path, const string& out_path) {
    ifstream ifs(in_path, ios::binary);
    if (!ifs) {
        throw runtime_error("Не удалось открыть входной файл");
    }

    uint32_t magic = 0;
    read_binary(ifs, magic);
    if (magic != 0x314D4248) {
        throw runtime_error("Неверная сигнатура файла, это не формат HBM1");
    }

    uint64_t original_size = 0;
    uint64_t primary_index = 0;
    read_binary(ifs, original_size);
    read_binary(ifs, primary_index);

    array<uint64_t, 256> freq;
    for (int i = 0; i < 256; ++i) {
        read_binary(ifs, freq[i]);
    }

    // оставшаяся часть файла — битовый поток Хаффмана
    vector<uint8_t> mtf_data = huffman_decode(ifs, freq, original_size);

    if (mtf_data.size() != original_size) {
        // можно выдать предупреждение, но все равно попробуем продолжить
        cerr << "Предупреждение: декодировано " << mtf_data.size()
             << " байт из ожидаемых " << original_size << endl;
    }

    // inverse MTF
    vector<uint8_t> bwt_data = mtf_decode(mtf_data);

    // inverse BWT
    vector<uint8_t> output = bwt_inverse(bwt_data, primary_index);

    ofstream ofs(out_path, ios::binary);
    if (!ofs) {
        throw runtime_error("Не удалось открыть выходной файл");
    }

    if (!output.empty()) {
        ofs.write(reinterpret_cast<const char*>(output.data()),
                  static_cast<streamsize>(output.size()));
    }
}

// ===================== main =====================

int main(int argc, char* argv[]) {
    if (argc != 4) {
        cerr << "Использование:\n"
             << "  " << argv[0] << " compress <input> <output>\n"
             << "  " << argv[0] << " decompress <input> <output>\n"
             << "  (также можно: c/d вместо compress/decompress)\n";
        return 1;
    }

    string mode = argv[1];
    string in_path = argv[2];
    string out_path = argv[3];

    try {
        if (mode == "compress" || mode == "c") {
            compress_file(in_path, out_path);
        } else if (mode == "decompress" || mode == "d") {
            decompress_file(in_path, out_path);
        } else {
            cerr << "Неизвестный режим: " << mode << "\n";
            return 1;
        }
    } catch (const exception& e) {
        cerr << "Ошибка: " << e.what() << "\n";
        return 1;
    }

    return 0;
}
