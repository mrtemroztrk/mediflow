# MediFlow

## Hızlı başlangıç

Projenin tamamını indirin. ZIP indirdiyseniz önce arşivi açın. `calistir.py` ve `Sunum.ipynb` dosyalarının bulunduğu klasörde bir terminal açın. **Python 3.10 veya üstü** yeterli. Menü için ek paket gerekmez.

| Sistem | Python sürümünü kontrol et | Menüyü aç |
|---|---|---|
| Windows | `py -3 --version` | `py -3 calistir.py` |
| macOS ve Linux | `python3 --version` | `python3 calistir.py` |

Windows'ta `py` bulunamazsa `python --version` ile sürümü kontrol edip `python calistir.py` çalıştırın.

1. İlk açılışta menü, boş `veri/` klasörünü hocanın verdiği üreticiyle doldurur. Bu dalda **100.000 hasta** ve seed **2026** kullanılır.
2. **T** yazıp Enter'a basın. Sekiz modül sırayla çalışır. Tek bir modül için numarasını girin. **0** ile çıkın.
3. Sonuçları `cikti/` içinde açın. Örneğin `01-gecersiz-kimlikler.csv` reddedilen satırları, `06-gunluk-temas.svg` günlük değişimi gösterir. Tam veride 6. adım üç yöntemi üçer kez ölçtüğü için biraz sürebilir.

[2.000 hastalık prova](https://github.com/mrtemroztrk/mediflow/tree/hasta-2000) · [100.000 hastalık tam sürüm](https://github.com/mrtemroztrk/mediflow/tree/hasta-100000) · [Ana dal](https://github.com/mrtemroztrk/mediflow/tree/main)

**Dal değiştirirken** menü klasördeki mevcut verileri korur. Hasta sayısını değiştirmek veya eksik verileri yenilemek için önce kendi verilerinizi başka bir klasöre taşıyın. Ardından menüyü yeniden açın. İki sürümü ayrı klasörlere indirirseniz verileri de ayrı kalır.

## Sunumu çalıştırma

Jupyter veya VS Code kullanıyorsanız proje klasöründen [Sunum.ipynb](Sunum.ipynb) dosyasını açın. Python 3.10 veya üstü bir çekirdek seçin ve **Run All** ile başlayın. 0. adımda `hasta_sayisi` ile başlayan hücre örnek veri dosyalarını **yeniden yazar**. 9. adımın sonunda `cikti/ozet.csv` oluşur.

Jupyter kurulu değilse aşağıdaki komutlar onu sadece proje için kurar. Sonraki açılışlarda son komut yeterli.

**Windows (PowerShell veya Komut İstemi)**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install jupyterlab
.\.venv\Scripts\python.exe -m jupyterlab Sunum.ipynb
```

**macOS ve Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install jupyterlab
.venv/bin/python -m jupyterlab Sunum.ipynb
```

Sunumun başındaki bağlantılarla bölümler arasında geçebilirsiniz. **Canlı çalışma** bu çalıştırmanın sonuçlarını, **kayıtlı deney** rapordaki tam veri ölçümlerini gösterir. **Tüm çıktıyı göster** ile ayrıntıları, **Olası soru ve cevaplar** ile açıklamaları açın. Takımınıza farklı bir seed verildiyse 0. adımda değiştirin.

Prova için 3. adımda kiloyu 60'tan 65'e çıkarın ve formülün sonucunu tahmin edin. 5. adımda arama hedefini 70'ten 10'a değiştirin. İlgili hücreleri yeniden çalıştırın. Algoritma koduna geçmek için bölümün başındaki **Kodu aç** bağlantısını kullanın.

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
| [9-olcumler.py](9-olcumler.py) | Sunum özeti kaydedilir. Tam veri deneyleri terminalden yeniden çalıştırılabilir. |

Sunum sırasında notebook'taki bölüm başlığından ilgili Python dosyasına tıklayın. Her numaralı dosyanın başında girdisi ve çıktısı, kodun içinde de karar noktalarını açıklayan yorumlar var. Rapor aynı sırayı izler. [Teslim PDF'i](MediFlow-Raporu.pdf), [Word raporu](MediFlow-Raporu.docx), [Markdown raporu](MediFlow-Raporu.md)

## Oluşan çıktılar

- `veri/` üreticinin kaynak dosyalarıdır.
- `cikti/ozet.csv` notebook çalışmasının sonuç özetidir. `01-`, `02-` ve sonraki ön ekler ilgili adımın ayrıntı dosyalarını gösterir.
- [olcum-lab.csv](olcum-lab.csv) ve [olcum-diger.csv](olcum-diger.csv) rapordaki tam ölçek ölçümleridir. Her süre üç koşunun medyanıdır.

## Terminalden ek seçenekler ve test

[calistir.py](calistir.py) sırasıyla veri klasörünü, çıktı klasörünü ve seed değerini alabilir. Örneğin `python3 calistir.py "deneme veri" "deneme çıktı" 2026` ayrı klasörler kullanır. 3. adımda kilo, yaş ve boyu, 4. adımda hasta kimliğini, 7. adımda yönetici kimliğini girebilirsiniz. **T** seçeneği örnek değerleri kullanır.

Testler için macOS ve Linux'ta `python3 -m unittest discover -v`, Windows'ta `py -3 -m unittest discover -v` çalıştırın. Testler ayrı bir geçici klasörde ilk açılışı da dener. [Otomatik testler](https://github.com/mrtemroztrk/mediflow/actions/workflows/uyumluluk.yml) üç sistemde menüyü ve sunumu çalıştırır.

## Ölçümleri yeniden alma

Sunum, raporun tam veri ölçümlerini hazır CSV dosyalarından okur. Deneyleri yeniden yapmak isterseniz aşağıdaki komutları kullanın. Windows'ta `python3` yerine `py -3` yazın.

```bash
python3 0-generate-data.py --seed 2026 --out veri_tam
python3 9-olcumler.py kayit veri_tam olcum-kayit.csv
python3 9-olcumler.py lab veri_tam 2026 olcum-lab-yeni.csv
python3 9-olcumler.py diger veri_tam olcum-diger-yeni.csv
```

`kayit` komutu 5.000 sıralı BST kaydını ve iki tekrar bulma yöntemini karşılaştırır. Tam veride lineer arama deneyinin üç tekrarı birkaç dakika sürebilir.

## Bir şey ters giderse

- **Komut bulunamadı** uyarısında önce yukarıdaki sürüm kontrolünü deneyin. Gerekirse [Python'u kurun](https://www.python.org/downloads/) ve terminali yeniden açın.
- **Dosya veya modül bulunamadı** uyarısında tek bir dosya indirmediğinizi ve proje klasörünü açtığınızı kontrol edin. Sunuma 0. adımdan başlayın. Bir dal değiştirdiyseniz çekirdeği yeniden başlatın.
- **Yazma izni yok** uyarısında çıktı CSV'lerini Excel'de kapatın ve proje klasörüne dosya kaydedebildiğinizi kontrol edin.
- Sorun sürerse işletim sistemini, Python sürümünü, çalıştırdığınız komutu veya hücreyi ve hata mesajının son satırlarını paylaşın.
