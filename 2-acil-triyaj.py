"""2. Geliş sırasıyla acile gelen hastaların bekleme ve hizmet sırasını hesapla.

Girdi er_arrivals.csv. Olaylar zaman sırasıyla okunur. Öncelik 1 en acildir.
Çıktı görüşme, ayrılma, terfi ve dolu kuyruk nedeniyle yönlendirme kayıtlarıdır.
"""

from veri_io import csv_rows, write_rows


class CircularQueue:
    def __init__(self, capacity):
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self.slots = [None] * capacity
        self.front = 0
        self.rear = 0  # Bir sonraki eklemenin yazacağı konum.
        # front ve rear hem boşken hem doluyken eşit olabilir. Ayrımı size yapar.
        self.size = 0

    def __len__(self):
        return self.size

    def append(self, item):
        if self.size == len(self.slots):
            return False
        self.slots[self.rear] = item
        # Son yuvadan sonraki indeks tekrar 0 olur.
        self.rear = (self.rear + 1) % len(self.slots)
        self.size += 1
        return True

    def popleft(self):
        if self.size == 0:
            raise IndexError("empty queue")
        item = self.slots[self.front]
        self.slots[self.front] = None
        self.front = (self.front + 1) % len(self.slots)
        self.size -= 1
        return item


class CircularDeque(CircularQueue):
    # Dairesel kuyruğa baştan ekleme ve sondan çıkarma ekler.

    def appendleft(self, item):
        if self.size == len(self.slots):
            return False
        self.front = (self.front - 1) % len(self.slots)
        self.slots[self.front] = item
        self.size += 1
        return True

    def pop(self):
        if self.size == 0:
            raise IndexError("empty deque")
        # rear bir sonraki ekleme yeridir. Son hastaya ulaşmak için bir geri gideriz.
        self.rear = (self.rear - 1) % len(self.slots)
        item = self.slots[self.rear]
        self.slots[self.rear] = None
        self.size -= 1
        return item


class TwoStackQueue:
    def __init__(self, capacity):
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self.incoming = []
        self.outgoing = []

    def __len__(self):
        return len(self.incoming) + len(self.outgoing)

    def append(self, item):
        if len(self) == self.capacity:
            return False
        self.incoming.append(item)
        return True

    def popleft(self):
        if not self.outgoing:
            # Yığını ters aktarınca en eski geliş, çıkış yığınının tepesine gelir.
            while self.incoming:
                self.outgoing.append(self.incoming.pop())
        if not self.outgoing:
            raise IndexError("empty queue")
        return self.outgoing.pop()


def read_arrivals(folder):
    for row in csv_rows(folder, "er_arrivals.csv"):
        row["arrival_minute"] = int(row["arrival_minute"])
        row["triage_level"] = int(row["triage_level"])
        yield row


def simulate(arrivals, queue_type=CircularQueue, *, doctors=2, advanced=False):
    """Her dakika önce gelişleri, sonra terfiyi ve doktor atamalarını işle."""
    if doctors < 1:
        raise ValueError("at least one doctor is required")
    if advanced and not issubclass(queue_type, CircularDeque):
        raise ValueError("advanced triage requires a deque")
    previous_minute = 0
    for row in arrivals:
        minute = row["arrival_minute"]
        if minute < previous_minute:
            raise ValueError("Geliş dakikaları 0 veya daha büyük olmalı ve zaman sırasıyla verilmeli.")
        if not 1 <= row["triage_level"] <= 5:
            raise ValueError("Triyaj seviyesi 1 ile 5 arasında olmalı.")
        previous_minute = minute

    queues = [queue_type(40) for _ in range(5)]
    busy_until = [0] * doctors
    services = []
    diversions = []
    departures = []
    promotions = []
    arrival_index = 0
    minute = 0

    end_of_day = 24 * 60
    if arrivals:
        end_of_day = max(end_of_day, arrivals[-1]["arrival_minute"] + 1)

    # Gün bitse bile bekleyen hastalar kalmışsa devam et.
    while minute < end_of_day or any(queues):
        # 1. Bu dakikadaki gelişleri kendi seviyelerinin kuyruğuna al.
        while arrival_index < len(arrivals):
            row = arrivals[arrival_index]
            if row["arrival_minute"] != minute:
                break
            arrival_index += 1
            level = row["triage_level"]
            # Seviyeler 1'den, liste indeksleri 0'dan başlar.
            queue = queues[level - 1]
            people_ahead = len(queue)
            event = (minute, arrival_index, row["patient_id"], level)
            # Kuyruk doluysa kayıt alınamadığı için önce yönlendirme uygulanır.
            if not queue.append(event):
                diversions.append(event)
            elif advanced and row["outcome"] == "left" and people_ahead > 10:
                departures.append(queue.pop())

        # 2. Dakika 300'de, seviye 3'ün başındaki hastayı yükselt.
        if advanced and minute == 300 and queues[2]:
            event = queues[2].popleft()
            arrival, event_id, patient_id, level = event
            if queues[1].appendleft(event):
                promotions.append((minute, event_id, patient_id, level, 2))
            else:
                # Üst kuyruk doluysa hasta eski sırasına döner.
                queues[2].appendleft(event)

        # 3. Boş doktor, en acil dolu kuyruğun başından hastayı alır.
        for doctor in range(doctors):
            if busy_until[doctor] > minute:
                continue
            for level, queue in enumerate(queues, start=1):
                if not queue:
                    continue
                arrival, event_id, patient_id, original_level = queue.popleft()
                wait = minute - arrival
                service = (minute, doctor + 1, event_id, patient_id, original_level, level, wait)
                services.append(service)
                busy_until[doctor] = minute + 6
                # Bu doktor aynı dakikada ikinci hastayı alamaz.
                break
        minute += 1

    return {
        "services": services, "diversions": diversions, "departures": departures,
        "promotions": promotions,
    }


def wait_stats(services):
    """Ortalama ve en uzun beklemeyi görüşme anındaki seviyeye göre bul."""
    waits_by_level = [[], [], [], [], []]
    for service in services:
        level, wait = service[5], service[6]
        waits_by_level[level - 1].append(wait)

    stats = []
    for waits in waits_by_level:
        if waits:
            stats.append((len(waits), sum(waits) / len(waits), max(waits)))
        else:
            stats.append((0, None, None))
    return stats


def nurse_rounds():
    rounds = []
    for hour in range(1, 25):
        # 15 hem 3'e hem 5'e bölünür. Ortak turu önce sınamazsak ilk koşul onu yakalar.
        if hour % 15 == 0:
            label = "FULL ROUND"
        elif hour % 3 == 0:
            label = "VITALS"
        elif hour % 5 == 0:
            label = "MEDS"
        else:
            label = hour
        rounds.append(label)
    return rounds


# Notebook örneği: aynı gelişlerle kuyrukları ve doktor sayılarını karşılaştır.

def calistir(veri, cikti):
    arrivals = list(read_arrivals(veri))
    baseline = simulate(arrivals)
    one_doctor = simulate(arrivals, doctors=1)
    advanced = simulate(arrivals, CircularDeque, advanced=True)

    from_two_stacks = simulate(arrivals, TwoStackQueue)
    assert baseline == from_two_stacks
    print("Dairesel kuyruk ve iki yığın aynı hizmet sırasını verdi.")

    scenarios = (("2 doktor", baseline), ("1 doktor", one_doctor), ("2 doktor + deque", advanced))
    for label, result in scenarios:
        count, average, longest = wait_stats(result["services"])[4]
        if average is None:
            print(label, "| seviye 5 görüşmesi yok")
        else:
            print(f"{label} | seviye 5: {count} görüşme, ort. {average:.2f} dk, en uzun {longest} dk")
        print("  Yönlendirme:", len(result["diversions"]), "| Ayrılma:", len(result["departures"]))

    print("Deque ile görüşme:", len(advanced["services"]))
    print("Dakika 300 terfileri:", advanced["promotions"])
    print("Seviye başına (görüşme, ortalama dakika, en uzun dakika):")
    for level, stats in enumerate(wait_stats(advanced["services"]), start=1):
        count, average, longest = stats
        if average is not None:
            average = round(average, 2)
        print(level, (count, average, longest))
    print("Hemşire turları (1–24):", nurse_rounds())

    write_rows(f"{cikti}/02-acil-gorusmeleri.csv",
               ("dakika", "doktor", "gelis_no", "hasta_kimligi", "ilk_seviye", "hizmet_seviyesi", "bekleme"),
               advanced["services"])
    write_rows(f"{cikti}/02-acil-yonlendirmeleri.csv",
               ("dakika", "gelis_no", "hasta_kimligi", "seviye"), advanced["diversions"])
    return len(advanced["services"])
