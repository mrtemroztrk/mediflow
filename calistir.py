"""Terminal menüsü. Kullanım: python calistir.py [veri] [çıktı] [seed]"""

from sys import argv

from veri_io import adim_yukle

ADIMLAR = (
    ("1-hasta-kayitlari", "Hasta kayıtları"),
    ("2-acil-triyaj", "Acil triyaj"),
    ("3-klinik-araclar", "Klinik araçlar"),
    ("4-hasta-gecmisi", "Hasta geçmişi"),
    ("5-laboratuvar", "Laboratuvar"),
    ("6-temas-kumeleri", "Temas kümeleri"),
    ("7-kampus-ve-organizasyon", "Kampüs ve organizasyon"),
    ("8-eczane-ve-veri", "Eczane ve veri"),
)
VARSAYILAN_DEGERLER = {"weight": 60, "age": 12, "height": 150}


def adimi_calistir(numara, veri, cikti, seed, tree=None, soru_sor=True):
    dosya, baslik = ADIMLAR[numara - 1]
    print(f"\n{numara}. {baslik}")
    adim = adim_yukle(dosya)

    if numara == 1:
        tree, _, _ = adim.calistir(veri, cikti)
    elif numara in (3, 8):
        # Tek bir modül seçildiyse hasta ağacını kayıtlardan yeniden kur.
        if tree is None:
            tree, _, _ = adim_yukle("1-hasta-kayitlari").load_registry(veri)
        if numara == 3:
            values = VARSAYILAN_DEGERLER.copy()
            if soru_sor:
                for key, label in (("weight", "Kilo"), ("age", "Yaş"), ("height", "Boy")):
                    text = input(f"{label} [{values[key]}] > ").strip()
                    if text:
                        values[key] = float(text.replace(",", "."))
            adim.calistir(veri, cikti, tree, seed, values)
        else:
            adim.calistir(veri, cikti, tree, seed)
    elif numara == 4:
        patient_id = input("Hasta kimliği [ilk laboratuvar kaydı] > ").strip() if soru_sor else ""
        adim.calistir(veri, cikti, patient_id or None)
    elif numara == 7:
        manager_id = input("Yönetici kimliği [ağaç kökü] > ").strip() if soru_sor else ""
        adim.calistir(veri, cikti, manager_id or None, ayrintili=True)
    else:
        adim.calistir(veri, cikti)
    return tree


def menu(veri, cikti, seed):
    print(f"Kaynak klasörü {veri} | Çıktı klasörü {cikti}")
    while True:
        for numara, (_, baslik) in enumerate(ADIMLAR, start=1):
            print(f"{numara}. {baslik}")
        print("T. Tüm adımlar    0. Çıkış")
        try:
            secim = input("Seçim > ").strip().lower()
            if secim == "0":
                return
            if secim == "t":
                tree = None
                for numara in range(1, len(ADIMLAR) + 1):
                    tree = adimi_calistir(numara, veri, cikti, seed, tree, soru_sor=False)
            elif secim in "12345678" and len(secim) == 1:
                adimi_calistir(int(secim), veri, cikti, seed)
            else:
                print("1–8, T veya 0 seçin.")
        except EOFError:
            return
        except (OSError, ValueError, KeyError) as error:
            print("İşlem tamamlanamadı.", error)


if __name__ == "__main__":
    veri = argv[1] if len(argv) > 1 else "veri"
    cikti = argv[2] if len(argv) > 2 else veri
    seed = int(argv[3]) if len(argv) > 3 else 2026
    menu(veri, cikti, seed)
