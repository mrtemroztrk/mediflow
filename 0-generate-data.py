#!/usr/bin/env python3
"""
MediFlow — synthetic hospital dataset generator
Algorithms Final Project

All data is SYNTHETIC. No real patients, IDs or people are represented.
Patient IDs follow the *format and checksum rules* of an 11-digit national ID
so that students can implement validation, but they are randomly generated.

Usage:
    python generate_data.py                 # default size (100,000 patients)
    python generate_data.py --patients 5000 # small set for development
    python generate_data.py --seed 42 --out data

Every team should use the seed given by the instructor so results are comparable.
"""
import argparse
import csv
import os
import random

FIRST = ["Ahmet", "Mehmet", "Ayse", "Fatma", "Mustafa", "Emine", "Ali", "Hatice", "Huseyin",
         "Zeynep", "Hasan", "Elif", "Ibrahim", "Merve", "Omer", "Esra", "Yusuf", "Selin",
         "Murat", "Deniz", "Emre", "Busra", "Burak", "Ceren", "Can", "Ece", "Kerem", "Irem",
         "Baran", "Defne", "Arda", "Nehir", "Efe", "Asli", "Kaan", "Sena", "Onur", "Gizem"]
LAST = ["Yilmaz", "Kaya", "Demir", "Sahin", "Celik", "Yildiz", "Yildirim", "Ozturk", "Aydin",
        "Ozdemir", "Arslan", "Dogan", "Kilic", "Aslan", "Cetin", "Kara", "Koc", "Kurt",
        "Ozkan", "Simsek", "Polat", "Korkmaz", "Erdogan", "Aksoy", "Tekin", "Bulut", "Gunes"]
BLOOD = ["A+", "A-", "B+", "B-", "AB+", "AB-", "0+", "0-"]
# bit index -> allergy (students store allergies as a bitmask)
ALLERGIES = ["penicillin", "latex", "sulfa", "aspirin", "ibuprofen", "iodine", "codeine", "peanut"]
COMPLAINTS = ["chest pain", "shortness of breath", "fracture", "high fever", "abdominal pain",
              "head trauma", "allergic reaction", "laceration", "dizziness", "burn"]
TESTS = ["GLU", "HGB", "WBC", "PLT", "CRP", "ALT", "CREA", "NA", "K", "TSH"]
DRUGS = [  # code, name, unit cost (TL), dosing interval (hours)
    ("D01", "Amoxicillin", 12.5, 8), ("D02", "Paracetamol", 2.0, 6), ("D03", "Ibuprofen", 3.5, 8),
    ("D04", "Metformin", 4.0, 12), ("D05", "Atorvastatin", 9.0, 24), ("D06", "Omeprazole", 6.5, 24),
    ("D07", "Lisinopril", 5.5, 24), ("D08", "Salbutamol", 18.0, 4), ("D09", "Heparin", 45.0, 12),
    ("D10", "Ceftriaxone", 60.0, 12), ("D11", "Insulin", 80.0, 6), ("D12", "Morphine", 35.0, 4),
    ("D13", "Furosemide", 3.0, 12), ("D14", "Prednisone", 4.5, 24), ("D15", "Warfarin", 7.0, 24),
    ("D16", "Clopidogrel", 11.0, 24), ("D17", "Levothyroxine", 5.0, 24), ("D18", "Ondansetron", 14.0, 8),
    ("D19", "Tramadol", 9.5, 6), ("D20", "Vancomycin", 120.0, 12)]
BUILDINGS = ["Main Hospital", "Emergency", "Oncology", "Cardiology", "Pediatrics", "Maternity",
             "Radiology", "Central Lab", "Pharmacy", "Blood Bank", "ICU", "Surgery Block",
             "Neurology", "Rehabilitation", "Outpatient Clinic", "Data Center", "Research Institute",
             "Medical School", "Nursing School", "Dormitory A", "Dormitory B", "Library",
             "Cafeteria", "Power Plant"]
DEPARTMENTS = ["Cardiology", "Neurology", "Oncology", "Pediatrics", "Orthopedics",
               "Emergency", "Radiology", "Internal Medicine"]


def make_id(rng, valid=True):
    """11-digit ID with the two checksum digits (d10, d11). If valid=False, corrupt d11."""
    d = [rng.randint(1, 9)] + [rng.randint(0, 9) for _ in range(8)]
    odd = d[0] + d[2] + d[4] + d[6] + d[8]
    even = d[1] + d[3] + d[5] + d[7]
    d10 = (odd * 7 - even) % 10
    d11 = (sum(d) + d10) % 10
    if not valid:
        d11 = (d11 + rng.randint(1, 9)) % 10
    return "".join(map(str, d + [d10, d11]))


def transpose_typo(rng, name):
    """Swap two adjacent letters -> an anagram of the original (common data-entry error)."""
    if len(name) < 3:
        return name
    i = rng.randint(1, len(name) - 2)
    s = list(name)
    s[i], s[i + 1] = s[i + 1], s[i]
    return "".join(s)


def w(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        cw = csv.writer(f)
        cw.writerow(header)
        cw.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--patients", type=int, default=100_000)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--out", default="data")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    os.makedirs(a.out, exist_ok=True)
    N = a.patients

    # ---------- patients.csv (unsorted, ~1% duplicate registrations, ~0.5% invalid IDs)
    seen, patients = set(), []
    while len(patients) < N:
        pid = make_id(rng)
        if pid in seen:
            continue
        seen.add(pid)
        mask = 0
        for b in range(len(ALLERGIES)):
            if rng.random() < 0.06:
                mask |= (1 << b)
        patients.append([pid, rng.choice(FIRST), rng.choice(LAST), rng.randint(1935, 2025),
                         rng.choice(BLOOD), mask])
    rows = [p[:] for p in patients]
    for _ in range(N // 100):                       # duplicates: same ID, name typo
        p = rng.choice(patients)[:]
        p[1] = transpose_typo(rng, p[1]) if rng.random() < 0.5 else p[1]
        rows.append(p)
    for _ in range(N // 200):                       # invalid IDs (bad checksum)
        p = rng.choice(patients)[:]
        p[0] = make_id(rng, valid=False)
        rows.append(p)
    rng.shuffle(rows)
    w(f"{a.out}/patients.csv",
      ["patient_id", "first_name", "last_name", "birth_year", "blood_type", "allergy_mask"], rows)
    ids = [p[0] for p in patients]

    # ---------- lab_results.csv : NEARLY sorted by timestamp (~2% late arrivals)
    M = N * 3
    labs, t = [], 0
    for r in range(M):
        t += rng.randint(1, 20)                     # seconds since start of month
        labs.append([f"L{r:07d}", rng.choice(ids), rng.choice(TESTS),
                     round(rng.random(), 6), t])    # value normalised to [0,1)
    for _ in range(M // 50):                        # late-arriving results
        i = rng.randrange(M)
        j = min(M - 1, i + rng.randint(1, 30))
        labs[i], labs[j] = labs[j], labs[i]
    w(f"{a.out}/lab_results.csv",
      ["result_id", "patient_id", "test_code", "norm_value", "timestamp_s"], labs)

    # ---------- er_arrivals.csv : one day of ER traffic, time order
    er, minute = [], 0
    for _ in range(600):
        minute += rng.choice([0, 1, 1, 2, 3, 5])
        lvl = rng.choices([1, 2, 3, 4, 5], weights=[3, 10, 35, 35, 17])[0]
        er.append([minute, rng.choice(ids), lvl, rng.choice(COMPLAINTS),
                   rng.choices(["stay", "left"], weights=[92, 8])[0]])
    w(f"{a.out}/er_arrivals.csv",
      ["arrival_minute", "patient_id", "triage_level", "complaint", "outcome"], er)

    # ---------- contacts.csv : exposure pairs for outbreak clustering (union-find)
    ward_pool = ids[: max(2000, N // 5)]
    contacts = []
    for _ in range(len(ward_pool) * 2 // 3):
        x, y = rng.sample(ward_pool, 2)
        contacts.append([x, y, rng.randint(1, 30), rng.choice(DEPARTMENTS)])
    w(f"{a.out}/contacts.csv", ["patient_a", "patient_b", "day", "location"], contacts)
    with open(f"{a.out}/infected.txt", "w") as f:           # index cases
        f.write("\n".join(rng.sample(ward_pool, 5)) + "\n")

    # ---------- campus_links.csv : candidate cable routes between buildings (connected)
    B = len(BUILDINGS)
    edges, have = [], set()
    order = BUILDINGS[:]
    rng.shuffle(order)
    for i in range(1, B):                            # random spanning skeleton => connected
        u, v = order[i], order[rng.randrange(i)]
        have.add(frozenset((u, v)))
        edges.append([u, v, rng.randint(40, 900)])
    while len(edges) < 70:
        u, v = rng.sample(BUILDINGS, 2)
        if frozenset((u, v)) in have:
            continue
        have.add(frozenset((u, v)))
        edges.append([u, v, rng.randint(40, 900)])
    rng.shuffle(edges)
    w(f"{a.out}/campus_links.csv", ["building_a", "building_b", "cost_k_tl"], edges)

    # ---------- org_chart.csv : general tree (hospital -> departments -> units -> staff)
    org, nid = [["0", "Chief Medical Officer", "", "CMO"]], 1
    for dep in DEPARTMENTS:
        dep_id = str(nid); nid += 1
        org.append([dep_id, f"Head of {dep}", "0", "Department Head"])
        for u in range(rng.randint(2, 4)):
            unit_id = str(nid); nid += 1
            org.append([unit_id, f"{dep} Unit {u + 1} Lead", dep_id, "Unit Lead"])
            for _ in range(rng.randint(2, 6)):
                role = rng.choice(["Doctor", "Nurse", "Resident", "Technician"])
                org.append([str(nid), f"{rng.choice(FIRST)} {rng.choice(LAST)}", unit_id, role])
                nid += 1
    w(f"{a.out}/org_chart.csv", ["node_id", "name", "parent_id", "role"], org)

    # ---------- referrals.csv : referral chains; some loop back (cycle)
    ref = []
    for c in range(40):
        length = rng.randint(3, 9)
        docs = [f"DR{n}" for n in rng.sample(range(100, 1000), length)]  # unique per chain
        loop_to = rng.randrange(length) if rng.random() < 0.3 else -1
        for i in range(length):
            nxt = docs[i + 1] if i + 1 < length else (docs[loop_to] if loop_to >= 0 else "")
            ref.append([f"C{c:02d}", i, docs[i], nxt])
    w(f"{a.out}/referrals.csv", ["chain_id", "step", "doctor", "refers_to"], ref)

    # ---------- dose_formulas.txt : infix formulas, some with unbalanced parentheses
    good = ["weight * 15 / 3", "(weight * 10) / (2 + 2)", "(age + 1) * 2 + weight / 10",
            "weight * (20 - age / 2)", "((weight * 0.5) + 2) * 3", "height * height / 10000",
            "weight / (height * height / 10000)", "(weight - 5) * 4 / (age + 3)"]
    bad = ["(weight * 15 / 3", "weight * 10) / 2", "((age + 1) * 2", "(weight * (20 - age) / 2"]
    with open(f"{a.out}/dose_formulas.txt", "w") as f:
        for fm in rng.sample(good + bad, len(good + bad)):
            f.write(fm + "\n")

    # ---------- dna_samples.txt : sequences with embedded restriction sites
    sites = ["GAATTC", "GGATCC", "AAGCTT", "GCGGCCGC", "CTGCAG"]
    with open(f"{a.out}/dna_samples.txt", "w") as f:
        for s in range(20):
            seq = [rng.choice("ACGT") for _ in range(rng.randint(200, 400))]
            for _ in range(rng.randint(0, 3)):
                site = rng.choice(sites)
                p = rng.randrange(len(seq) - len(site))
                seq[p:p + len(site)] = list(site)
            f.write(f">sample_{s:02d}\n{''.join(seq)}\n")

    # ---------- drugs.csv + prescriptions.csv (sparse patient x drug matrix)
    w(f"{a.out}/drugs.csv", ["drug_code", "name", "unit_cost_tl", "interval_hours"], DRUGS)
    presc = []
    for pid in rng.sample(ids, min(len(ids), 3000)):
        for code in rng.sample([d[0] for d in DRUGS], rng.randint(1, 3)):
            presc.append([pid, code, rng.randint(1, 4)])
    w(f"{a.out}/prescriptions.csv", ["patient_id", "drug_code", "doses_per_day"], presc)

    # ---------- department lists: two sorted visit lists + a day schedule with no-shows
    card = sorted(rng.sample(ids, min(len(ids), 4000)))
    neuro = sorted(rng.sample(ids, min(len(ids), 4000)))
    with open(f"{a.out}/cardiology_visits.txt", "w") as f:
        f.write("\n".join(card) + "\n")
    with open(f"{a.out}/neurology_visits.txt", "w") as f:
        f.write("\n".join(neuro) + "\n")
    with open(f"{a.out}/clinic_schedule.txt", "w") as f:   # 0 = no-show slot
        f.write(" ".join(rng.choice(ids) if rng.random() > 0.2 else "0" for _ in range(40)) + "\n")

    # ---------- bed_notes.txt : free-text bed notes (extract last digit / bed number)
    wards = ["A", "B", "C", "ICU"]
    with open(f"{a.out}/bed_notes.txt", "w") as f:
        for _ in range(50):
            f.write(f"Ward {rng.choice(wards)} room {rng.randint(100, 499)} bed {rng.randint(1, 8)}"
                    f"{rng.choice(['', ' - isolation', ' (window side)', ' needs cleaning'])}\n")

    print(f"Generated MediFlow data in '{a.out}/' with seed={a.seed}:")
    for fn in sorted(os.listdir(a.out)):
        print(f"  {fn:24s} {os.path.getsize(os.path.join(a.out, fn)) / 1024:9.1f} KB")


if __name__ == "__main__":
    main()
