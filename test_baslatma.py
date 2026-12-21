"""Projeyi ilk kez indiren birinin menüyü çalıştırmasını dene."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from calistir import HASTA_SAYISI
from veri_io import PROJE, csv_rows, lines, write_rows


class BaslatmaTestleri(unittest.TestCase):
    def setUp(self):
        # Gerçek veri ve çıktılara dokunmadan boş bir proje klasörü hazırla.
        gecici = tempfile.TemporaryDirectory()
        self.addCleanup(gecici.cleanup)
        self.klasor = Path(gecici.name) / "Örnek proje"
        self.klasor.mkdir()

    def menuyu_ac(self, secimler):
        for dosya in PROJE.glob("*.py"):
            shutil.copyfile(dosya, self.klasor / dosya.name)

        # Programı başka klasörden, ek paketsiz ve sınırlı bir karakter ayarıyla aç.
        sonuc = subprocess.run(
            [sys.executable, "-S", str(self.klasor / "calistir.py")],
            cwd=self.klasor.parent,
            env=dict(os.environ, PYTHONIOENCODING="cp1252"),
            input=secimler, capture_output=True, encoding="utf-8", timeout=300,
        )
        self.assertEqual(sonuc.returncode, 0, sonuc.stderr)
        return sonuc.stdout

    def test_ilk_acilista_tum_moduller(self):
        ekran = self.menuyu_ac("T\n0\n")
        self.assertIn(f"Geçerli benzersiz hasta: {HASTA_SAYISI}", ekran)
        self.assertNotIn("İşlem tamamlanamadı", ekran)
        self.assertNotIn("Gerekli dosya bulunamadı", ekran)
        self.assertEqual(len(list((self.klasor / "veri").iterdir())), 16)
        for adim in range(1, 9):
            dosyalar = (self.klasor / "cikti").glob(f"{adim:02}-*.csv")
            self.assertTrue(any(dosyalar), f"{adim}. adım çıktı üretmedi.")

    def test_eksik_verinin_uzerine_yazilmaz(self):
        veri = self.klasor / "veri"
        veri.mkdir()
        eski_dosya = veri / "infected.txt"
        eski_dosya.write_text("Örnek", encoding="utf-8")
        ekran = self.menuyu_ac("1\n0\n")
        self.assertIn("patients.csv", ekran)
        self.assertEqual(eski_dosya.read_text(encoding="utf-8"), "Örnek")

    def test_utf8_ve_windows_satir_sonlari(self):
        dosya = self.klasor / "liste.csv"
        dosya.write_bytes("ad\r\nÇağla\r\n".encode("utf-8-sig"))
        self.assertEqual(list(csv_rows(self.klasor, dosya.name)), [{"ad": "Çağla"}])
        self.assertEqual(lines(self.klasor, dosya.name), ["ad", "Çağla"])
        cikti = self.klasor / "yeni" / "alt klasör" / "sonuç.csv"
        write_rows(cikti, ["ad"], [["Çağla"]])
        self.assertEqual(cikti.read_bytes(), "ad\r\nÇağla\r\n".encode("utf-8"))
