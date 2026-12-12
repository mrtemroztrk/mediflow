# MediFlow Proje Raporu

Projeye tek bir sentetik veri seti üreterek başladık. Önce hasta kayıtlarını doğruladık ve kayıt ağacını kurduk. Sonra bu ağacı klinik düzenleme için yeniden kullandık. Laboratuvar için yazdığımız counting sort temasları gün sırasına aldı. Temasları birleştiren union-find yapısı da kampüs ağında döngüye yol açan hatları eledi. Sunum.ipynb bu akışı 0'dan 8'e kadar izler ve her adımın çıktısından örnek gösterir.

## 0 Veriyi üret

`0-generate-data.py`

Hocanın verdiği veri üreticisini seed 2026 ile çalıştırdık. Aynı seed ve hasta sayısı aynı dosyaları tekrar üretir. Notebook küçük örnekte 2.000 hasta kullanır. Ölçümleri tam örnek üzerinde aldık. Tam örnek komutu aşağıdadır.

```bash
python 0-generate-data.py --seed 2026 --out veri
```

| Ham girdi | Tam örnekte oluşan veri |
| --- | --- |
| Hasta kayıtları | 101.500 satır. Geçersiz kimlikler ve tekrarlar 1. adımda ayrılır. |
| Laboratuvar ve acil | 300.000 laboratuvar sonucu ve 600 acil geliş kaydı. |
| Temas ve kampüs | 13.333 temas, 5 indeks vaka ve 24 bina arasında 70 aday hat. |
| Diğer dosyalar | Sevk zincirleri, organizasyon, formüller, reçeteler, bölüm listeleri ve sentetik örnekler. |

Program kaynak dosyaları veri/ klasöründen okur. Notebook çıktıları cikti/ klasörüne yazılır. Örneğin 01-gecersiz-kimlikler.csv, doğrulama sırasında ayrılan satırları saklar. ozet.csv ise çalışma tamamlandığında her adımdan bir sonuç toplar.

### Ölçümleri nasıl aldık

Intel Core i5-10300H üzerinde CPython 3.14.4 kullandık. Her süreyi aynı girdiyle üç kez ölçüp medyanı aldık. CSV okuma ve sonuç doğrulama süreye dahil edilmedi. Anahtar hesaplama, karşılaştırma ve kopyalama işinin hepsi sıralama süresine dahildir. Ölçüm komutları 9-olcumler.py dosyasında, sonuçlar olcum-lab.csv ve olcum-diger.csv dosyalarındadır.

## 1 Ham satırlardan hasta kaydına geç

`1-hasta-kayitlari.py`

patients.csv dosyasında kayıtları okuma sırasıyla denetledik. Kimlik 11 ASCII rakamından oluşmalı, sıfırla başlamamalı ve son iki hane formülle uyuşmalı. Aynı kimliğin ilk geçerli kaydını BST'ye koyduk. Sonraki kayıtlarda adı değişmişse karakter frekanslarını karşılaştırıp anagram olasılığını işaretledik. In-order dolaşınca kimlikler sıralandı.

Tam girdide 500 geçersiz satır ve 1.000 ekstra tekrar vardı. Ağaçta 100.000 hasta kaldı ve yüksekliği 39 kenardı. Alerji maskesinden 30.886 hastanın tek alerjili olduğunu bulduk. x > 0 iken x & (x−1) sıfırsa maskede yalnız bir bit açıktır.

### Karmaşıklık

n kayıt, h BST yüksekliği, w en geniş seviye, b kova sayısı, c denenen asal aday sayısı, l ad uzunluğu.

| İşlem | En iyi | Ortalama | En kötü | Ek alan | Neden |
| --- | --- | --- | --- | --- | --- |
| Kimlik / son hane | O(1) | O(1) | O(1) | O(1) | 11 hane ve iki checksum hesabı. |
| İteratif BST ekle / ara / sil | O(1) | O(log n) * | O(n) | O(1) | Bir kök–yaprak yolu ve gerekirse ardıl. |
| Recursive BST ekle / ara | O(1) | O(log n) * | O(n) | O(h) | Her seviye bir çağrı çerçevesi. |
| In-order | O(n) | O(n) | O(n) | O(h) | Her kayıt bir kez üretilir. |
| Seviye sayısı / yükseklik | O(n) | O(n) | O(n) | O(w + h) | İki seviye tamponu ve sayımlar. |
| Asallık / sonraki asal | O(1) | O(c√b) üst sınır | O(c√b) | O(1) | Her aday için √b’ye kadar bölen. |
| Hash ekleme (amortize) | O(1) | O(1) * | O(n) | O(1) / çağrı | Çakışan anahtarlar bir kovada aranır. |
| Tüm çiftler / hash ile tekrarlar | O(n²) / O(n) | O(n²) / O(n) * | O(n²) / O(n²) | O(çiftler) / O(n) | Tüm çiftler denenir veya tek kova taranır. |
| Ad anagramı | O(1) | O(l) * | O(l²) | O(l) | Harf frekansı tutulur. Hash çakışması üst sınırı büyütür. |
| Maske kontrol, ekleme, sayım | O(1) | O(1) | O(1) | O(1) | Sekiz sabit bit ve x & (x−1) testi. |
| Kayıt toplama | O(n) | O(n log n) * | O(n²) ** | O(n) | Doğrulama, ad kümeleri ve BST ekleme. |

İlk 5.000 satırda çift karşılaştırma 12.497.500 kontrol yapar. Ölçümde 0,4144 saniye sürdü. Asal sayıda kova kullanan hash tablosu, aynı örnekte bir kimlik için yalnız ilgili kovayı taradığı için 0,0053 saniye sürdü. Üç kez geçen bir kimlik üç eşleşen çift ve iki ek satır üretir.

Sıralı 5.000 kimlikte BST 4.999 kenarlı sağ zincire dönüştü. Son kimlik recursive aramada RecursionError verdi. İteratif arama aynı yolu sabit ek alanla tamamladı. Rastgeleye yakın yüklenen ağaçta sorgu başına süre iteratif sürümde 2,87 µs, recursive sürümde 3,46 µs idi. Modelde BST doğrusal olmayan, dinamik ve heterojen kayıt alanlıdır. Sıralı bir dizi aramaya uygundur ama ortadan eklemede kayıtları kaydırır. Hash tablosu sabit kova dizisi ve dinamik kimlik listeleri kullanır.

\* Rastgeleye yakın ağaç yüklemesi ve uygun hash dağılımı varsayılır. \*\* Ad uzunluğu sınırlıdır.

## 2 Geliş kaydından görüşme sırasına geç

`2-acil-triyaj.py`

er_arrivals.csv dosyasındaki olayları dakika dakika işledik. Önce aynı dakikadaki gelişler kuyruğa girer. Sonra terfi varsa uygulanır ve boş doktorlar sıradaki hastaları alır. Görüşme altı dakika sürer. Her öncelik seviyesinde 40 yuva vardır. Yuva kalmazsa yönlendirme kaydedilir.

Dairesel kuyrukta eleman çıkınca yalnız ön indeks ilerler. Deque iki ucu da erişilebilir yaptığı için ayrılan hasta sondan çıkarılır. Dakika 300'de seviye 3'ün başındaki hasta, yer varsa seviye 2'nin başına taşınır. İki yığınlı kuyrukla ilk simülasyon aynı olayları üretti.

### Karmaşıklık

q kuyruktaki eleman, C toplam kapasite, A geliş sayısı, T simüle edilen dakika, D doktor sayısı.

| İşlem | En iyi | Ortalama | En kötü | Ek alan | Neden |
| --- | --- | --- | --- | --- | --- |
| Dairesel append / popleft | O(1) | O(1) | O(1) | O(1) | Ön ve arka modül ile ilerler. |
| Deque appendleft / pop | O(1) | O(1) | O(1) | O(1) | Diğer uçlar modül ile geri gider. |
| İki yığın append | O(1) | O(1) amortize | O(q) | O(q) tampon | Python listesi ara sıra yeniden ayrılır. |
| İki yığın popleft | O(1) | O(1) amortize | O(q) | O(1) / çağrı | Çıkış boşsa giriş bir kez aktarılır. |
| Ayrılma / dakika 300 terfisi | O(1) | O(1) | O(1) | O(1) | Uçtan çıkar, gerekirse diğer uca bağla. |
| Simülasyon | O(TD + A) | O(TD + A) | O(TD + A) | O(C + D + A) | 5 seviye sabit, her geliş bir kez okunur. |
| Seviye beklemeleri | O(A) | O(A) | O(A) | O(A) | Görüşmeler seviyelerine göre gruplanır. |
| Hemşire turları | O(1) | O(1) | O(1) | O(1) | 24 saat için 3, 5, 15’e bölünebilme. |

### Doktor sayısının etkisi

| Senaryo | Seviye 5 ort. dk | Seviye 5 en çok dk | Yönlendirme |
| --- | --- | --- | --- |
| Dairesel / 2 doktor | 1.006,35 | 1236 | 137 |
| Dairesel / 1 doktor | 1.484,02 | 1605 | 289 |
| Deque / 2 doktor | 1.001,91 | 1236 | 130 |

Tek doktorla yüksek öncelikli gelişler daha uzun süre doktoru meşgul etti ve seviye 5 daha uzun bekledi. Kuyruk gün sonunda boşalana kadar simülasyon sürdü. Ring buffer, doğrusal ve sabit kapasiteli bir kuyruktur. Dizinin başından silmeye göre kaydırma yapmaz. İki dinamik yığında her eleman en fazla bir kez aktarılır, dolayısıyla tek çıkış O(q) sürebilse de ortalama aktarım maliyeti işlem dizisi boyunca amortize O(1) olur.

## 3 Formülü çöz ve kayıt değişikliğini geri al

`3-klinik-araclar.py`

dose_formulas.txt içindeki ifadelerde önce parantezleri denetledik. 12 formülden 8'i değerlendirildi, 4'ü hata konumuyla reddedildi. Geçerli ifadede operatör yığını sırayı kurdu, değer yığını postfix ifadeyi hesapladı. Çıkarma ve bölme sırasında önce sağ operandı çıkardık.

Ayrı bir işlemde 1. adımın BST'sindeki hasta adını geçici olarak değiştirdik. Undo kaydı eski değeri tutar. 11. değişiklikte en eski kayıt atılır. SpO2 min-stack'inde her düğüm kendisine kadar olan minimumu tutar, böylece pop sonrası minimum yeniden taranmaz.

### Karmaşıklık

l formül veya metin uzunluğu, n ölçüm sayısı, h hasta BST yüksekliği.

| İşlem | En iyi | Ortalama | En kötü | Ek alan | Neden |
| --- | --- | --- | --- | --- | --- |
| Parantez kontrolü | O(1) | O(l) | O(l) | O(l) | Erken hata durdurur, açılışlar yığında. |
| Token ve infix → postfix | O(l) | O(l) | O(l) | O(l) | Geçerli girdide her operatör bir kez girer/çıkar. |
| Postfix değerlendirme | O(l) | O(l) | O(l) | O(l) | Her token bir kez okunur. |
| Hasta alanı düzenleme | O(1) | O(log n) * | O(h) | O(1) | BST araması ve sabit undo kaydı. |
| Undo ve en eski kaydı düşürme | O(1) | O(1) | O(1) | O(1) | Son kayıt sona eklenir ve sondan çıkar. Başından silmede en fazla 9 kayıt kayar. |
| Min-stack push / pop / min | O(1) | O(1) | O(1) | O(n) toplam | Düğüm kendi önek minimumunu taşır. |
| 1.000 ölçümü ekle / çıkar | O(n) | O(n) | O(n) | O(n) | Sabit süreli n ekleme ve n çıkarma. |
| Ters çevir (3 yöntem) | O(l) | O(l) | O(l) | O(l) | Her karakter bir kez işlenir. |

### Bir formülün yığını

weight=60 ve age=12 için (weight − 5) × 4 / (age + 3) ifadesinin postfix biçimi weight 5 − 4 * age 3 + / olur. Değer yığınının alttan üste hali şöyledir.

```text
[60] → [60, 5] → [55] → [55, 4] → [220]
[220, 12] → [220, 12, 3] → [220, 15] → [14,6667]
```

Operatör ve değer yığınları doğrusal ve dinamik yapılardır. LIFO, en yeni işlemi veya operandı önce verir. Undo en fazla 10 değişikliği Python listesinde tutar. Kapasite değişken olsaydı en eski kaydı düşürmek O(k) olurdu. Min-stack doğrusal ve dinamiktir. Düğüm başına bir minimum için toplam O(n) alan gerekir. Bir diziyi pop sonrası taramak her seferinde O(n) çalışır.

\* Ortalama kayıt düzenleme süresi rastgeleye yakın BST içindir. İsteğe bağlı yığın izi ek kopyalar oluşturur.

## 4 Laboratuvar gelişlerinden hasta geçmişine geç

`4-hasta-gecmisi.py`

lab_results.csv içinden bir hastanın ziyaretlerini seçtik. Gelişler yaklaşık zaman sırasındadır. Zaman damgası son ziyaretin ardına düşüyorsa doğrudan sona ekledik. Daha eski bir geliş için sondan geri yürüyüp uygun komşuların arasına bağladık. Notebook'ta ayrıca geç bir deneme kaydı ekleyip zaman sırasını önce ve sonra gösterdik.

En yeni kaydı başa almak için her düğümün next ve previous alanını, ardından baş ve son bağlantılarını takas ettik. Ayrı sevk dosyasında doktorları tek bağlı zincirlere bağlayıp Floyd ile döngü girişini bulduk.

### Karmaşıklık

N laboratuvar satırı, n seçilen hastanın ziyareti, r bir sevk zincirindeki erişilebilir düğüm.

| İşlem | En iyi | Ortalama | En kötü | Ek alan | Neden |
| --- | --- | --- | --- | --- | --- |
| CSV’den geçmiş oluştur | O(N + n) | O(N + n²) üst sınır | O(N + n²) | O(n) | Ham geliş sırasında CSV filtresi ve bağlı listeye zaman sıralı ekleme. |
| Append | O(1) | O(1) | O(1) | O(1) | Kuyruk düğümü doğrudan tutulur. |
| Zamana göre ekleme | O(1) | O(n) üst sınır | O(n) | O(1) | Kuyruktan yer ara, iki bağı güncelle. |
| Tarih araması (tüm sonuçlar) | O(n) | O(n) | O(n) | O(eşleşme) | Aynı tarihte birden fazla kayıt olabilir. |
| Kimlikle silme | O(1) | O(n) | O(n) | O(1) | Düğüm aranır ve komşuları bağlanır. |
| Yerinde reverse | O(n) | O(n) | O(n) | O(1) | Her düğümün iki yönü takas edilir. |
| Sevk zinciri kurma | O(r) | O(r) * | O(r²) | O(r) | Doktor–düğüm tablosu, sonra bağlantılar. |
| Floyd tespit ve giriş | O(1) | O(r) üst sınır | O(r) | O(1) | İki işaretçi ve ikinci buluşma. |

Çift bağlı liste doğrusal ve dinamiktir. Düğüm alanları farklı türlerdedir. Konum biliniyorsa bağlantıları değiştirmek O(1), konumu aramak O(n) sürer. Dizi indeksle O(1) erişim sunar ama ortadan eklerken kayıtların yerini değiştirir.

Döngülü sevk zincirinde son düğüm None olmadığı için yalnız ileri yürümek durmaz. Hızlı işaretçi yavaş olanla döngüde buluşur. Birini başa alıp ikisini birer adım ilerlettiğimizde ikinci buluşma giriştedir. Floyd O(1) ek alan kullanır, ziyaret kümesi O(r) yer tutar.

\* Zincir kurarken kimlik tablosu için beklenen hash dağılımı varsayılır.

## 5 Sonuçları işin istediği sıraya getir

`5-laboratuvar.py`

Aynı laboratuvar kaydını zaman, değer, test kodu veya sonuç kimliğine göre kullandık. A bölümü sıralamaları uygular. B bölümü arama işlevlerini içerir. C bölümü hastane işini doğru anahtara ve sıralamaya bağlar. Ham sonuçlar ile sıralı sonuçlar notebook'ta bitişik zaman terslikleriyle karşılaştırılır.

### Karmaşıklık

n kayıt, k counting aralığı, d hane, p hedefin konumu, f Fibonacci indeksi. İş alanı kopyaları içerir.

| İşlem | En iyi | Ortalama | En kötü | Ek alan | Neden |
| --- | --- | --- | --- | --- | --- |
| Selection | O(n²) | O(n²) | O(n²) | O(n) | Her turda kalan önek dışı alan taranır. |
| Bubble | O(n) | O(n²) | O(n²) | O(n) | Takassız turda erken biter. |
| Insertion | O(n) | O(n²) | O(n²) | O(n) | İş, anahtar tersliklerinin sayısına bağlıdır. |
| Merge | O(n) | O(n log n) | O(n log n) | O(n) | Sıralı komşu koşularda birleştirmeyi atlar. |
| Quick | O(n log n) | O(n log n) * | O(n²) | O(n) | Hoare bölmesi, küçük tarafa çağrı. |
| Comb | O(n log n) | O(n²) üst sınır | O(n²) | O(n) | Azalan aralık, sonra komşu takasları. |
| Counting | O(n + k) | O(n + k) | O(n + k) | O(n + k) | Say, önek toplamı al, tersten dağıt. |
| Radix | O(nd) | O(nd) | O(nd) | O(n) | Her hane için kararlı counting. |
| Bucket | O(n) | O(n) ** | O(n²) | O(n) | Kovalar dengeliyse yerel insertion ucuz. |
| Tim (32’lik koşular) | O(n) | O(n log n) | O(n log n) | O(n) | Sabit koşu uzunluğu, kararlı merges. |
| Histogram | O(n + k) | O(n + k) | O(n + k) | O(k) | Sabit aralık sayaçları. |
| Linear | O(1) | O(n) | O(n) | O(1) | Anahtarları sırayla yoklar. |
| Jump | O(1) | O(√n) | O(√n) | O(1) | √n büyüklüğünde bloklar. |
| Binary | O(1) | O(log n) | O(log n) | O(1) | Aralık her adımda yarıya iner. |
| Exponential | O(1) | O(log n) | O(log n) | O(1) | O(log(p+1)) ile konuma duyarlı aralık. |
| Fibonacci search | O(log n) | O(log n) | O(log n) | O(1) | Önce Fibonacci üçlüsü hazırlanır. |
| Fibonacci (recursive) | O(φᶠ) | O(φᶠ) | O(φᶠ) | O(f) | Aynı alt problemler yeniden çağrılır. |
| Fibonacci (iterative / memo) | O(f) | O(f) | O(f) | O(1) / O(f) | Her Fibonacci değeri bir kez hesaplanır. |

Çalışma dizileri doğrusal ve kayıt türü açısından homojendir. Dizi, bağlı listeyi yürütmeden O(1) indeks erişimi sağlar. Counting sabit sayaçları, bucket dinamik alt listeleri kullanır. Exponential arama MonitorLog.get(i) ile sınırı keşfeder. Fibonacci memoization, ara sonuçları sözlükte tutar.

\* Quick sort için rastgele pivot. ** Bucket sort için yaklaşık uniform anahtarlar.

## 5 Sıralama deneyleri

![Şekil 1. Aynı rastgele girdinin farklı boyutlarında sıralama süresi. Eksenler logaritmiktir.](rapor-gorselleri/01-siralama-buyumesi.png)

*Şekil 1. Aynı rastgele girdinin farklı boyutlarında sıralama süresi. Eksenler logaritmiktir.*

| İş ve kayıt sayısı | Seçim ve süre (s) | Diğer medyan süreler (s) |
| --- | --- | --- |
| Triyaj / 600 | Counting 0,0001 | Merge 0,0016 / Insertion 0,0095 |
| Hasta kimliği / 100.000 | Radix 0,5749 | Merge 0,7117 / Quick 0,5993 |
| Sonuç değeri / 300.000 | Bucket 0,3241 | Merge 1,6007 / Quick 1,6858 |
| Zaman / 300.000 | Insertion 0,0805 | Simplified Tim 0,3303 / Merge 0,2359 / Python Tim baseline 0,0335 |
| Test ve değer / 300.000 | Merge 2,3079 | Quick 2,6102 / Simplified Tim 2,8179 |

Counting küçük seviye aralığında FIFO sırasını korudu. Kimlikleri radix'te bir kez sayıya çevirdik. 11 hane geçişiyle 0,5749 s sürdü. Merge bu uygulamada anahtarı karşılaştırma sırasında hesaplıyor ve 0,7117 s sürdü. Big O, tek bir boyutta geçen saniyeyi vermez. Bucket değer dağılımından yararlandı, merge ise test ve değere göre kararlı çıktı verdi.

Insertion'ın en kötü maliyeti O(n²). Yaklaşık sıralı zaman damgalarında az sayıda kayıt kaydırdığı için ölçüm 0,0805 s, merge ölçümü 0,2359 s oldu.

Sıralı 5.000 anahtarda quick sort'un ilk pivotu 4.999 bölme derinliği, rastgele pivotu 29 derinlik üretti. Küçük dal recursive, büyük dal döngüyle işlendi. Comb'da 1,1 / 1,3 / 2,0 küçültme oranları sırasıyla 680.408 / 356.731 / 57.704.246 karşılaştırma üretti.

900 sonuçta zaman sırası üzerine test kodu sıralaması uyguladık. Selection, quick ve comb eşit kod gruplarında bitişik zaman terslikleri üretti. Diğer yedi yöntem bu sınamada kararlı çıktı verdi.

## 5 Arama deneyleri

![Şekil 2. 300.000 sonuç kimliğinden seçilen aynı 10.000 hedef için anahtar incelemeleri.](rapor-gorselleri/02-arama-karsilastirmasi.png)

*Şekil 2. 300.000 sonuç kimliğinden seçilen aynı 10.000 hedef için anahtar incelemeleri.*

| Yöntem | Anahtar incelemesi | Medyan süre (s) |
| --- | --- | --- |
| Linear | 1.501.788.792 | 80,7635 |
| Jump | 5.503.248 | 0,5109 |
| Binary | 172.612 | 0,0409 |
| Exponential | 340.543 | 0,0598 |
| Fibonacci | 179.414 | 0,0496 |

Her okunan anahtar bir inceleme sayıldı. MonitorLog sınırının dışındaki erişim anahtar okumadığı için sayılmadı. Binary en az karşılaştırmayı yaptı. Exponential önce 1, 2, 4, 8 gibi konumlarla bir üst sınır bulur ve sonra aralığı daraltır. Jump sabit blokları atlar.

Tek sorgu ve sırasız girdi varsa lineer tarama hemen başlayabilir. Tekrarlı sorguda bir kez sıralamak ve sonra binary kullanmak toplam maliyeti azaltabilir. Python Tim sort doğal koşuları tanır ve kararlıdır. Projedeki sürüm sabit 32'lik dizilerle başlar. Yerleşik ölçüm tabanı C'de çalıştığı için Python döngüsü maliyeti de farklıdır.

### Fibonacci sayısının hesaplanması

| F(28) yöntemi | Medyan (µs) |
| --- | --- |
| Recursive | 40.792,68 |
| Iterative | 1,44 |
| Memoized | 6,76 |

Üç yöntem F(28) için 317.811 verdi. Düz recursive sürüm aynı alt problemleri yeniden hesapladı. Memoization ara değerleri sakladı. İteratif sürümün iki ardışık değeri tutması yeterli oldu.

## 6 Temas çiftlerinden test listesine geç

`6-temas-kumeleri.py`

contacts.csv dosyasındaki kimlikleri önce 0'dan başlayan indekslere çevirdik. Her temasın iki ucunu union işlemiyle birleştirdik. infected.txt dosyasındaki kişilerin köklerini bulup aynı kökü paylaşanları test listesine aldık. 5. adımın counting sort'u temasları 1–30 gün aralığına ayırdı. Böylece aynı bağlantıları ay sonunu beklemeden her gün yeniden sayabildik.

### Karmaşıklık

N kişi, E temas, D=30 gün, k test listesi boyu, α ters Ackermann fonksiyonu.

| İşlem | En iyi | Ortalama | En kötü | Ek alan | Neden |
| --- | --- | --- | --- | --- | --- |
| Kimliği indekse eşle | O(N + E) | O(N + E) * | O((N + E)N) | O(N + E) | Sözlük ile 0…N−1 ve kenar listesi. |
| Quick Find connected | O(1) | O(1) | O(1) | O(1) | İki dizi etiketi karşılaştırılır. |
| Quick Find union | O(1) | O(N) üst sınır | O(N) | O(1) | Etiketler farklıysa diziyi tarar. |
| Quick Union connected / union | O(1) | O(N) üst sınır | O(N) | O(1) | Kök yolları zincir olabilir. |
| Weighted union / connected | O(1) | O(α(N)) amortize | O(log N) | O(1) | Ağırlık, yol yarılama ile birlikte. |
| Test listesi ve küme özeti | O(N + k) | O(Nα(N) + k log k) * | O(N² + k log k) | O(N + k) | Köklerden sayım ve test listesi sıralaması. |
| Gün sırası ve replay | O(E + DN) | O((E + DN)α(N)) * | O((E + DN) log N) | O(E + N + D) | Counting sonrası her gün kök taraması. |
| Üç yapıyı başlat | O(N) | O(N) | O(N) | O(N) | Her kişi başlangıçta tek bileşen. |

Quick Find doğrusal ve sabit boyutlu etiket dizisi tutar. Sorgu iki etikete baktığı için O(1), farklı iki grubun birleşmesi tüm etiketleri tarayabildiği için O(N) sürer. Quick Union doğrusal olmayan bir ebeveyn ormanı tutar ve kök yürüyüşü uzayabilir. Ağırlıklı sürüm her kökün boyunu ikinci bir dizide saklar. Küçük ağacı büyüğe takar ve sorgu sırasında ziyaret edilen düğümü büyük ebeveynine bağlayarak sonraki yolları kısaltır.

Bileşen, kimlerin birbiriyle bağlantılı olduğunu verir. Temasın hangi kişiler üzerinden gerçekleştiğini göstermek için özgün kenarlardan bir komşuluk listesi oluşturup BFS sırasında önceki düğümleri saklamak gerekir.

\* Ortalama sayımda uygun hash dağılımı ve ağırlıklı temsil varsayılır.

## 6 Ay sonu küme sonuçları

![Şekil 3. Aynı kişi haritası üzerinde temas sayılarına göre union-find medyanları.](rapor-gorselleri/03-union-find-sureleri.png)

*Şekil 3. Aynı kişi haritası üzerinde temas sayılarına göre union-find medyanları.*

Tam kümede Quick Find 6.136,73 ms, Quick Union 14,03 ms ve ağırlıklı Quick Union 4,40 ms sürdü. Kısa öneklerde düz Quick Union öndeydi. Ağaçlar küçükken ağırlık ve yol güncellemeleri ek maliyet getiriyor. Verinin tamamında daha kısa yollar bu maliyetin karşılığını verdi.

![Şekil 4. Gün sonu test listesi. Kesikli çizgi iki indeks vakanın ilk birleştiği günü gösterir.](rapor-gorselleri/04-gunluk-test-listesi.png)

*Şekil 4. Gün sonu test listesi. Kesikli çizgi iki indeks vakanın ilk birleştiği günü gösterir.*

İlk ortak bileşen 24. gün sonunda oluştu. Ay sonunda 14.681 kişi 1.642 kümeye ayrıldı. En büyük kümede 9.406 kişi vardı. İndeks vakaların kümeleri birleşik olarak sayıldığında test listesi 9.408 kişiydi.

## 7 Aday hatlardan kampüs ağına geç

`7-kampus-ve-organizasyon.py`

campus_links.csv içindeki hatları Kruskal için 5. adımın merge sort'uyla maliyete göre sıraladık. Bir hattın iki ucu 6. adımın union-find yapısında aynı köke çıkıyorsa hattı elemek döngüyü önledi. Prim, Data Center'dan başlayarak ağaca en düşük maliyetle eklenebilecek binayı satır taramasıyla buldu.

İki yöntem 23 hat ve 4.515 bin TL toplam maliyet verdi. Bütün aday hatlara göre 29.232 bin TL tasarruf edildi. Simetrik matrisin alt üçgeninde 576 yerine 300 hücre tuttuk. Kapsayıcı belleği 6.200 bayttan 2.520 bayta indi. Sıfır tabanlı i ≥ j için indeks i(i+1)/2 + j.

### Karmaşıklık

V bina, E kenar, n organizasyon düğümü, h ikili yükseklik, w BFS genişliği, t alt ağaç düğümü.

| İşlem | En iyi | Ortalama | En kötü | Ek alan | Neden |
| --- | --- | --- | --- | --- | --- |
| Kruskal | O(E + V) | O(E log E + V) | O(E log E + V) | O(E + V) | Merge sort ve kök kontrolü. |
| Prim (matris taraması) | O(V²) | O(V²) | O(V²) | O(V) | Her tur adaylar ve bir satır taranır. |
| Komşuluk matrisi | O(V² + E) | O(V² + E) | O(V² + E) | O(V²) | Sıfırla, iki yönde kenar yaz. |
| Üçgen depolama / erişim | O(V²) / O(1) | O(V²) / O(1) | O(V²) / O(1) | O(V²) / O(1) | Satır tabanı i(i+1)/2. |
| Organizasyon kurma | O(n) | O(n) * | O(n²) | O(n) | Kimlik tablosu ve parent bağlantısı. |
| Derece / seviye / yaprak | O(n) | O(n) | O(n) | O(w) + çıktı | Genel ağaçta her düğüme uğranır. |
| Recursive yönetici sayımı | O(1) | O(t) | O(t) | O(t) üst sınır | Alt ağaçtaki herkes sayılır. |
| Sol çocuk–sağ kardeş | O(n) | O(n) | O(n) | O(n) | Her düğüm için bir ikili düğüm. |
| DFS / BFS | O(n) | O(n) | O(n) | O(h) / O(w) + çıktı | Üç DFS sırası ve seviye taraması. |
| Mirror / şekil / tür | O(n) | O(n) | O(n) | O(n) üst sınır | Bağ değişimi veya tüm düğüm koşulları. |

Kablo grafı doğrusal olmayan ve ağırlıklıdır. Kenar listesi dinamik ve heterojen, matris ve üçgen dizi sabit boyutlu ve sayısaldır. Her aday kenar için DFS/BFS ile döngü kontrolü yapmak O(EV) maliyete çıkabilir. Yoğun 2.000 binalı graf için matrisli Prim O(V²), kenar sıralayan Kruskal O(V² log V) çalışır.

org_chart.csv genel ve dinamik bir ağaç oluşturdu. İlk çocuk sol, sonraki kardeş sağ bağlantıya geçti. Pre-order, yöneticiyi alt ekibinden önce okur. Tam örnekte dönüştürülen ağaç full, complete, perfect ve balanced koşullarını sağlamadı. İki aynalama sonrası düğüm kimlikleriyle birlikte bağlantı şekli geri geldi.

\* Kimlik tablosu için beklenen hash dağılımı varsayılır.

## 8 Reçetelerden ve ziyaretlerden son tablolara geç

`8-eczane-ve-veri.py`

Reçeteleri hasta × ilaç matrisine çevirdik. Doz adetlerini fiyat vektörüyle çarpıp günlük maliyeti, matrisi transpoze edip sütunları toplayarak stok ihtiyacını aldık. Acil ek doz matrisi eklendiğinde hangi hastaların sentetik günlük maliyetinin değiştiğini notebook'ta gösterdik.

Tam örnekte 60.000 hücrenin 6.098'i doluydu. Dense kapsayıcıları 674.040 bayt, COO kapsayıcıları 492.136 bayt tuttu. Kapsayıcı hesabı paylaşılan sayı nesnelerini içermez. Dense, sabit boyutlu homojen sayısal diziler kullanır. COO, dinamik ve doğrusal bir üçlü listesiyle yalnız dolu hücreleri saklar.

### Karmaşıklık

r hasta, c ilaç, p reçete, z dolu hücre, k aktif ilaç, n/m ziyaret listeleri, l metin uzunluğu.

| İşlem | En iyi | Ortalama | En kötü | Ek alan | Neden |
| --- | --- | --- | --- | --- | --- |
| Dense ve COO kur | O(rc + p) | O(rc + p) * | O(rc + p²) | O(rc + z) | Satır/sütun haritası ve sıfır olmayan üçlüler. |
| Matris–vektör / transpose / ekle | O(rc) | O(rc) | O(rc) | O(r) / O(rc) | Her hücre bir kez okunur. |
| Öklid gcd / lcm | O(1) | O(log min(a,b)) | O(log min(a,b)) | O(1) | Kalanlar her adım küçülür. |
| Bir hasta için ortak saatler | O(c) | O(c + k² log H) | O(c + k² log H) | O(k²) | Katalog aralıkları H ile sınırlıdır. |
| Sıralı listeleri birleştir | O(n + m) | O(n + m) | O(n + m) | O(n + m) | Her ziyaret bir kez kopyalanır. |
| İki işaretçi ile kesişim | O(1) | O(n + m) | O(n + m) | O(1) + çıktı | Küçük anahtarın işaretçisi ilerler. |
| Set ile kesişim | O(n + m) | O(n + m) * | O(m(n + m)) | O(m) + çıktı | İkinci liste hash tablosuna girer. |
| Kararlı sıfır taşıma | O(n) | O(n) | O(n) | O(1) | Okuma ve yazma indeksleri. |
| Sağdan ilk rakam | O(1) | O(l) üst sınır | O(l) | O(1) | Sağdaki ilk rakamda durur. |
| Caesar kaydır / 26 aday | O(l) / O(26l) | O(l) / O(26l) | O(l) / O(26l) | O(l) / O(26l) | Harf mod 26 ile çevrilir. |
| 6/8 ters tamamlayıcı pencere | O(l) | O(l) | O(l) | O(eşleşme) | Sabit genişlikte ters uçları kıyasla. |

6 ve 8 saat için Öklid ile EBOB 2, EKOK 24 çıktı. Aynı sentetik gün içinde yalnız 00:00 birlikte gelir. İki işaretçi sıralı ziyaret dizilerinde sabit ek alan kullanır. Set yöntemi ikinci liste için dinamik bir hash tablosu kurar. İkisi aynı 159 hastayı verdi. Medyanlar sırasıyla 0,88 ms ve 0,28 ms oldu.

Sıfırları sona taşırken dolu slotların sırası korundu. Caesar örneğinde şifreli adları ayrı bir CSV'ye yazıp 26 anahtarı denedik. Anahtar uzayı küçük ve harf sıklığı korunuyor. Bu iki nedenle gerçek kayıtlar için güvenlik sağlamaz. Son taramada sentetik örneklerde her başlangıç için 6 ve 8 karakterlik ters tamamlayıcı pencereler denetlendi.

\* Hash için beklenen dağılım varsayılır. Küme yöntemi en kötü durumda çakışmalardan etkilenir.

## 9 Çıktıları sakla ve ölçümleri tekrar et

Notebook'un sonunda cikti/ozet.csv oluşur. Numaralı ayrıntı CSV'leri ve gün sonu temas grafiği, her sonucun hangi kod adımından geldiğini izlemeyi sağlar. Ölçümler 9-olcumler.py ile yeniden alınabilir.
