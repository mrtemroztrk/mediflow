"""5. On sıralama, beş arama ve bunların laboratuvar verisine uygulanışı."""

from random import Random

from veri_io import adim_yukle, csv_rows, write_rows

kayit = adim_yukle("1-hasta-kayitlari")


# A. Sıralama. key, bir kaydın hangi alanına göre sıralanacağını söyler.
# Sayı listelerinde varsayılan key sayının kendisidir.

def identity(value):
    return value


def selection_sort(items, key=identity):
    values = list(items)
    # Her turda kalan en küçük değeri bulup sıralı bölümün sonuna ekleriz.
    for start in range(len(values) - 1):
        smallest = start
        for index in range(start + 1, len(values)):
            if key(values[index]) < key(values[smallest]):
                smallest = index
        values[start], values[smallest] = values[smallest], values[start]
    return values


def bubble_sort(items, key=identity):
    values = list(items)
    for end in range(len(values) - 1, 0, -1):
        swapped = False
        for left in range(end):
            right = left + 1
            if key(values[right]) < key(values[left]):
                values[left], values[right] = values[right], values[left]
                swapped = True
        # Bir tur boyunca hiçbir komşu yer değiştirmediyse liste sıralıdır.
        if not swapped:
            break
    return values


def _insertion_range(values, start, end, key):
    for index in range(start + 1, end):
        item = values[index]
        item_key = key(item)
        position = index
        # Büyük olanları sağa kaydır ve boşalan yere item'ı yaz.
        while position > start and item_key < key(values[position - 1]):
            values[position] = values[position - 1]
            position -= 1
        values[position] = item


def insertion_sort(items, key=identity):
    values = list(items)
    _insertion_range(values, 0, len(values), key)
    return values


def _merge_ranges(values, start, middle, end, key):
    # Sınırdaki iki kayıt doğru sıradaysa iki parça zaten birleşmiş sayılır.
    if middle == end or key(values[middle - 1]) <= key(values[middle]):
        return

    left = start
    right = middle
    merged = []
    while left < middle and right < end:
        # Eşit anahtarda soldan almak sıralamayı kararlı yapar.
        if key(values[left]) <= key(values[right]):
            merged.append(values[left])
            left += 1
        else:
            merged.append(values[right])
            right += 1
    merged.extend(values[left:middle])
    merged.extend(values[right:end])
    values[start:end] = merged


def _merge_sort_range(values, start, end, key):
    # Boş veya tek elemanlı parçalar zaten sıralı. Bölme burada durur.
    if end - start < 2:
        return
    middle = (start + end) // 2
    _merge_sort_range(values, start, middle, key)
    _merge_sort_range(values, middle, end, key)
    _merge_ranges(values, start, middle, end, key)


def merge_sort(items, key=identity):
    values = list(items)
    _merge_sort_range(values, 0, len(values), key)
    return values


def _partition(values, start, end, pivot_index, key):
    # Hoare bölmesi: pivotu başa koy, iki uçtan yanlış taraftaki kayıtları ara.
    values[start], values[pivot_index] = values[pivot_index], values[start]
    pivot_key = key(values[start])
    left = start
    right = end

    while True:
        while key(values[left]) < pivot_key:
            left += 1
        while key(values[right]) > pivot_key:
            right -= 1
        if left >= right:
            # Bu indeks sol parçanın sonudur. Pivotun burada olması gerekmez.
            return right
        values[left], values[right] = values[right], values[left]
        left += 1
        right -= 1


def quick_sort(items, key=identity, *, pivot="random", stats=None):
    if pivot not in ("random", "first"):
        raise ValueError("Pivot 'random' veya 'first' olmalı.")
    values = list(items)
    rng = Random(2026)
    if stats is not None:
        stats["partition_depth"] = 0
        stats["call_depth"] = 0

    def sort_range(start, end, depth, call_depth):
        while start < end:
            if stats is not None:
                stats["partition_depth"] = max(stats["partition_depth"], depth)
                stats["call_depth"] = max(stats["call_depth"], call_depth)

            pivot_index = start
            if pivot == "random":
                pivot_index = rng.randrange(start, end + 1)
            split = _partition(values, start, end, pivot_index, key)

            # Küçük parçayı recursive sırala, büyük parçaya döngüyle devam et.
            # Böylece dengesiz pivot toplam işi artırsa da çağrı yığını büyümez.
            depth += 1
            if split - start + 1 < end - split:
                sort_range(start, split, depth, call_depth + 1)
                start = split + 1
            else:
                sort_range(split + 1, end, depth, call_depth + 1)
                end = split

    sort_range(0, len(values) - 1, 1, 1)
    return values


def comb_sort(items, key=identity, *, shrink=1.3, stats=None):
    if shrink <= 1:
        raise ValueError("Küçültme oranı 1'den büyük olmalı.")
    values = list(items)
    gap = len(values)
    comparisons = 0
    swapped = True

    while gap > 1 or swapped:
        gap = max(1, int(gap / shrink))
        swapped = False
        comparisons += max(0, len(values) - gap)
        for left in range(len(values) - gap):
            right = left + gap
            if key(values[right]) < key(values[left]):
                values[left], values[right] = values[right], values[left]
                swapped = True
    if stats is not None:
        stats["comparisons"] = comparisons
    return values


def counting_sort(items, key=identity, *, minimum=0, maximum=None):
    values = list(items)
    if not values:
        return []
    keys = [key(item) for item in values]
    if maximum is None:
        maximum = max(keys)
    counts = [0] * (maximum - minimum + 1)

    for value in keys:
        if value < minimum or value > maximum:
            raise ValueError("Anahtar, counting sort aralığının dışında.")
        counts[value - minimum] += 1

    # Birikimli toplam, her anahtarın çıkışta biteceği konumu verir.
    for index in range(1, len(counts)):
        counts[index] += counts[index - 1]

    output = [None] * len(values)
    # Aynı anahtardaki kayıtların sırasını korumak için sondan yerleştir.
    for index in range(len(values) - 1, -1, -1):
        group = keys[index] - minimum
        counts[group] -= 1
        output[counts[group]] = values[index]
    return output


def radix_sort(items, key=identity):
    # Çiftin ilk alanı sayı, ikinci alanı sıralanacak asıl kayıttır.
    pairs = []
    largest = 0
    for item in items:
        number = key(item)
        if number < 0:
            raise ValueError("Radix sort negatif olmayan anahtarlarla çalışır.")
        pairs.append((number, item))
        largest = max(largest, number)

    place = 1

    def digit(pair):
        # Örneğin 473 için place=10 olduğunda önce 47, sonra 7 elde ederiz.
        return (pair[0] // place) % 10

    # 1, 10, 100... basamaklarında aynı kararlı counting sort'u kullan.
    while place <= largest:
        pairs = counting_sort(pairs, digit, maximum=9)
        place *= 10
    return [item for number, item in pairs]


def bucket_sort(items, key=identity):
    values = list(items)
    bucket_count = max(1, len(values) // 8)
    buckets = [[] for _ in range(bucket_count)]
    for item in values:
        number = key(item)
        if not 0 <= number <= 1:
            raise ValueError("Bucket sort 0 ile 1 arasındaki anahtarlarla çalışır.")
        index = int(number * bucket_count)
        if index == bucket_count:  # Yuvarlanmış 1.0 son kovaya gider.
            index -= 1
        buckets[index].append(item)

    output = []
    for bucket in buckets:
        output.extend(insertion_sort(bucket, key))
    return output


def tim_sort(items, key=identity):
    values = list(items)
    size = len(values)
    width = 32

    # Önce küçük parçaları insertion ile sırala.
    for start in range(0, size, width):
        end = min(start + width, size)
        _insertion_range(values, start, end, key)

    # Komşu parçaları birleştirerek parça boyunu iki katına çıkar.
    while width < size:
        for start in range(0, size, width * 2):
            middle = min(start + width, size)
            end = min(start + width * 2, size)
            _merge_ranges(values, start, middle, end, key)
        width *= 2
    return values


# B. Aramalar (indeks veya -1, hedefle yapılan karşılaştırma sayısı) döndürür.
# Bir anahtara hem == hem < uygulanırsa iki karşılaştırma sayılır.

def linear_search(values, target):
    for index, value in enumerate(values):
        if value == target:
            return index, index + 1
    return -1, len(values)


def jump_search(values, target):
    size = len(values)
    if size == 0:
        return -1, 0

    block_size = int(size ** 0.5)
    start = 0
    comparisons = 0
    while start < size:
        end = min(start + block_size, size)
        last = values[end - 1]
        comparisons += 1
        if last >= target:
            # Hedefin bulunabileceği tek blok burada.
            for index in range(start, end - 1):
                comparisons += 1
                if values[index] == target:
                    return index, comparisons
            comparisons += 1
            if last == target:
                return end - 1, comparisons
            return -1, comparisons
        start = end
    return -1, comparisons


class MonitorLog:
    """Bu günlük aramaya get(index) sunar. Eleman sayısını vermez."""

    def __init__(self, values):
        self._values = values

    def get(self, index):
        if index < 0:
            raise IndexError(index)
        return self._values[index]


def _binary_between(log, target, first, last):
    comparisons = 0
    while first <= last:
        middle = (first + last) // 2
        try:
            value = log.get(middle)
        except IndexError:
            # Exponential search, sonu bilinmeyen günlükte sınırı aşabilir.
            last = middle - 1
            continue
        comparisons += 1
        if value == target:
            return middle, comparisons
        comparisons += 1
        # Liste sıralı. Ortadaki değer küçükse soldaki değerlerin hepsi de küçüktür.
        if value < target:
            first = middle + 1
        else:
            last = middle - 1
    return -1, comparisons


def binary_search(values, target):
    return _binary_between(MonitorLog(values), target, 0, len(values) - 1)


def exponential_search(log, target):
    try:
        first_value = log.get(0)
    except IndexError:
        return -1, 0
    if first_value == target:
        return 0, 1
    if first_value > target:
        return -1, 2

    first = 1
    last = 1
    comparisons = 2
    # Uzunluğu bilmediğimiz için 1, 2, 4, 8... konumlarına bakarak üst sınırı ararız.
    while True:
        try:
            value = log.get(last)
        except IndexError:
            break
        comparisons += 1
        if value == target:
            return last, comparisons
        comparisons += 1
        if value > target:
            break
        first = last + 1
        last *= 2

    # Son yoklamadan önceki aralıkta binary search yap.
    index, binary_comparisons = _binary_between(log, target, first, last - 1)
    return index, comparisons + binary_comparisons


def fibonacci_bound(size):
    """Aralığı kapsayan Fibonacci sayısının indeksini ve komşu iki değeri ver."""
    index = 2
    length = previous = 1
    while length < size:
        length, previous = length + previous, length
        index += 1
    return index, length, previous


def fibonacci_search(values, target):
    size = len(values)
    if size == 0:
        return -1, 0

    _, length, previous = fibonacci_bound(size)
    offset = -1  # Arama dışı bırakılan son sol indeks.
    comparisons = 0
    while length > 1:
        two_before = length - previous
        index = min(offset + two_before, size - 1)
        value = values[index]
        comparisons += 1
        if value == target:
            return index, comparisons
        comparisons += 1
        if value < target:
            offset = index
            length, previous = previous, two_before
        else:
            length, previous = two_before, previous - two_before

    last = offset + 1
    if previous and last < size:
        comparisons += 1
        if values[last] == target:
            return last, comparisons
    return -1, comparisons


def fibonacci_recursive(index):
    if index < 2:
        return index
    return fibonacci_recursive(index - 1) + fibonacci_recursive(index - 2)


def fibonacci_iterative(index):
    first = 0
    second = 1
    for _ in range(index):
        first, second = second, first + second
    return first


def fibonacci_memoized(index):
    cache = {0: 0, 1: 1}

    def calculate(position):
        if position not in cache:
            cache[position] = calculate(position - 1) + calculate(position - 2)
        return cache[position]

    return calculate(index)


SEARCHES = (
    ("Linear", linear_search),
    ("Jump", jump_search),
    ("Binary", binary_search),
    ("Exponential", exponential_search),
    ("Fibonacci", fibonacci_search),
)


# C. İşe göre sıralama anahtarı

def read_results(folder):
    for row in csv_rows(folder, "lab_results.csv"):
        row["timestamp_s"] = int(row["timestamp_s"])
        row["norm_value"] = float(row["norm_value"])
        yield row


def by_triage(row):
    return int(row["triage_level"])


def by_patient_id(row):
    return int(row["patient_id"])


def by_value(row):
    return row["norm_value"]


def by_timestamp(row):
    return row["timestamp_s"]


def by_test_and_value(row):
    return row["test_code"], row["norm_value"]


def by_result_id(row):
    return row["result_id"]


def order_triage(rows):
    return counting_sort(rows, by_triage, minimum=1, maximum=5)


def order_patients(rows):
    return radix_sort(rows, by_patient_id)


def order_values(rows):
    return bucket_sort(rows, by_value)


def order_timestamps(rows):
    return insertion_sort(rows, by_timestamp)


def order_test_values(rows):
    return merge_sort(rows, by_test_and_value)


def registered_rows(folder):
    rows = list(csv_rows(folder, "patients.csv"))
    seen = kayit.ChainedHashSet(len(rows))
    valid_rows = []
    for row in rows:
        patient_id = row["patient_id"]
        if kayit.valid_id(patient_id) and seen.add(patient_id):
            valid_rows.append(row)
    return valid_rows


def histogram(values, bins=10):
    counts = [0] * bins
    for row in values:
        index = min(bins - 1, int(by_value(row) * bins))
        counts[index] += 1
    return counts


# Notebook örneği: aynı girdileri farklı işlere göre sırala ve bir sonuç ara.

def _adjacent_inversions(rows):
    count = 0
    for index in range(1, len(rows)):
        if by_timestamp(rows[index - 1]) > by_timestamp(rows[index]):
            count += 1
    return count


def _show_search(results):
    by_id = merge_sort(results, by_result_id)
    ids = [row["result_id"] for row in by_id]
    target = ids[len(ids) // 3]
    print("Aranan sonuç:", target)
    for name, search in SEARCHES:
        source = ids
        if name == "Exponential":
            source = MonitorLog(ids)
        index, comparisons = search(source, target)
        print(f"  {name}: indeks {index}, {comparisons} anahtar karşılaştırması")


def calistir(veri, cikti):
    results = list(read_results(veri))
    by_time = order_timestamps(results)
    triage_rows = list(csv_rows(veri, "er_arrivals.csv"))
    by_level = order_triage(triage_rows)
    by_patient = order_patients(registered_rows(veri))
    by_amount = order_values(results)
    by_test = order_test_values(results)

    print("Zaman sırasında bitişik ters çift:",
          _adjacent_inversions(results), "→", _adjacent_inversions(by_time))
    print("İlk 3 triyaj seviyesi:", [by_triage(row) for row in by_level[:3]])
    for level in range(1, 6):
        before = [row for row in triage_rows if by_triage(row) == level]
        after = [row for row in by_level if by_triage(row) == level]
        assert before == after
    print("Aynı seviyede geliş sırası korundu.")
    print("İlk 3 hasta kimliği:", [row["patient_id"] for row in by_patient[:3]])
    print("Lab histogramı:", histogram(by_amount))
    print("İlk 3 test/değer:", [by_test_and_value(row) for row in by_test[:3]])
    if by_time:
        _show_search(results)
        columns = ("result_id", "patient_id", "test_code", "norm_value", "timestamp_s")
        rows = ([row[column] for column in columns] for row in by_time)
        write_rows(f"{cikti}/05-zaman-sirali-sonuclar.csv", columns, rows)
    return len(by_time)
