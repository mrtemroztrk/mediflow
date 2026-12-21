"""Terminal menüsü. Kullanım: python calistir.py [veri] [çıktı] [seed]"""

import subprocess
import sys
from pathlib import Path

from veri_io import PROJE, adim_yukle, terminali_hazirla

HASTA_SAYISI = 100_000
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


def veri_uret(veri, hasta_sayisi, seed):
    """Terminal ve sunum, hocanın verdiği dosyayı aynı şekilde çalıştırır."""
    print(f"{hasta_sayisi} hasta için veri hazırlanıyor…", flush=True)
    # Aynı Python'u kullanırız. Klasör adında boşluk olsa da her seçenek tek parça kalır.
    komut = [
        sys.executable, "-E", "-X", "utf8", str(PROJE / "0-generate-data.py"),
        "--patients", str(hasta_sayisi), "--seed", str(seed), "--out", str(veri),
    ]
    # Üreticinin dosya listesi Jupyter hücresinde de görünsün.
    print(subprocess.check_output(komut, encoding="utf-8"), end="")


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
                # 1. adımın kurduğu ağacı 3 ve 8 tekrar kullanır.
                tree = None
                for numara in range(1, len(ADIMLAR) + 1):
                    tree = adimi_calistir(numara, veri, cikti, seed, tree, soru_sor=False)
            elif secim in "12345678" and len(secim) == 1:
                adimi_calistir(int(secim), veri, cikti, seed)
            else:
                print("1–8, T veya 0 seçin.")
        except EOFError:
            return
        except FileNotFoundError as error:
            print("Gerekli dosya bulunamadı:", error.filename)
            print("Mevcut veriler korundu. Yeni veri için sunumun 0. adımını çalıştırabilirsiniz.")
        except (OSError, ValueError, KeyError) as error:
            print("İşlem tamamlanamadı.", error)


def baslat():
    terminali_hazirla()
    args = sys.argv[1:]
    veri = Path(args[0]) if args else PROJE / "veri"
    cikti = Path(args[1]) if len(args) > 1 else PROJE / "cikti"
    seed = int(args[2]) if len(args) > 2 else 2026

    # İndirdiğimiz projede ham dosyalar yoktur. Var olan verileri ise yenilemeyiz.
    if not any(veri.glob("*.csv")) and not any(veri.glob("*.txt")):
        veri_uret(veri, HASTA_SAYISI, seed)
    menu(veri, cikti, seed)


if __name__ == "__main__":
    try:
        baslat()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Başlatılamadı. Klasörleri ve seed değerini kontrol edin. {error}")
