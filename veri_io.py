"""Numaralı adımları yükleme ve ortak dosya işlemleri."""

import csv
import sys
from pathlib import Path


# Terminal başka bir klasörde açılsa da proje dosyalarını burada buluruz.
PROJE = Path(__file__).resolve().parent


def terminali_hazirla():
    # Bazı Windows terminalleri ve dosyaya yönlendirilen çıktılar Türkçeyi yazamaz.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if sys.version_info < (3, 10):
        raise SystemExit("MediFlow için Python 3.10 veya üstü gerekiyor.")


def adim_yukle(name):
    # Numaralı dosya adını Python'a metin olarak veriyoruz.
    return __import__(name)


def csv_rows(folder, filename):
    # utf-8-sig, bazı programların ilk sütunun başına eklediği BOM işaretini atlar.
    with (Path(folder) / filename).open(encoding="utf-8-sig", newline="") as file:
        yield from csv.DictReader(file)


def lines(folder, filename):
    with (Path(folder) / filename).open(encoding="utf-8-sig") as file:
        return [line.strip() for line in file if line.strip()]


def write_rows(filename, header, rows):
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Satır sonlarını CSV yazıcısı yönetir. Windows'ta fazladan boş satır oluşmaz.
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)
