"""1. patients.csv dosyasını denetle ve geçerli hastaları BST'ye yerleştir."""

from veri_io import csv_rows, write_rows


ALLERGIES = ("penicillin", "latex", "sulfa", "aspirin",
             "ibuprofen", "iodine", "codeine", "peanut")


def valid_id(patient_id):
    if len(patient_id) != 11 or patient_id[0] == "0":
        return False
    if not patient_id.isascii() or not patient_id.isdigit():
        return False

    digits = [int(digit) for digit in patient_id]
    # 1, 3, ... konumları Python'da 0, 2, ... indekslerine karşılık gelir.
    odd_sum = sum(digits[0:9:2])
    even_sum = sum(digits[1:9:2])
    tenth = (7 * odd_sum - even_sum) % 10
    eleventh = sum(digits[:10]) % 10
    return digits[9] == tenth and digits[10] == eleventh


def has_allergy(mask, bit):
    # Örneğin bit 2 için 00000100 maskesiyle yalnız üçüncü haneyi kontrol ederiz.
    return bool(mask & (1 << bit))


def add_allergy(mask, bit):
    return mask | (1 << bit)


def allergy_names(mask):
    names = []
    for bit, name in enumerate(ALLERGIES):
        if has_allergy(mask, bit):
            names.append(name)
    return names


def has_one_allergy(mask):
    # Tek biti açık bir sayıda 1 çıkarınca o bit kapanır.
    return mask > 0 and (mask & (mask - 1)) == 0


def anagrams(first, second):
    if len(first) != len(second):
        return False
    counts = {}
    for letter in first:
        counts[letter] = counts.get(letter, 0) + 1
    for letter in second:
        if counts.get(letter, 0) == 0:
            return False
        counts[letter] -= 1
    return True


class Patient:
    def __init__(self, patient_id, first_name, last_name, birth_year, blood_type, allergy_mask):
        self.patient_id = patient_id
        self.first_name = first_name
        self.last_name = last_name
        self.birth_year = int(birth_year)
        self.blood_type = blood_type
        self.allergy_mask = int(allergy_mask)


class BSTNode:
    def __init__(self, patient):
        self.patient = patient
        self.left = None
        self.right = None


class PatientBST:
    def __init__(self):
        self.root = None

    def insert_iterative(self, patient):
        # İlk hasta kök olur. Sonrakiler küçükse sola, büyükse sağa gider.
        if self.root is None:
            self.root = BSTNode(patient)
            return True

        node = self.root
        while True:
            if patient.patient_id == node.patient.patient_id:
                return False
            if patient.patient_id < node.patient.patient_id:
                if node.left is None:
                    node.left = BSTNode(patient)
                    return True
                # Sol dal doluysa aynı karşılaştırmayı bir alt düğümde yap.
                node = node.left
            else:
                if node.right is None:
                    node.right = BSTNode(patient)
                    return True
                node = node.right

    def insert_recursive(self, patient):
        self.root, inserted = self._insert_at(self.root, patient)
        return inserted

    def _insert_at(self, node, patient):
        # Dönüşte yeni alt ağaç kökünü geldiğimiz dala bağlarız.
        if node is None:
            return BSTNode(patient), True
        if patient.patient_id == node.patient.patient_id:
            return node, False
        if patient.patient_id < node.patient.patient_id:
            node.left, inserted = self._insert_at(node.left, patient)
        else:
            node.right, inserted = self._insert_at(node.right, patient)
        return node, inserted

    def search_iterative(self, patient_id):
        # Her kimlik 11 rakamlı. Bu yüzden metin karşılaştırması da sayı sırasını verir.
        node = self.root
        while node is not None:
            if patient_id == node.patient.patient_id:
                return node.patient
            if patient_id < node.patient.patient_id:
                node = node.left
            else:
                node = node.right
        return None

    def search_recursive(self, patient_id):
        return self._search_at(self.root, patient_id)

    def _search_at(self, node, patient_id):
        # Boş dala ulaştıysak aranan kimliğin gidebileceği başka yer kalmadı.
        if node is None:
            return None
        if patient_id == node.patient.patient_id:
            return node.patient
        if patient_id < node.patient.patient_id:
            return self._search_at(node.left, patient_id)
        return self._search_at(node.right, patient_id)

    # Eski çağrılar da aynı döngülü metotlara gider.
    insert = insert_iterative
    search = search_iterative

    def delete(self, patient_id):
        """Yaprak, tek çocuk ve iki çocuk durumlarını döngüyle ele al."""
        parent = None
        node = self.root
        while node is not None and node.patient.patient_id != patient_id:
            parent = node
            if patient_id < node.patient.patient_id:
                node = node.left
            else:
                node = node.right
        if node is None:
            return None

        removed_patient = node.patient
        if node.left is not None and node.right is not None:
            # İki çocuk varsa sağ dalın en küçük hastasını bu düğüme taşı.
            successor_parent = node
            successor = node.right
            while successor.left is not None:
                successor_parent = successor
                successor = successor.left
            node.patient = successor.patient

            # Ardılın sol çocuğu yok. Şimdi ardılın eski yerini sil.
            parent = successor_parent
            node = successor

        child = node.left
        if child is None:
            child = node.right
        # Yaprakta child None, tek çocukta kalan düğümdür.
        if parent is None:
            self.root = child
        elif parent.left is node:
            parent.left = child
        else:
            parent.right = child
        return removed_patient

    def in_order(self):
        stack = []
        node = self.root
        while node is not None or stack:
            # Sol dalı bitir, düğümü ver, sonra sağ dala geç.
            while node is not None:
                stack.append(node)
                node = node.left
            node = stack.pop()
            yield node.patient
            node = node.right

    def level_counts(self):
        if self.root is None:
            return []
        counts = []
        current_level = [self.root]
        while current_level:
            counts.append(len(current_level))
            next_level = []
            for node in current_level:
                if node.left is not None:
                    next_level.append(node.left)
                if node.right is not None:
                    next_level.append(node.right)
            current_level = next_level
        return counts

    def height(self):
        # Önce kökü saydığımız için kenar sayısı seviyeden bir eksik.
        return len(self.level_counts()) - 1


def is_prime(number):
    if number < 2:
        return False
    divisor = 2
    while divisor * divisor <= number:
        if number % divisor == 0:
            return False
        divisor += 1
    return True


def next_prime(number):
    number = max(number, 2)
    while not is_prime(number):
        number += 1
    return number


class ChainedHashSet:
    def __init__(self, expected_size):
        bucket_count = next_prime(max(2, expected_size))
        self.buckets = [[] for _ in range(bucket_count)]

    def add(self, key):
        code = 0
        for character in key:
            code = code * 31 + ord(character)

        # Modül işlemi kova indeksini verir. Kovanın içinde gerçek kimliği ararız.
        index = code % len(self.buckets)
        bucket = self.buckets[index]
        for old_key in bucket:
            if old_key == key:
                return False
        bucket.append(key)
        return True


def duplicate_pairs(ids, limit=5000):
    sample = ids[:limit]
    pairs = []
    for left in range(len(sample)):
        # Bir sonraki satırdan başlayınca her çifti yalnız bir kez inceleriz.
        for right in range(left + 1, len(sample)):
            if sample[left] == sample[right]:
                pairs.append((left, right))
    return pairs


def duplicate_rows(ids):
    # Aynı kimlik üç kez geçerse ilkini saklarız. Kalan iki satır tekrardır.
    seen = ChainedHashSet(len(ids))
    repeats = []
    for index, patient_id in enumerate(ids):
        if not seen.add(patient_id):
            repeats.append(index)
    return repeats


def build_registry(rows):
    tree = PatientBST()
    rejected = []
    typos = []
    names_by_id = {}
    # CSV'nin ilk satırı sütun adlarıdır. Hataları dosyadaki satır numarasıyla veririz.
    for line_number, row in enumerate(rows, start=2):
        patient_id = row["patient_id"]
        if not valid_id(patient_id):
            rejected.append((line_number, patient_id))
            continue

        name = row["first_name"]
        if patient_id not in names_by_id:
            tree.insert_iterative(Patient(**row))
            names_by_id[patient_id] = {name}
            continue

        # İlk hasta kaydı ağaçta kalır. Yeni ad yalnız uyarı için incelenir.
        previous_names = names_by_id[patient_id]
        for previous_name in previous_names:
            if previous_name != name and anagrams(previous_name, name):
                typos.append((line_number, patient_id, previous_name, name))
        previous_names.add(name)
    return tree, rejected, typos


def load_registry(folder):
    return build_registry(csv_rows(folder, "patients.csv"))


# Notebook'un çağırdığı bölüm: ham satırları oku, özetle ve CSV'leri yaz.

def calistir(veri, cikti):
    rows = list(csv_rows(veri, "patients.csv"))
    ids = [row["patient_id"] for row in rows]
    tree, rejected, typos = build_registry(rows)
    repeats = duplicate_rows(ids)
    pairs = duplicate_pairs(ids)
    patients = list(tree.in_order())

    print("Ham satır:", len(rows))
    print("Geçersiz kimlik:", len(rejected))
    print("Tekrar eden satır:", len(repeats))
    print("Geçerli benzersiz hasta:", len(patients))
    print("İlk", min(5000, len(ids)), "satırdaki tekrar çifti:", len(pairs))
    print("Ad benzerliği uyarısı:", len(typos))
    print("Tek alerjisi olan hasta:", sum(has_one_allergy(p.allergy_mask) for p in patients))
    print("Ham ilk 3 kimlik:", ids[:3])
    print("BST in-order ilk 3 kimlik:", [patient.patient_id for patient in patients[:3]])
    levels = tree.level_counts()
    print("Her seviyedeki düğüm sayısı:", levels)
    print("BST yüksekliği:", len(levels) - 1, "kenar")

    # Küçük örnekte özyinelemeli ekleme ve aramayı da çalıştır.
    sample_tree = PatientBST()
    sample = patients[:3]
    for patient in sample:
        sample_tree.insert_recursive(patient)
    for patient in sample:
        found = sample_tree.search_recursive(patient.patient_id)
        assert found is patient
    print("Özyinelemeli ekleme ve aramayla doğrulanan örnek kayıt:", len(sample))

    repeated_rows = [(index + 2, ids[index]) for index in repeats]
    paired_rows = [(left + 2, right + 2, ids[right]) for left, right in pairs]
    write_rows(f"{cikti}/01-gecersiz-kimlikler.csv", ("csv_satiri", "hasta_kimligi"), rejected)
    write_rows(f"{cikti}/01-tekrarlar.csv", ("csv_satiri", "hasta_kimligi"), repeated_rows)
    write_rows(f"{cikti}/01-tekrar-ciftleri.csv",
               ("ilk_csv_satiri", "ikinci_csv_satiri", "hasta_kimligi"), paired_rows)
    write_rows(f"{cikti}/01-yazim-uyarilari.csv",
               ("csv_satiri", "hasta_kimligi", "onceki_ad", "gozlenen_ad"), typos)
    return tree, len(rows), len(patients)
