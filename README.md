# MediFlow

[Sunum.ipynb](Sunum.ipynb) dosyasını bu klasörden açıp **Run All** seçin. İlk hücre, hocanın verdiği hazır veri üreticisini çalıştırır. Sonraki hücrelerin her biri bir modülü çağırır. Çıktının hemen altında **Ne anladık?** açıklaması ve açılabilir **Olası soru ve cevaplar** bölümü bulunur.

Algoritmayı incelemek için ilgili numaralı dosyada belirtilen fonksiyonu açın. Dosyanın sonundaki `calistir()` fonksiyonu veriyi okur, algoritmayı çağırır ve çıktıyı gösterir.

İlk hücre 2.000 hasta ve seed 2026 ile çalışır. Tam veri için `hasta_sayisi = 100_000` yapın. Takım seed'i verildiyse aynı hücrede `seed` değerini değiştirin.

## Dosya sırası

| Dosya | Bu adımda veri neye dönüşür? |
|---|---|
| [0-generate-data.py](0-generate-data.py) | Hocanın verdiği üretici hasta, acil, laboratuvar ve diğer ham veri dosyalarını oluşturur. |
| [1-hasta-kayitlari.py](1-hasta-kayitlari.py) | Ham satırlar geçerli benzersiz kayıt ağacına, tekrar listesine ve hata listesine dönüşür. |
| [2-acil-triyaj.py](2-acil-triyaj.py) | Geliş sırası, öncelikli görüşme ve bekleme kayıtlarına dönüşür. |
| [3-klinik-araclar.py](3-klinik-araclar.py) | Formüller postfix biçime ve sonuca dönüşür. 1. adımın hasta kaydında değişiklik ve geri alma gösterilir. |
| [4-hasta-gecmisi.py](4-hasta-gecmisi.py) | Bir hastanın ziyaretleri zaman sıralı bağlı listeye dönüşür. Sevk zincirlerinin döngü girişleri bulunur. |
| [5-laboratuvar.py](5-laboratuvar.py) | Aynı kayıtlar işe uygun anahtarla sıralanır. Aramalar aynı hedefi bulup inceleme sayısını verir. |
| [6-temas-kumeleri.py](6-temas-kumeleri.py) | Temas çiftleri günlük kümelere ve test listesine dönüşür. 5. adımın counting sort’u gün sırasını kurar. |
| [7-kampus-ve-organizasyon.py](7-kampus-ve-organizasyon.py) | Aday kablo hatlarından en düşük maliyetli ağ kurulur. Organizasyon şeması ikili ağaca dönüştürülür. |
| [8-eczane-ve-veri.py](8-eczane-ve-veri.py) | Reçeteler maliyet ve stok tablolarına dönüşür. Bölüm ziyaretleri birleştirilir ve no-show slotları sona taşınır. |
| [9-olcumler.py](9-olcumler.py) | Tam veri üzerindeki sıralama, arama ve diğer algoritma deneyleri tekrar edilir. |

Sunum sırasında notebook'taki bölüm başlığından ilgili Python dosyasına tıklayın. Her numaralı dosyanın başında girdisi ve çıktısı, kodun içinde de karar noktalarını açıklayan yorumlar var. Rapor aynı sırayı izler. [Markdown raporu](MediFlow-Raporu.md), [Word raporu](MediFlow-Raporu.docx)

## Oluşan çıktılar

- `veri/` üreticinin kaynak dosyalarıdır.
- `cikti/ozet.csv` notebook çalışmasının sonuç özetidir. `01-`, `02-` ve sonraki ön ekler ilgili adımın ayrıntı dosyalarını gösterir.
- [olcum-lab.csv](olcum-lab.csv) ve [olcum-diger.csv](olcum-diger.csv) Sadeleştirilen kodla alınan ve Word raporunda kullanılan tam ölçek ölçümleridir. Her ölçüm üç koşunun medyanıdır.

## Terminalden ölçüm ve test

Python 3.10 veya daha yeni bir sürüm kullanın. Aşağıdaki örnek tam veri setini notebook'taki küçük örnekten ayrı bir klasöre yazar.

```bash
python 0-generate-data.py --seed 2026 --out veri_tam
python 9-olcumler.py lab veri_tam 2026 olcum-lab-yeni.csv
python 9-olcumler.py diger veri_tam olcum-diger-yeni.csv
python -m unittest test_algoritmalar -v
```

Tam veride lineer arama deneyinin üç tekrarı birkaç dakika sürer. Notebook hızlı prova için ölçüm CSV'lerini okur.
