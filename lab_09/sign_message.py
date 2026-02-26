#!/usr/bin/env python3
import argparse
import json
import subprocess
from pathlib import Path

import rsa


ROOT_DIR = Path(__file__).resolve().parent
STREEBOG_BIN = ROOT_DIR / "streebog"


def compute_streebog_hash(message_path: Path) -> str:
    """Хеширует файл с помощью внешнего streebog."""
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


def main():
    parser = argparse.ArgumentParser(
        description="Подписывает сообщение: хеширование Streebog + RSA."
    )
    parser.add_argument(
        "message_file",
        type=Path,
        help="Путь к файлу с исходным текстом сообщения",
    )
    parser.add_argument(
        "output_file",
        type=Path,
        help="Путь к файлу, куда будет сохранён результат",
    )
    args = parser.parse_args()

    message_path = args.message_file.expanduser().resolve()
    output_path = args.output_file.expanduser().resolve()

    message_text = message_path.read_text(encoding="utf-8")
    digest = compute_streebog_hash(message_path)

    keys = rsa.generate_keys()
    encrypted_hash, _ = rsa.encrypt_message(digest, e=keys["e"], n=keys["n"])

    payload = {
        "message": message_text,
        "encrypted_hash": str(encrypted_hash),
        "rsa": {
            "public_key": {"e": str(keys["e"]), "n": str(keys["n"])},
            "private_key": {"d": str(keys["d"]), "n": str(keys["n"])},
        },
    }

    output_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Результат сохранён в {output_path}")


if __name__ == "__main__":
    main()
