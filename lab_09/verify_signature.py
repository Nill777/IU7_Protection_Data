#!/usr/bin/env python3
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import rsa


ROOT_DIR = Path(__file__).resolve().parent
STREEBOG_BIN = ROOT_DIR / "streebog"


def compute_streebog_hash(message_path: Path) -> str:
    if not STREEBOG_BIN.exists():
        raise FileNotFoundError(f"Не найден бинарный файл {STREEBOG_BIN}")

    result = subprocess.run(
        [str(STREEBOG_BIN), str(message_path)],
        cwd=str(ROOT_DIR),
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def compute_hash_for_text(message: str) -> str:
    """Сохраняет текст во временный файл и считает его хеш."""
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as tmp:
        tmp.write(message)
        tmp_path = Path(tmp.name)

    try:
        return compute_streebog_hash(tmp_path)
    finally:
        tmp_path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(
        description="Проверяет подпись: расшифровка RSA и сравнение хешей."
    )
    parser.add_argument(
        "signed_file",
        type=Path,
        help="Файл, созданный sign_message.py",
    )
    args = parser.parse_args()

    signed_path = args.signed_file.expanduser().resolve()
    payload = json.loads(signed_path.read_text(encoding="utf-8"))

    cipher_int = int(payload["encrypted_hash"])
    private_key = payload["rsa"]["private_key"]
    d = int(private_key["d"])
    n = int(private_key["n"])

    _, decrypted_hash = rsa.decrypt_message(cipher_int, d=d, n=n)

    message_text = payload["message"]
    recomputed_hash = compute_hash_for_text(message_text)

    if decrypted_hash == recomputed_hash:
        print("Подпись корректна: хеши совпадают.")
    else:
        print("Подпись недействительна: хеши отличаются.")
        print(f"Хеш из файла (после расшифровки): {decrypted_hash}")
        print(f"Хеш, полученный заново:            {recomputed_hash}")
        sys.exit(1)


if __name__ == "__main__":
    main()
