"""9. Deneyleri üçer kez çalıştır ve süreleri CSV'ye yaz.

python 9-olcumler.py lab veri_tam 2026 olcum-lab.csv
python 9-olcumler.py diger veri_tam olcum-diger.csv
python 9-olcumler.py kayit veri_tam olcum-kayit.csv
"""

import sys
from random import Random
from time import perf_counter

from veri_io import PROJE, adim_yukle, csv_rows, lines, terminali_hazirla, write_rows

registry = adim_yukle("1-hasta-kayitlari")
triage = adim_yukle("2-acil-triyaj")
lab = adim_yukle("5-laboratuvar")
outbreak = adim_yukle("6-temas-kumeleri")
exchange = adim_yukle("8-eczane-ve-veri")

HEADER = ("experiment", "algorithm", "n", "median_seconds", "metric", "value")


def measure(job, *args, **kwargs):
    """Fonksiyonu aynı girdilerle üç kez çağır. Ortadaki süreyi döndür."""
    times = []
    for _ in range(3):
        result = None  # Önceki sonucu ölçüm başlamadan bırak.
        start = perf_counter()
        result = job(*args, **kwargs)
        times.append(perf_counter() - start)
    # Örneğin 1, 9, 2 saniyelik üç ölçümü sıralayınca ortadaki değer 2 olur.
    median = lab.insertion_sort(times)[1]
    return median, result


# A. Laboratuvar deneyleri

def _counting_integers(values):
    return lab.counting_sort(values, maximum=4095)


def _fraction(number):
    return number / 4096


def _bucket_integers(values):
    return lab.bucket_sort(values, _fraction)


def _growth(rows, rng):
    sizes = (1000, 5000, 10000, 50000, 100000, 300000)
    algorithms = (
        ("Selection", lab.selection_sort),
        ("Bubble", lab.bubble_sort),
        ("Insertion", lab.insertion_sort),
        ("Merge", lab.merge_sort),
        ("Quick", lab.quick_sort),
        ("Comb", lab.comb_sort),
        ("Counting", _counting_integers),
        ("Radix", lab.radix_sort),
        ("Bucket", _bucket_integers),
        ("Simplified Tim", lab.tim_sort),
        ("Python Tim baseline", sorted),
    )
    values = [rng.randrange(4096) for _ in range(sizes[-1])]
    slow = ("Selection", "Bubble", "Insertion", "Comb")
    for size in sizes:
        sample = values[:size]
        reference = lab.merge_sort(sample)
        for name, sort in algorithms:
            if size > 10000 and name in slow:
                continue
            seconds, output = measure(sort, sample)
            assert output == reference, (name, size)
            rows.append(("Growth", name, size, seconds, "", ""))
        print(f"Büyüme deneyi tamamlandı: n={size}", flush=True)


def _compare_job(rows, name, data, key, chosen, alternatives):
    chosen_name, sort = chosen
    seconds, output = measure(sort, data)
    expected = [key(row) for row in output]
    assert all(left <= right for left, right in zip(expected, expected[1:]))
    rows.append((name, chosen_name, len(data), seconds, "", ""))

    for other_name, other_sort in alternatives:
        seconds, output = measure(other_sort, data, key=key)
        assert [key(row) for row in output] == expected, (name, other_name)
        rows.append((name, other_name, len(data), seconds, "", ""))
    print("İş ölçüldü:", name, flush=True)


def _hospital_jobs(rows, folder, results):
    arrivals = list(csv_rows(folder, "er_arrivals.csv"))
    patients = lab.registered_rows(folder)
    _compare_job(rows, "ER by triage", arrivals, lab.by_triage,
                 ("Counting", lab.order_triage),
                 (("Merge", lab.merge_sort), ("Insertion", lab.insertion_sort)))
    _compare_job(rows, "Patients by ID", patients, lab.by_patient_id,
                 ("Radix", lab.order_patients),
                 (("Merge", lab.merge_sort), ("Quick", lab.quick_sort)))
    _compare_job(rows, "Lab by value", results, lab.by_value,
                 ("Bucket", lab.order_values),
                 (("Merge", lab.merge_sort), ("Quick", lab.quick_sort)))
    _compare_job(rows, "Lab by timestamp", results, lab.by_timestamp,
                 ("Insertion", lab.order_timestamps),
                 (("Simplified Tim", lab.tim_sort), ("Merge", lab.merge_sort),
                  ("Python Tim baseline", sorted)))
    _compare_job(rows, "Lab by test and value", results, lab.by_test_and_value,
                 ("Merge", lab.order_test_values),
                 (("Quick", lab.quick_sort), ("Simplified Tim", lab.tim_sort)))


def _sort_experiments(rows, results, rng):
    ordered = list(range(5000))
    for pivot in ("first", "random"):
        stats = {}
        seconds, output = measure(lab.quick_sort, ordered, pivot=pivot, stats=stats)
        assert output == ordered
        for metric, value in stats.items():
            rows.append(("Quick pivot", pivot, len(ordered), seconds, metric, value))

    sample = [rng.randrange(100000) for _ in range(10000)]
    for shrink in (1.1, 1.3, 2.0):
        stats = {}
        seconds, _ = measure(lab.comb_sort, sample, shrink=shrink, stats=stats)
        rows.append(("Comb shrink", str(shrink), len(sample), seconds,
                     "comparisons", stats["comparisons"]))
    _stability(rows, results)


def _stability(rows, results):
    by_time = lab.order_timestamps(results[:900])
    codes = lab.merge_sort({row["test_code"] for row in by_time})
    rank_by_code = {code: index for index, code in enumerate(codes)}

    def code_rank(row):
        return rank_by_code[row["test_code"]]

    def bucket_rank(row):
        return code_rank(row) / len(codes)

    algorithms = (
        ("Selection", lab.selection_sort),
        ("Bubble", lab.bubble_sort),
        ("Insertion", lab.insertion_sort),
        ("Merge", lab.merge_sort),
        ("Quick", lab.quick_sort),
        ("Comb", lab.comb_sort),
        ("Counting", lab.counting_sort),
        ("Radix", lab.radix_sort),
        ("Bucket", lab.bucket_sort),
        ("Simplified Tim", lab.tim_sort),
    )
    for name, sort in algorithms:
        key = code_rank
        if name == "Bucket":
            key = bucket_rank
        seconds, output = measure(sort, by_time, key)
        reversals = 0
        for index in range(1, len(output)):
            left = output[index - 1]
            right = output[index]
            if left["test_code"] == right["test_code"] and left["timestamp_s"] > right["timestamp_s"]:
                reversals += 1
        rows.append(("Stability", name, len(by_time), seconds,
                     "equal-key adjacent timestamp inversions", reversals))


def _lookups(search, source, targets):
    found = []
    for target in targets:
        found.append(search(source, target))
    return found


def _search_experiments(rows, results, rng):
    records = lab.merge_sort(results, lab.by_result_id)
    values = [row["result_id"] for row in records]
    log = lab.MonitorLog(values)
    indexes = [rng.randrange(len(values)) for _ in range(10000)]
    targets = [values[index] for index in indexes]
    for name, search in lab.SEARCHES:
        source = values
        if name == "Exponential":
            source = log
        seconds, output = measure(_lookups, search, source, targets)
        assert [index for index, count in output] == indexes
        comparisons = sum(count for index, count in output)
        rows.append(("Search", name, len(values), seconds, "key comparisons", comparisons))
        print("10.000 arama tamamlandı:", name, flush=True)

    methods = (
        ("Recursive", lab.fibonacci_recursive),
        ("Iterative", lab.fibonacci_iterative),
        ("Memoized", lab.fibonacci_memoized),
    )
    # Üç üretim yöntemi aramanın gerçekten kullandığı sınırı hesaplar.
    bound_index, bound, _ = lab.fibonacci_bound(len(values))
    for name, calculate in methods:
        seconds, number = measure(calculate, bound_index)
        assert number == bound
        rows.append(("Fibonacci generation", name, bound_index, seconds,
                     f"F({bound_index})", number))


def run_lab(folder, output, seed):
    rng = Random(seed)
    rows = []
    _growth(rows, rng)
    results = list(lab.read_results(folder))
    _hospital_jobs(rows, folder, results)
    _sort_experiments(rows, results, rng)
    write_rows(output, HEADER, rows)  # Uzun arama deneyi başlamadan mevcut sonuçları kaydet.
    _search_experiments(rows, results, rng)
    write_rows(output, HEADER, rows)


# B. Kayıt, triyaj ve temas deneyleri

def registry_experiments(folder, rows):
    source = list(csv_rows(folder, "patients.csv"))
    ids = [row["patient_id"] for row in source]

    tree, rejected, typos = registry.build_registry(source)
    patients = list(tree.in_order())
    rows.append(("Registry", "Valid unique", len(ids), "", "patients", len(patients)))
    rows.append(("Registry", "Rejected", len(ids), "", "IDs", len(rejected)))
    rows.append(("Registry", "Anagram flags", len(ids), "", "flags", len(typos)))
    one_allergy = sum(registry.has_one_allergy(patient.allergy_mask) for patient in patients)
    rows.append(("Registry", "Single allergy", len(ids), "", "patients", one_allergy))
    rows.append(("Registry", "BST height", len(patients), "", "edges", tree.height()))
    if patients:
        _sorted_bst_experiment(patients[:5000], rows)
        _bst_lookup_experiment(tree, patients, rows)
    _duplicate_experiment(ids, rows)


def _bst_lookup_experiment(tree, patients, rows):
    step = max(1, len(patients) // 5000)
    targets = [patient.patient_id for patient in patients[::step]]

    def find_all(search):
        return [search(target) for target in targets]

    methods = (("Iterative", tree.search_iterative), ("Recursive", tree.search_recursive))
    for name, search in methods:
        seconds, found = measure(find_all, search)
        assert [patient.patient_id for patient in found] == targets
        rows.append(("BST lookup", name, len(targets), seconds, "average seconds per lookup",
                     seconds / len(targets)))


def _duplicate_experiment(ids, rows):
    # Önce iki yönteme de aynı örneği ver, sonra hash ile tüm dosyayı tara.
    small = ids[:5000]
    seconds, pairs = measure(registry.duplicate_pairs, small)
    rows.append(("Duplicates", "Every pair", len(small), seconds, "matching pairs", len(pairs)))
    seconds, found = measure(registry.duplicate_rows, small)
    rows.append(("Duplicates", "Chained hash", len(small), seconds, "extra rows", len(found)))
    assert {right for left, right in pairs} == set(found)
    if len(ids) > len(small):
        seconds, found = measure(registry.duplicate_rows, ids)
        rows.append(("Duplicates", "Chained hash", len(ids), seconds, "extra rows", len(found)))


def _sorted_bst_experiment(ordered, rows):
    # In-order çıktısından sıralı kimlikler seçildi. Son kayıt en derin düğümde.
    skewed = registry.PatientBST()
    for patient in ordered:
        skewed.insert_iterative(patient)
    last = ordered[-1].patient_id
    status = "completed"
    try:
        skewed.search_recursive(last)
    except RecursionError:
        # Uzun tek dal çağrı sınırını aşabilir. Aynı aramayı aşağıda döngüyle sınarız.
        status = "RecursionError"
    assert skewed.search_iterative(last).patient_id == last
    rows.append(("BST sorted insertion", "Iterative", len(ordered), "", "height in edges", skewed.height()))
    rows.append(("BST sorted insertion", "Recursive lookup", len(ordered), "", "status", status))


def kayit_analizini_goster(measurements=None):
    if measurements is None:
        # Sunumda tam veri deneyini tekrarlamadan kayıtlı ölçümleri gösteririz.
        measurements = csv_rows(PROJE, "olcum-diger.csv")
    print("\nKayıt deneyleri")
    for row in measurements:
        experiment = row["experiment"]
        algorithm, size, value = row["algorithm"], row["n"], row["value"]
        if experiment == "BST sorted insertion" and algorithm == "Iterative":
            print(f"(a) {size} sıralı kimlik → yükseklik {value} kenar. En derin kayıt döngüyle bulundu.")
        elif experiment == "BST sorted insertion":
            print(f"    Aynı kaydın özyinelemeli araması → {value}")
        elif experiment == "Duplicates":
            name = "Çift tarama" if algorithm == "Every pair" else "Zincirli hash"
            unit = "eşleşen çift" if algorithm == "Every pair" else "ek satır"
            seconds = float(row["median_seconds"])
            print(f"(b) {name}, n={size} → {value} {unit}, {seconds:.4f} saniye (medyan)")


def er_experiments(folder, rows):
    arrivals = list(triage.read_arrivals(folder))
    baseline = triage.simulate(arrivals)
    assert baseline == triage.simulate(arrivals, triage.TwoStackQueue)
    scenarios = (
        ("Circular / 2 doctors", baseline),
        ("Circular / 1 doctor", triage.simulate(arrivals, doctors=1)),
        ("Deque / 2 doctors", triage.simulate(arrivals, triage.CircularDeque, advanced=True)),
    )
    for name, simulation in scenarios:
        count, mean, maximum = triage.wait_stats(simulation["services"])[4]
        metrics = (
            ("level 5 served", count), ("level 5 mean wait", mean),
            ("level 5 max wait", maximum), ("diversions", len(simulation["diversions"])),
            ("departures", len(simulation["departures"])), ("promotions", len(simulation["promotions"])),
        )
        for metric, value in metrics:
            rows.append(("Triage", name, len(arrivals), "", metric, value))


def outbreak_experiments(folder, rows):
    contacts, patients, infected = outbreak.load_contacts(folder)
    sizes = [size for size in (1000, 2000, 4000) if size < len(contacts)]
    sizes.append(len(contacts))

    for size in sizes:
        sample = contacts[:size]
        measurements, best = outbreak.measure_unions(sample, len(patients))
        fastest, _, best_clusters = best
        best_summary = outbreak.exposure_summary(best_clusters, patients, infected)
        for name, seconds, clusters in measurements:
            assert outbreak.exposure_summary(clusters, patients, infected) == best_summary
            rows.append(("Union-find", name, size, seconds, "", ""))

    count, largest, tested = best_summary
    day_counts, first_day = outbreak.replay_month(contacts, len(patients), infected)
    assert day_counts[-1] == len(tested)
    metrics = (
        ("mapped patients", len(patients)), ("clusters", count), ("largest cluster", largest),
        ("testing list", len(tested)), ("first shared day", first_day),
    )
    for metric, value in metrics:
        rows.append(("Outbreak", fastest, len(contacts), "", metric, value))
    for day, count in enumerate(day_counts, start=1):
        rows.append(("Exposure by day", "WeightedQuickUnion", day, "", "testing list", count))


def exchange_experiments(folder, rows):
    card = lines(folder, "cardiology_visits.txt")
    neuro = lines(folder, "neurology_visits.txt")
    seconds, by_pointers = measure(exchange.intersection_two_pointers, card, neuro)
    rows.append(("Visit intersection", "Two pointers", len(card) + len(neuro), seconds,
                 "patients", len(by_pointers)))
    seconds, by_set = measure(exchange.intersection_set, card, neuro)
    assert by_pointers == by_set
    rows.append(("Visit intersection", "Set", len(card) + len(neuro), seconds,
                 "patients", len(by_set)))


def run_operations(folder, output):
    rows = []
    experiments = (registry_experiments, er_experiments, outbreak_experiments, exchange_experiments)
    for experiment in experiments:
        experiment(folder, rows)
        print("Ölçüm tamamlandı:", experiment.__name__, flush=True)
    write_rows(output, HEADER, rows)


def ozet_yaz(cikti, ozet):
    write_rows(f"{cikti}/ozet.csv", ("adim", "cikti", "deger"), ozet)
    for step, label, value in ozet:
        print(f"{step} {label}: {value}")
    measurements = list(csv_rows(PROJE, "olcum-lab.csv"))
    report_sections = (
        ("Patients by ID", "100.000 hasta kimliğini sıralama"),
        ("Lab by timestamp", "300.000 zaman damgasını sıralama"),
        ("Search", "Tam ölçekte 10.000 arama"),
    )
    for experiment, title in report_sections:
        print(f"\n{title} (medyan):")
        for row in measurements:
            if row["experiment"] == experiment:
                seconds = float(row["median_seconds"])
                comparisons = f' / {row["value"]} karşılaştırma' if experiment == "Search" else ""
                print(f'  {row["algorithm"]}: {seconds:.4f} saniye{comparisons}')


if __name__ == "__main__":
    terminali_hazirla()
    args = sys.argv[1:]
    if len(args) == 4 and args[0] == "lab":
        _, folder, seed, output = args
        run_lab(folder, output, int(seed))
    elif len(args) == 3 and args[0] == "diger":
        _, folder, output = args
        run_operations(folder, output)
    elif len(args) == 3 and args[0] == "kayit":
        _, folder, output = args
        rows = []
        registry_experiments(folder, rows)
        write_rows(output, HEADER, rows)
        kayit_analizini_goster(dict(zip(HEADER, row)) for row in rows)
    else:
        raise SystemExit(
            "Kullanım: python 9-olcumler.py lab VERI SEED CIKTI.csv\n"
            "          python 9-olcumler.py diger VERI CIKTI.csv\n"
            "          python 9-olcumler.py kayit VERI CIKTI.csv"
        )
