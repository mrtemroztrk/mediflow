# MediFlow

[Sunum.ipynb](Sunum.ipynb) dosyasını bu klasörden açıp **Run All** seçin. İlk hücre, hocanın verdiği hazır veri üreticisini çalıştırır. Sonraki hücrelerin her biri bir modülü çağırır. Çıktının hemen altında **Ne anladık?** açıklaması ve açılabilir **Olası soru ve cevaplar** bölümü bulunur.

Algoritmayı incelemek için ilgili numaralı dosyada belirtilen fonksiyonu açın. Dosyanın sonundaki `calistir()` fonksiyonu veriyi okur, algoritmayı çağırır ve çıktıyı gösterir.

İlk hücre 2.000 hasta ve seed 2026 ile çalışır. Tam ölçekli sunum [hasta-100000](https://github.com/mrtemroztrk/mediflow/tree/hasta-100000) branch'inde. Takım seed'i verildiyse aynı hücrede `seed` değerini değiştirin.

## Dosya sırası

| Dosya | Bu adımda veri neye dönüşür? |
|---|---|
| [0-generate-data.py](0-generate-data.py) | Hocanın verdiği üretici hasta, acil, laboratuvar ve diğer ham veri dosyalarını oluşturur. |
| [1-hasta-kayitlari.py](1-hasta-kayitlari.py) | Ham satırlar kayıt ağacına, tekrar ve hata listelerine dönüşür. `PatientBST` içinde ekleme ve aramanın `_iterative` ve `_recursive` sürümleri var. |
| [2-acil-triyaj.py](2-acil-triyaj.py) | Geliş sırası, öncelikli görüşme ve bekleme kayıtlarına dönüşür. |
| [3-klinik-araclar.py](3-klinik-araclar.py) | Formüller postfix biçime ve sonuca dönüşür. 1. adımın hasta kaydında değişiklik ve geri alma gösterilir. |
| [4-hasta-gecmisi.py](4-hasta-gecmisi.py) | Bir hastanın ziyaretleri zaman sıralı bağlı listeye dönüşür. Sevk zincirlerinin döngü girişleri bulunur. |
| [5-laboratuvar.py](5-laboratuvar.py) | Aynı kayıtlar işe uygun anahtarla sıralanır. Aramalar aynı hedefi bulup anahtar karşılaştırmalarını sayar. |
| [6-temas-kumeleri.py](6-temas-kumeleri.py) | Ölçümde en hızlı çıkan union-find test listesini çıkarır. 5. adımın counting sort'u günlük temas sırasını kurar. |
| [7-kampus-ve-organizasyon.py](7-kampus-ve-organizasyon.py) | Aday kablo hatlarından en düşük maliyetli ağ kurulur. Organizasyon şeması ikili ağaca dönüştürülür. |
| [8-eczane-ve-veri.py](8-eczane-ve-veri.py) | Reçeteler maliyet ve stok tablolarına dönüşür. Bölüm ziyaretleri birleştirilir ve no-show slotları sona taşınır. |
| [9-olcumler.py](9-olcumler.py) | Tam veri üzerindeki sıralama, arama ve diğer algoritma deneyleri tekrar edilir. |

Sunum sırasında notebook'taki bölüm başlığından ilgili Python dosyasına tıklayın. Her numaralı dosyanın başında girdisi ve çıktısı, kodun içinde de karar noktalarını açıklayan yorumlar var. Rapor aynı sırayı izler. [Teslim PDF'i](MediFlow-Raporu.pdf), [Word raporu](MediFlow-Raporu.docx), [Markdown raporu](MediFlow-Raporu.md)

## Oluşan çıktılar

- `veri/` üreticinin kaynak dosyalarıdır.
- `cikti/ozet.csv` notebook çalışmasının sonuç özetidir. `01-`, `02-` ve sonraki ön ekler ilgili adımın ayrıntı dosyalarını gösterir.
- [olcum-lab.csv](olcum-lab.csv) ve [olcum-diger.csv](olcum-diger.csv) rapordaki tam ölçek ölçümleridir. Her süre üç koşunun medyanıdır.

## Terminal menüsü

Örnek veriyi oluşturup [calistir.py](calistir.py) ile 1–8 arasından bir modül seçebilirsiniz. `T` tüm modülleri sırayla çalıştırır. Aşağıdaki komut çıktıları da `veri` klasörüne yazar. Ayrı bir çıktı klasörü kullanmak için var olan klasörü ikinci argüman olarak verin.

```bash
python 0-generate-data.py --patients 2000 --seed 2026 --out veri
python calistir.py veri
```

3. adımda kilo, yaş ve boyu, 4. adımda hasta kimliğini, 7. adımda yönetici kimliğini girebilirsiniz. Tüm adımlar seçildiğinde örnek değerler kullanılır.

## Terminalden ölçüm ve test

Python 3.10 veya daha yeni bir sürüm kullanın. Aşağıdaki örnek tam veri setini notebook'taki küçük örnekten ayrı bir klasöre yazar.

```bash
python 0-generate-data.py --seed 2026 --out veri_tam
python 9-olcumler.py kayit veri_tam olcum-kayit.csv
python 9-olcumler.py lab veri_tam 2026 olcum-lab-yeni.csv
python 9-olcumler.py diger veri_tam olcum-diger-yeni.csv
python -m unittest test_algoritmalar -v
```

`kayit` komutu, 5.000 sıralı BST kaydı deneyini ve iki tekrar yönteminin sürelerini tek başına çalıştırır. Tam veride lineer arama deneyinin üç tekrarı birkaç dakika sürer. Notebook hızlı prova için ölçüm CSV'lerini okur.
