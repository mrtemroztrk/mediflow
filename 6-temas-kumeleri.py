"""6. Temasları birleştir, indeks vakaların kümelerini ve günlük sayıları bul."""

from time import perf_counter

from veri_io import adim_yukle, csv_rows, lines, write_rows

laboratuvar = adim_yukle("5-laboratuvar")


# Quick Find: her hastanın kümesinin numarasını doğrudan saklarız.

class QuickFind:
    def __init__(self, size):
        self.labels = list(range(size))

    def root(self, vertex):
        return self.labels[vertex]

    def connected(self, left, right):
        return self.labels[left] == self.labels[right]

    def union(self, left, right):
        old_label = self.labels[left]
        new_label = self.labels[right]
        if old_label == new_label:
            return False

        # İki kişiyi birleştirince eski kümedeki herkesin etiketi değişir.
        for vertex, label in enumerate(self.labels):
            if label == old_label:
                self.labels[vertex] = new_label
        return True


# Quick Union: her hasta ebeveynini tutar. Kökün ebeveyni kendisidir.

class QuickUnion:
    def __init__(self, size):
        self.parent = list(range(size))

    def root(self, vertex):
        while self.parent[vertex] != vertex:
            vertex = self.parent[vertex]
        return vertex

    def connected(self, left, right):
        return self.root(left) == self.root(right)

    def union(self, left, right):
        left_root = self.root(left)
        right_root = self.root(right)
        if left_root == right_root:
            return False
        self.parent[left_root] = right_root
        return True


# Ağırlıklı Quick Union: küçük ağacı büyük ağacın altına bağlarız.

class WeightedQuickUnion:
    def __init__(self, size):
        self.parent = list(range(size))
        self.size = [1] * size

    def root(self, vertex):
        while self.parent[vertex] != vertex:
            parent = self.parent[vertex]
            # Düğümü bir üstteki düğümün ebeveynine bağlayarak yolu kısaltırız.
            self.parent[vertex] = self.parent[parent]
            vertex = self.parent[vertex]
        return vertex

    def connected(self, left, right):
        return self.root(left) == self.root(right)

    def union(self, left, right):
        left_root = self.root(left)
        right_root = self.root(right)
        if left_root == right_root:
            return False

        if self.size[left_root] < self.size[right_root]:
            left_root, right_root = right_root, left_root
        self.parent[right_root] = left_root
        self.size[left_root] += self.size[right_root]
        return True


UNION_TYPES = (QuickFind, QuickUnion, WeightedQuickUnion)


def _patient_index(indices, patient_id):
    # 11 haneli kimlikleri 0, 1, 2... diye numaralayıp kısa diziler kullanırız.
    if patient_id not in indices:
        indices[patient_id] = len(indices)
    return indices[patient_id]


def load_contacts(folder):
    contacts = []
    indices = {}
    for row in csv_rows(folder, "contacts.csv"):
        left = _patient_index(indices, row["patient_a"])
        right = _patient_index(indices, row["patient_b"])
        day = int(row["day"])
        contacts.append((left, right, day))

    infected = []
    for patient_id in lines(folder, "infected.txt"):
        infected.append(_patient_index(indices, patient_id))
    # Kimlikler sözlüğe indeks sırasıyla eklendi.
    return contacts, list(indices), infected


def connect_all(contacts, size, union_type):
    clusters = union_type(size)
    for left, right, day in contacts:
        clusters.union(left, right)
    return clusters


def measure_unions(contacts, size):
    """Her yapıyı üç kez ölç. En düşük medyanı veren yapıyı da döndür."""
    measurements = []
    fastest = None
    for union_type in UNION_TYPES:
        times = []
        for _ in range(3):
            clusters = None
            start = perf_counter()
            clusters = connect_all(contacts, size, union_type)
            times.append(perf_counter() - start)
        median = laboratuvar.insertion_sort(times)[1]
        measurement = (union_type.__name__, median, clusters)
        measurements.append(measurement)
        if fastest is None or median < fastest[1]:
            fastest = measurement
    return measurements, fastest


def exposure_summary(clusters, patients, infected):
    counts = {}
    testing = []
    # Aynı köke ulaşanlar arada başka hastalar olsa bile birbirine bağlıdır.
    infected_roots = {clusters.root(vertex) for vertex in infected}
    for vertex, patient_id in enumerate(patients):
        root = clusters.root(vertex)
        counts[root] = counts.get(root, 0) + 1
        if root in infected_roots:
            testing.append(patient_id)

    ordered_list = laboratuvar.merge_sort(testing)
    return len(counts), max(counts.values(), default=0), ordered_list


def _contact_day(contact):
    return contact[2]


def replay_month(contacts, size, infected):
    # Günler 1–30 arasında. Her gün için tek sayaç yeterli.
    ordered = laboratuvar.counting_sort(contacts, key=_contact_day, minimum=1, maximum=30)
    clusters = WeightedQuickUnion(size)
    day_counts = []
    first_shared_day = None
    index = 0
    cases = set(infected)

    for day in range(1, 31):
        while index < len(ordered):
            left, right, contact_day = ordered[index]
            if contact_day != day:
                break
            clusters.union(left, right)
            index += 1

        # Set, birden çok vaka aynı köke çıkarsa kökü bir kez saklar.
        infected_roots = {clusters.root(vertex) for vertex in cases}
        if first_shared_day is None and len(infected_roots) < len(cases):
            first_shared_day = day

        count = 0
        for vertex in range(size):
            if clusters.root(vertex) in infected_roots:
                count += 1
        day_counts.append(count)
    return day_counts, first_shared_day


def write_exposure_plot(filename, day_counts):
    """CSV'deki gün sonu sayılarını basit bir çizgi grafiği olarak kaydet."""
    maximum = max(1, max(day_counts, default=0))
    points = []
    for day, count in enumerate(day_counts):
        x = 64 + day * 21
        y = 245 - count * 192 / maximum
        points.append(f"{x},{y:.1f}")

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 710 290" role="img"
         aria-label="Günlere göre test listesindeki kişi sayısı">
      <rect width="710" height="290" fill="white"/>
      <g font-family="sans-serif" font-size="13" fill="#242424">
        <text x="64" y="25" font-size="18">Test listesindeki kişi sayısı</text>
        <path d="M64 50 V245 H674" fill="none" stroke="#888"/>
        <path d="M64 53 H674" fill="none" stroke="#dedede"/>
        <text x="57" y="58" text-anchor="end">{maximum}</text>
        <text x="57" y="249" text-anchor="end">0</text>
        <text x="64" y="266">1</text>
        <text x="674" y="266" text-anchor="end">30. gün</text>
        <polyline points="{' '.join(points)}" fill="none" stroke="#292929" stroke-width="3"/>
      </g>
    </svg>"""
    with open(filename, "w", encoding="utf-8") as file:
        file.write(svg)


# Notebook örneği: bağlantı sayıları, test listesi ve günlük grafik.

def calistir(veri, cikti):
    contacts, patients, infected = load_contacts(veri)
    print("Üç temas yöntemi üçer kez ölçülüyor. Büyük veride bu adım biraz sürebilir.", flush=True)
    _, fastest = measure_unions(contacts, len(patients))
    method, seconds, clusters = fastest
    count, largest, testing = exposure_summary(clusters, patients, infected)
    per_day, first_day = replay_month(contacts, len(patients), infected)
    assert per_day[-1] == len(testing)

    print("Temas:", len(contacts), "| Eşlenen kişi:", len(patients), "| Küme:", count)
    print(f"En hızlı yöntem: {method} ({seconds * 1000:.2f} ms, üç ölçümün medyanı)")
    print("En büyük küme:", largest, "| Test listesindeki kişi:", len(testing))
    if first_day is None:
        print("Bu örnekte iki indeks vakanın aynı kümeye girdiği bir gün yok.")
    else:
        print("İki indeks vakanın ilk ortak günü:", first_day)

    write_rows(f"{cikti}/06-test-listesi.csv", ("hasta_kimligi",), [(person,) for person in testing])
    write_rows(f"{cikti}/06-gunluk-temas.csv", ("gun", "test_listesi"), enumerate(per_day, start=1))
    write_exposure_plot(f"{cikti}/06-gunluk-temas.svg", per_day)
    return len(testing)
