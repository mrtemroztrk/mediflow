"""4. Laboratuvar ziyaretlerinden zaman sıralı bir hasta geçmişi kur.

Girdi lab_results.csv ve referrals.csv. Geç gelen sonuç zamanına göre
listeye bağlanır. Ayrı sevk zincirlerinde döngünün giriş doktoru bulunur.
"""

from veri_io import csv_rows, write_rows


class VisitNode:
    def __init__(self, result):
        self.result = result
        self.previous = None
        self.next = None


class Timeline:
    def __init__(self):
        self.head = None
        self.tail = None
        self.newest_first = False

    def __iter__(self):
        node = self.head
        while node is not None:
            yield node.result
            node = node.next

    def append(self, result):
        """Zaman sırası doğruysa son düğüme doğrudan ekle."""
        node = VisitNode(result)
        node.previous = self.tail
        if self.tail is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node
        return node

    def insert_in_order(self, result):
        # Çoğu kayıt zamanında gelir. Bu yüzden aramaya listenin sonundan başla.
        previous = self.tail
        time = result["timestamp_s"]
        while previous is not None:
            previous_time = previous.result["timestamp_s"]
            if self.newest_first and previous_time >= time:
                break
            if not self.newest_first and previous_time <= time:
                break
            previous = previous.previous

        if previous is self.tail:
            return self.append(result)

        node = VisitNode(result)
        node.previous = previous
        if previous is None:
            node.next = self.head
            self.head = node
        else:
            # A ile B arasına eklerken önce B'yi sakla, sonra A'yı yeni düğüme bağla.
            node.next = previous.next
            previous.next = node
        node.next.previous = node
        return node

    def search_by_date(self, timestamp):
        return [result for result in self if result["timestamp_s"] == timestamp]

    def remove(self, result_id):
        node = self.head
        while node is not None and node.result["result_id"] != result_id:
            node = node.next
        if node is None:
            return None
        # Silinen kaydın iki komşusunu birbirine bağla. Uçlarda head veya tail değişir.
        if node.previous is None:
            self.head = node.next
        else:
            node.previous.next = node.next
        if node.next is None:
            self.tail = node.previous
        else:
            node.next.previous = node.previous
        node.next = node.previous = None
        return node.result

    def reverse(self):
        node = self.head
        while node is not None:
            # Yönleri değiştirince ilerleyebilmek için eski sonraki düğümü sakla.
            old_next = node.next
            node.next = node.previous
            node.previous = old_next
            node = old_next
        self.head, self.tail = self.tail, self.head
        self.newest_first = not self.newest_first


def build_timeline(folder, patient_id):
    """CSV'yi geliş sırasıyla oku ve seçilen hastanın kayıtlarını yerleştir."""
    timeline = Timeline()
    for row in csv_rows(folder, "lab_results.csv"):
        if row["patient_id"] == patient_id:
            row["timestamp_s"] = int(row["timestamp_s"])
            row["norm_value"] = float(row["norm_value"])
            timeline.insert_in_order(row)
    return timeline


class ReferralNode:
    def __init__(self, doctor):
        self.doctor = doctor
        self.next = None


def referral_heads(folder):
    chains = {}
    for row in csv_rows(folder, "referrals.csv"):
        chains.setdefault(row["chain_id"], []).append(row)
    heads = {}
    for chain_id, rows in chains.items():
        nodes = {row["doctor"]: ReferralNode(row["doctor"]) for row in rows}
        for row in rows:
            target = row["refers_to"]
            nodes[row["doctor"]].next = nodes[target] if target else None
        first = min(rows, key=lambda row: int(row["step"]))
        heads[chain_id] = nodes[first["doctor"]]
    return heads


def loop_entry(head):
    slow = head
    fast = head
    # Döngü varsa hızlı işaretçi her turda bir adım fark kapatıp yavaşa yetişir.
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            # Bir işaretçiyi başa al. İkisi birer adımla girişte buluşur.
            entry = head
            while entry is not slow:
                entry = entry.next
                slow = slow.next
            return entry
    return None



# Notebook örneği: bir hastanın geçmişine geç kayıt ekle, sonra listeyi ters çevir.

def _visit_order(visits):
    labels = []
    for row in visits:
        labels.append(f'{row["result_id"]} ({row["timestamp_s"]})')
    return " → ".join(labels)


def calistir(veri, cikti, patient_id=None):
    if patient_id is None:
        first = next(csv_rows(veri, "lab_results.csv"), None)
        if first is not None:
            patient_id = first["patient_id"]

    if patient_id is not None:
        visits = build_timeline(veri, patient_id)
        print("Seçilen hasta:", patient_id)
        if visits.head is None:
            print("Bu hastanın laboratuvar kaydı yok.")
        else:
            print("İlk geçmiş:", _visit_order(visits))
            earlier = visits.head.result["timestamp_s"] - 1
            visits.insert_in_order({"result_id": "DEMO-GEC", "timestamp_s": earlier})
            print("Geç kayıt eklendi:", _visit_order(visits))
            print("Bu saniyedeki kayıt:", visits.search_by_date(earlier)[0]["result_id"])
            visits.reverse()
            print("Yeni tarihten eskiye:", _visit_order(visits))
            visits.remove("DEMO-GEC")
            print("Deneme kaydı silindi:", _visit_order(visits))

    loops = []
    for chain, head in referral_heads(veri).items():
        entry = loop_entry(head)
        if entry is not None:
            loops.append((chain, entry.doctor))
    print("Döngülü sevk sayısı:", len(loops))
    for chain, doctor in loops:
        print(chain, "→", doctor)
    write_rows(f"{cikti}/04-sevk-donguleri.csv", ("zincir", "giris_doktoru"), loops)
    return len(loops)
