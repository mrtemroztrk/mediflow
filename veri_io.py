"""Numaralı adımların ortak CSV ve metin okuma/yazma işlevleri."""

import csv


def csv_rows(folder, filename):
    with open(f"{folder}/{filename}", encoding="utf-8", newline="") as file:
        yield from csv.DictReader(file)


def lines(folder, filename):
    with open(f"{folder}/{filename}", encoding="utf-8") as file:
        return [line.strip() for line in file if line.strip()]


def write_rows(filename, header, rows):
    with open(filename, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)
