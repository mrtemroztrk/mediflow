"""8. Reçete maliyetini, bölüm listelerini ve metin örneklerini işle."""

from random import Random
from sys import getsizeof

from veri_io import csv_rows, lines, write_rows


# A. Reçete matrisleri ve ortak saatler

def load_pharmacy(folder):
    drugs = list(csv_rows(folder, "drugs.csv"))
    drug_index = {}
    for column, drug in enumerate(drugs):
        drug_index[drug["drug_code"]] = column

    patient_index = {}
    dense = []
    for prescription in csv_rows(folder, "prescriptions.csv"):
        patient = prescription["patient_id"]
        if patient not in patient_index:
            patient_index[patient] = len(dense)
            dense.append([0] * len(drugs))

        row = patient_index[patient]
        column = drug_index[prescription["drug_code"]]
        # Aynı hastaya aynı ilaç tekrar yazılırsa dozları aynı hücrede toplarız.
        dense[row][column] += int(prescription["doses_per_day"])

    # COO gösterimi yalnız dolu hücreleri (satır, sütun, değer) olarak saklar.
    sparse = []
    for row, doses in enumerate(dense):
        for column, value in enumerate(doses):
            if value != 0:
                sparse.append((row, column, value))
    return list(patient_index), drugs, dense, sparse


def _matrix_width(matrix):
    if not matrix:
        return 0
    width = len(matrix[0])
    for row in matrix:
        if len(row) != width:
            raise ValueError("Matrisin tüm satırları aynı uzunlukta olmalı.")
    return width


def daily_costs(matrix, drug_costs):
    if matrix and _matrix_width(matrix) != len(drug_costs):
        raise ValueError("İlaç fiyatı sayısı matrisin sütun sayısıyla eşleşmeli.")
    totals = []
    for row in matrix:
        # Bir satır tek hastaya ait. Her ilacın dozunu kendi birim fiyatıyla çarparız.
        total = 0
        for doses, price in zip(row, drug_costs):
            total += doses * price
        totals.append(total)
    return totals


def transpose(matrix):
    result = []
    for column in range(_matrix_width(matrix)):
        # Eski sütun, yeni satır olur.
        result.append([row[column] for row in matrix])
    return result


def emergency_doses(row_count, drug_count, seed):
    rng = Random(seed)
    doses = []
    for _ in range(row_count):
        row = []
        for _ in range(drug_count):
            value = 0
            if rng.random() < 0.02:
                value = rng.randint(1, 2)
            row.append(value)
        doses.append(row)
    return doses


def add_matrices(first, second):
    if len(first) != len(second):
        raise ValueError("Matrislerin satır sayısı eşit olmalı.")
    if _matrix_width(first) != _matrix_width(second):
        raise ValueError("Matrislerin sütun sayısı eşit olmalı.")
    total = []
    for left, right in zip(first, second):
        total.append([a + b for a, b in zip(left, right)])
    return total


def gcd(first, second):
    first, second = abs(first), abs(second)
    while second != 0:
        remainder = first % second
        first = second
        second = remainder
    return first


def lcm(first, second):
    if first == 0 or second == 0:
        return 0
    return abs(first // gcd(first, second) * second)


def dose_coincidences(row, intervals):
    active = []
    for column, doses in enumerate(row):
        if doses > 0:
            active.append(column)
    if len(active) < 2:
        return [], []

    for column in active:
        if intervals[column] < 1:
            raise ValueError("Doz aralığı pozitif olmalı.")

    pairs = []
    common_period = 1
    for position, first in enumerate(active):
        # Örneğin 6 ve 8 saatlik iki aralık 24 saatte bir yeniden çakışır.
        common_period = lcm(common_period, intervals[first])
        for second in active[position + 1:]:
            period = lcm(intervals[first], intervals[second])
            hours = list(range(0, 24, period))
            pairs.append((first, second, hours))
    return pairs, list(range(0, 24, common_period))


# B. Bölüm listeleri ve klinik takvimi

def merge_visits(first, second):
    merged = []
    left = 0
    right = 0
    while left < len(first) and right < len(second):
        if first[left] <= second[right]:
            merged.append(first[left])
            left += 1
        else:
            merged.append(second[right])
            right += 1
    merged.extend(first[left:])
    merged.extend(second[right:])
    return merged


def intersection_two_pointers(first, second):
    shared = []
    left = 0
    right = 0
    while left < len(first) and right < len(second):
        left_id = first[left]
        right_id = second[right]
        # Listeler sıralı. Küçük kimlik diğer listenin kalanında bulunamaz.
        if left_id < right_id:
            left += 1
        elif right_id < left_id:
            right += 1
        else:
            # Tekrarlı girdi olsa bile ortak kimliği bir kez yaz.
            if not shared or shared[-1] != left_id:
                shared.append(left_id)
            left += 1
            right += 1
    return shared


def intersection_set(first, second):
    available = set(second)
    shared = []
    for patient in first:
        if patient in available:
            shared.append(patient)
            available.remove(patient)
    return shared


def move_zeros(schedule):
    # Dolu slotları karşılaştığımız sırayla sola yaz.
    write = 0
    for value in schedule:
        if value != 0 and value != "0":
            schedule[write] = value
            write += 1

    zero = 0
    if schedule and isinstance(schedule[0], str):
        zero = "0"
    for index in range(write, len(schedule)):
        schedule[index] = zero


# C. Yatak notu, Caesar ve sentetik dizi pencereleri

def last_digit(note):
    for letter in reversed(note):
        if "0" <= letter <= "9":
            return int(letter)
    return None


def caesar(text, key):
    shifted = []
    for letter in text:
        if "A" <= letter <= "Z":
            base = ord("A")
        elif "a" <= letter <= "z":
            base = ord("a")
        else:
            shifted.append(letter)
            continue
        letter_number = ord(letter) - base
        shifted_number = (letter_number + key) % 26
        shifted.append(chr(base + shifted_number))
    return "".join(shifted)


def try_all_keys(ciphertext):
    return [(key, caesar(ciphertext, -key)) for key in range(26)]


COMPLEMENT = {"A": "T", "T": "A", "C": "G", "G": "C"}


def palindrome_sites(sequence):
    matches = []
    for start in range(len(sequence)):
        for width in (6, 8):
            window = sequence[start:start + width]
            if len(window) < width:
                continue
            matches_all_pairs = True
            for offset in range(width // 2):
                left = window[offset]
                right = window[width - 1 - offset]
                if COMPLEMENT.get(left) != right:
                    matches_all_pairs = False
                    break
            if matches_all_pairs:
                matches.append((start + 1, width, window))
    return matches


def read_samples(folder):
    name = None
    sequence = []
    for line in lines(folder, "dna_samples.txt"):
        if line.startswith(">"):
            if name is not None:
                yield name, "".join(sequence)
            name = line[1:]
            sequence = []
        else:
            if name is None:
                raise ValueError("Örnek, bir başlık satırıyla başlamalı.")
            sequence.append(line.upper())
    if name is not None:
        yield name, "".join(sequence)


# Notebook örneği: her işi çalıştır, yalnız küçük bir ön izleme bas.

def _common_hours(patients, dense, drug_codes, intervals):
    rows = []
    for patient, doses in zip(patients, dense):
        pairs, all_hours = dose_coincidences(doses, intervals)
        for left, right, hours in pairs:
            drugs = drug_codes[left] + "+" + drug_codes[right]
            rows.append((patient, drugs, " ".join(map(str, hours))))
        if all_hours:
            rows.append((patient, "Tümü", " ".join(map(str, all_hours))))
    return rows


def _show_pharmacy(veri, cikti, seed):
    patients, drugs, dense, sparse = load_pharmacy(veri)
    prices = [float(drug["unit_cost_tl"]) for drug in drugs]
    intervals = [int(drug["interval_hours"]) for drug in drugs]
    codes = [drug["drug_code"] for drug in drugs]

    extra = emergency_doses(len(patients), len(drugs), seed)
    updated = add_matrices(dense, extra)
    before = daily_costs(dense, prices)
    after = daily_costs(updated, prices)
    cost_rows = list(zip(patients, before, after))
    changed = [row for row in cost_rows if row[1] != row[2]]

    print("Dense hücre:", len(patients) * len(drugs), "| COO üçlüsü:", len(sparse))
    dense_bytes = getsizeof(dense) + sum(getsizeof(row) for row in dense)
    sparse_bytes = getsizeof(sparse) + sum(getsizeof(triple) for triple in sparse)
    print("Kapsayıcı belleği, dense / COO:", dense_bytes, "/", sparse_bytes, "bayt")
    if changed:
        print("İlk maliyet örneği:", changed[0][1], "→", changed[0][2], "TL")
    print("6 ve 8 saat için ortak periyot:", lcm(6, 8), "saat")

    stock_before = [sum(column) for column in transpose(dense)]
    stock_after = [sum(column) for column in transpose(updated)]
    write_rows(f"{cikti}/08-eczane-maliyeti.csv",
               ("hasta_kimligi", "normal_tl", "ek_dozlarla_tl"), cost_rows)
    write_rows(f"{cikti}/08-eczane-stok.csv",
               ("ilac", "normal_doz", "ek_dozlarla"), zip(codes, stock_before, stock_after))
    write_rows(f"{cikti}/08-ortak-doz-saatleri.csv",
               ("hasta_kimligi", "ilaclar", "saatler"), _common_hours(patients, dense, codes, intervals))
    return len(changed)


def _show_lists(veri, cikti):
    first = lines(veri, "cardiology_visits.txt")
    second = lines(veri, "neurology_visits.txt")
    merged = merge_visits(first, second)
    shared = intersection_two_pointers(first, second)
    assert shared == intersection_set(first, second)
    print("Birleşik ziyaret:", len(merged), "| Ortak hasta:", len(shared))

    schedule_text = " ".join(lines(veri, "clinic_schedule.txt"))
    schedule = schedule_text.split()
    before = schedule[:]
    move_zeros(schedule)
    print("Takvim önce :", " ".join("0" if slot == "0" else "·" for slot in before))
    print("Takvim sonra:", " ".join("0" if slot == "0" else "·" for slot in schedule))

    write_rows(f"{cikti}/08-birlesik-ziyaretler.csv", ("hasta_kimligi",), [(pid,) for pid in merged])
    write_rows(f"{cikti}/08-ortak-ziyaretler.csv", ("hasta_kimligi",), [(pid,) for pid in shared])
    write_rows(f"{cikti}/08-takvim.csv", ("once", "sonra"), zip(before, schedule))


def _show_texts(veri, cikti, tree):
    bed_rows = [(note, last_digit(note)) for note in lines(veri, "bed_notes.txt")]
    write_rows(f"{cikti}/08-yatak-numaralari.csv", ("not", "yatak"), bed_rows)

    names = []
    for patient in tree.in_order():
        names.append(patient.first_name)
        if len(names) == 5:
            break
    key = 7
    encrypted = [caesar(name, key) for name in names]
    decrypted = [caesar(name, -key) for name in encrypted]
    assert decrypted == names
    name_rows = list(enumerate(encrypted, start=1))
    write_rows(f"{cikti}/08-caesar-sifreli.csv", ("ornek", "sifreli_ad"), name_rows)

    if names:
        candidates = try_all_keys(encrypted[0])
        print("Caesar:", names[0], "→", encrypted[0], "→", candidates[key][1])
        write_rows(f"{cikti}/08-caesar-adaylari.csv", ("anahtar", "aday_ad"), candidates)

    matches = []
    for sample_name, sequence in read_samples(veri):
        for start, width, window in palindrome_sites(sequence):
            matches.append((sample_name, start, width, window))
    print("Sentetik dizi eşleşmelerinden ilk 2:", matches[:2])
    write_rows(f"{cikti}/08-pencere-eslesmeleri.csv",
               ("ornek", "baslangic", "boy", "pencere"), matches)


def calistir(veri, cikti, tree, seed):
    changed = _show_pharmacy(veri, cikti, seed)
    _show_lists(veri, cikti)
    _show_texts(veri, cikti, tree)
    return changed
