# MediFlow Proje Raporu

Projeye tek bir sentetik veri seti üreterek başladık. Önce hasta kayıtlarını doğruladık ve kayıt ağacını kurduk. Sonra bu ağacı klinik düzenleme için yeniden kullandık. Laboratuvar için yazdığımız counting sort temasları gün sırasına aldı. Temasları birleştiren union-find yapısı da kampüs ağında döngüye yol açan hatları eledi. Sunum.ipynb veri üretiminden çıktı özetine kadar aynı sırayı izler. Terminal menüsü modülleri tek tek çalıştırır.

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

patients.csv satırlarında kimlik uzunluğunu, ilk haneyi ve iki kontrol hanesini denetledik. İlk geçerli kaydı insert_iterative ile ekledik. Döngülü arama search_iterative, özyinelemeli ekleme ve arama insert_recursive ile search_recursive adlarını taşıyor. Aynı kimlikte farklı adların harf sayılarını karşılaştırdık. In-order dolaşınca kimlikler sıralandı.

Tam girdide 500 geçersiz satır ve 1.000 ekstra tekrar vardı. Ağaçta 100.000 hasta kaldı ve yüksekliği 39 kenardı. Tekrar iki yöntemde de ham satırlardan sayılır. Tekrarlanan geçersiz kimlik iki rapora da girer. Alerji maskesinden 30.886 hastanın tek alerjili olduğunu bulduk. x > 0 iken x & (x−1) sıfırsa maskede yalnız bir bit açıktır.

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

Sıralı ekleme (a). 5.000 kimlik artan sırayla eklenince BST 4.999 kenarlı bir sağ zincire dönüştü. En derin kimliği ararken özyinelemeli sürüm Python'un çağrı sınırını aşıp RecursionError verdi. Döngülü sürüm aynı O(n) yolu sabit ek alanla tamamladı. Normal yüklemede, sorgu başına döngülü sürüm 3,16 µs, özyinelemeli sürüm 3,40 µs sürdü.

Tekrar taraması (b). İlk 5.000 satır için çift taraması n(n−1)/2 = 12.497.500 kontrol yaptı ve 0,4008 s sürdü. Zincirli hash aynı satırları 0,0050 s, 101.500 satırı 0,1725 s içinde taradı. İyi dağılımda her kimliğe düşen kova taraması kısa kaldığından beklenen toplam O(n). Bir kimlik üç kez geçerse üç çift ve iki ek satır oluşur.

BST doğrusal olmayan, dinamik ve heterojen alanlıdır. Sıralı dizide ortadan ekleme kaydırma gerektirir. Hash tablosunda sabit kova dizisi ile dinamik, homojen kimlik zincirleri birleşir. Liste taraması yerine yalnız ilgili kovaya bakılır.

\* Rastgeleye yakın ağaç yüklemesi ve uygun hash dağılımı varsayılır. \*\* Ad uzunluğu sınırlıdır.

## 2 Geliş kaydından görüşme sırasına geç

`2-acil-triyaj.py`

er_arrivals.csv dosyasındaki olayları dakika dakika işledik. Önce aynı dakikadaki gelişler kuyruğa girer. Sonra terfi varsa uygulanır ve boş doktorlar sıradaki hastaları alır. Görüşme altı dakika sürer. Her öncelik seviyesinde 40 yuva vardır. Yuva kalmazsa yönlendirme kaydedilir.

Dairesel kuyrukta eleman çıkınca yalnız ön indeks ilerler. Deque iki ucu da erişilebilir yaptığı için önünde 10'dan fazla kişi bulunan ayrılma işaretli hasta sondan çıkarılır. Dakika 300'de seviye 3'ün ilk hastası seviye 2'nin başına alınır. Seviye 2 doluysa kendi sırası korunur. İki yığınla ilk simülasyon aynı olayları üretti. Deque örneğinde 7 ayrılma ve 1 terfi oldu.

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

Tek doktorla yüksek öncelikli gelişler daha uzun süre doktoru meşgul etti ve seviye 5 daha uzun bekledi. Simülasyon kuyruklar boşalana kadar sürdü. Dairesel kuyruk ve deque doğrusal ve sabit kapasiteli dizilerde aynı tür geliş kayıtlarını tutar. Başından silinen diziye göre kaydırma yapmazlar. Yığınlar da doğrusal ve kayıt türü açısından homojendir, dizileri dinamik büyür. Bir çıkış O(q) sürebilir. Her eleman bir kez aktarıldığından maliyet amortize O(1) olur.

## 3 Formülü çöz ve kayıt değişikliğini geri al

`3-klinik-araclar.py`

dose_formulas.txt içindeki ifadelerde önce parantezleri denetledik. 12 formülden 8'i değerlendirildi, 4'ü hata konumuyla reddedildi. Geçerli ifadede operatör yığını sırayı kurdu, değer yığını postfix ifadeyi hesapladı. Çıkarma ve bölme sırasında önce sağ operandı çıkardık.

Ayrı bir işlemde 1. adımın BST'sindeki hasta adını geçici olarak değiştirdik. Undo kaydı eski değeri tutar. 11. değişiklikte en eski kayıt atılır. SpO2 min-stack'inde her düğüm kendisine kadar olan minimumu tutar, böylece pop sonrası minimum yeniden taranmaz.

### Karmaşıklık

l ifade uzunluğu, n ölçüm sayısı, p BST kayıt sayısı, h ağaç yüksekliği.

| İşlem | En iyi | Ortalama | En kötü | Ek alan | Neden |
| --- | --- | --- | --- | --- | --- |
| Parantez kontrolü | O(1) | O(l) | O(l) | O(l) | Erken hata durdurur, açılışlar yığında. |
| Token ve infix → postfix | O(l) | O(l) | O(l) | O(l) | Geçerli girdide her operatör bir kez girer/çıkar. |
| Postfix değerlendirme | O(l) | O(l) | O(l) | O(l) | Her token bir kez okunur. |
| Hasta alanı düzenleme | O(1) | O(log p) * | O(h) | O(1) | BST araması ve sabit undo kaydı. |
| Undo ve en eski kaydı düşürme | O(1) | O(1) | O(1) | O(1) | Son kayıt sona eklenir ve sondan çıkar. Başından silmede en fazla 9 kayıt kayar. |
| Min-stack push / pop / min | O(1) | O(1) | O(1) | O(n) toplam | Düğüm kendi önek minimumunu taşır. |
| 1.000 ölçümü ekle / çıkar | O(n) | O(n) | O(n) | O(n) | Sabit süreli n ekleme ve n çıkarma. |
| Ters çevir (3 yöntem) | O(l) | O(l) | O(l) | O(l) | Her karakter bir kez işlenir. |

### Bir formülün yığını

weight=60 ve age=12 için (weight − 5) × 4 / (age + 3) ifadesinin postfix biçimi weight 5 − 4 * age 3 + / olur. Değer yığınının alttan üste hali şöyledir.

```text
[60] → [60, 5] → [55] → [55, 4] → [220]
[220, 12] → [220, 12, 3] → [220, 15] → [14.6667]
```

Operatör ve değer yığınları doğrusal, dinamik ve kendi içinde homojendir. LIFO sırası yeni işlemi veya operandı önce verir. Undo yığını doğrusal ve 10 kayıtla sınırlı, alanları heterojendir. Geri alma, eski değeri aramak yerine en güncel değişikliği tepeden alır. Dinamik min-stack eldeki ölçüm ve önek minimumunu düğümde saklar. Toplam O(n) ek alanla sorgu O(1) olur. Her pop sonrası bir dizi taransaydı sorgu O(n) sürerdi.

\* Ortalama kayıt düzenleme süresi rastgeleye yakın BST içindir. Yığın izinde adım başına kopya almak en kötü O(l²) zaman ve alan kullanır.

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
| Floyd tespit ve giriş | O(r) | O(r) | O(r) | O(1) | r erişilebilir düğüm, iki işaretçi. |

Çift bağlı liste doğrusal ve dinamiktir. Düğüm alanları farklı türlerdedir. Konum biliniyorsa bağlantıları değiştirmek O(1), konumu aramak O(n) sürer. Dizi indeksle O(1) erişim sunar ama ortadan eklerken kayıtların yerini değiştirir. Bağlı liste doğrudan indeks erişimini ve ardışık dizi yerleşiminin önbellek avantajını kaybeder.

Sevk zinciri doğrusal ve dinamik, düğümü bir doktor ile sonraki bağlantıyı tutar. Döngüde sonraki bağlantı None olmadığı için yalnız ileri yürümek durmaz. Hızlı işaretçi yavaş olanla döngüde buluşur. Birini başa alıp ikisini birer adım ilerlettiğimizde ikinci buluşma giriştedir. Floyd O(1) ek alan kullanır, ziyaret kümesi O(r) yer tutar.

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
| Tim (32’lik koşular) | O(n) | O(n log n) | O(n log n) | O(n) | Sabit koşular insertion ile sıralanır ve kararlı birleştirilir. |
| Histogram | O(n + k) | O(n + k) | O(n + k) | O(k) | Sabit aralık sayaçları. |
| Linear | O(1) | O(n) | O(n) | O(1) | Anahtarları sırayla yoklar. |
| Jump | O(1) | O(√n) | O(√n) | O(1) | √n büyüklüğünde bloklar. |
| Binary | O(1) | O(log n) | O(log n) | O(1) | Aralık her adımda yarıya iner. |
| Exponential | O(1) | O(log n) | O(log n) | O(1) | O(log(p+1)) ile konuma duyarlı aralık. |
| Fibonacci search | O(log n) | O(log n) | O(log n) | O(1) | Önce Fibonacci üçlüsü hazırlanır. |
| Fibonacci (recursive) | O(φᶠ) | O(φᶠ) | O(φᶠ) | O(f) | Aynı alt problemler yeniden çağrılır. |
| Fibonacci (iterative / memo) | O(f) | O(f) | O(f) | O(1) / O(f) | Her Fibonacci değeri bir kez hesaplanır. |

Çalışma dizileri doğrusal ve kayıt türü açısından homojendir. Bağlı listeye göre O(1) indeks erişimi sağlar. Counting sabit sayaçları doğrudan seviyeden seçer. Bucket dinamik alt listelerle boş yuva ayırmadan kayıt toplar. Fibonacci memoization, sayısal anahtar ve sonuçları dinamik sözlükte tutarak tekrarlı hesapları önler.

\* Quick sort için rastgele pivot. ** Bucket sort için yaklaşık uniform anahtarlar.

## 5 Sıralama deneyleri

![Şekil 1. Aynı rastgele girdinin farklı boyutlarında sıralama süresi. Eksenler logaritmiktir.](rapor-gorselleri/01-siralama-buyumesi.png)

*Şekil 1. Aynı rastgele girdinin farklı boyutlarında sıralama süresi. Eksenler logaritmiktir.*

| İş ve kayıt sayısı | Seçim ve süre (s) | Diğer medyan süreler (s) |
| --- | --- | --- |
| Triyaj / 600 | Counting 0,0001 | Merge 0,0016 / Insertion 0,0094 |
| Hasta kimliği / 100.000 | Radix 0,5583 | Merge 0,6694 / Quick 0,5822 |
| Sonuç değeri / 300.000 | Bucket 0,3191 | Merge 1,7256 / Quick 1,8061 |
| Zaman / 300.000 | Insertion 0,0793 | Simplified Tim 0,3210 / Merge 0,2398 / Python Tim baseline 0,0348 |
| Test ve değer / 300.000 | Merge 2,6035 | Quick 2,5748 / Simplified Tim 2,9607 |

Counting küçük seviye aralığında FIFO sırasını korudu. Kimlikleri radix'te bir kez sayıya çevirdik. 11 hane geçişiyle 0,5583 s sürdü. Merge bu uygulamada anahtarı karşılaştırma sırasında hesaplıyor ve 0,6694 s sürdü. Big O, tek bir boyutta geçen saniyeyi vermez. Bucket değer dağılımından yararlandı. Test ve değer işinde merge, eşit anahtarlı kayıtların sırasını koruduğu için seçildi. Quick ölçümü bu işte biraz daha kısaydı.

Insertion'ın en kötü maliyeti O(n²). Yaklaşık sıralı zaman damgalarında az sayıda kayıt kaydırdığı için ölçüm 0,0793 s, merge ölçümü 0,2398 s oldu.

Sıralı 5.000 anahtarda ilk pivot 4.999 bölme derinliği ve 0,5594 s, rastgele pivot 29 derinlik ve 0,0070 s üretti. Küçük dal çağrıyla, büyük dal döngüyle işlendiği için bölme yapan çağrılarda yığın derinliği sırasıyla 1 ve 8 kaldı. Comb oranları 1,1 / 1,3 / 2,0 için 680.408 / 356.731 / 57.704.246 karşılaştırma sayıldı.

900 sonuçta zaman sırası üzerine test kodu sıralaması uyguladık. Selection, quick ve comb eşit kod gruplarında bitişik zaman terslikleri üretti. Diğer yedi yöntem bu sınamada kararlı çıktı verdi.

## 5 Arama deneyleri

![Şekil 2. 300.000 sonuç kimliğinden seçilen aynı 10.000 hedef için anahtar karşılaştırmaları.](rapor-gorselleri/02-arama-karsilastirmasi.png)

*Şekil 2. 300.000 sonuç kimliğinden seçilen aynı 10.000 hedef için anahtar karşılaştırmaları.*

| Yöntem | Anahtar karşılaştırması | Medyan süre (s) |
| --- | --- | --- |
| Linear | 1.501.788.792 | 64,1514 |
| Jump | 5.503.264 | 0,4978 |
| Binary | 335.224 | 0,0360 |
| Exponential | 671.086 | 0,0686 |
| Fibonacci | 348.828 | 0,0554 |

Anahtara uygulanan her eşitlik ve sıralama karşılaştırması ayrı sayıldı. MonitorLog sınırını aşan erişim süreye dahildir. O adımda anahtar karşılaştırması yapılmaz. Binary en az karşılaştırmayı yaptı. Exponential 1, 2, 4, 8 gibi konumlarla üst sınırı bulup aralığı daraltır. Jump, yaklaşık √n kayıtlık blokların sonuna bakarak aday bloğu seçer.

Tek sorgu ve sırasız girdi varsa lineer tarama hemen başlayabilir. Tekrarlı sorguda bir kez sıralamak ve sonra binary kullanmak toplam maliyeti azaltabilir. Python Tim sort doğal koşuları tanıyarak kısmen sıralı veride daha az birleştirme yapabilir. Eşit anahtarlar geliş sırasını korur. Projedeki sürüm sabit 32'lik dizilerle başlar. Yerleşik ölçüm tabanı C'de çalıştığı için Python döngüsü maliyeti de farklıdır.

### Fibonacci sayısının hesaplanması

| F(28) yöntemi | Medyan (µs) |
| --- | --- |
| Recursive | 45.222,75 |
| Iterative | 1,40 |
| Memoized | 6,69 |

300.000 kaydı kapsayan ilk Fibonacci sayısı F(28) = 317.811. Üç sürüm bu değeri verdi. Düz özyinelemeli sürüm aynı alt problemleri yeniden hesapladı. Memoization ara değerleri sakladı. İteratif sürümün iki ardışık değeri tutması yeterli oldu.

## 6 Temas çiftlerinden test listesine geç

`6-temas-kumeleri.py`

contacts.csv dosyasındaki kimlikleri önce 0'dan başlayan indekslere çevirdik. Her temasın iki ucunu union işlemiyle birleştirdik. infected.txt dosyasındaki kişilerin köklerini bulup aynı kökü paylaşanları test listesine aldık. Listeyi en düşük medyanı veren union-find sürümünden çıkardık. 5. adımın counting sort'u temasları 1–30 gün aralığına ayırdı. Böylece aynı bağlantıları ay sonunu beklemeden her gün yeniden sayabildik.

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

Quick Find doğrusal, sabit boyutlu ve homojen etiket dizisi tutar. İki etiketi okumak O(1), farklı grupları birleştirmek tüm diziyi taradığı için O(N) sürer. Quick Union ve ağırlıklı sürüm, doğrusal olmayan ormanı sabit boyutlu ve homojen ebeveyn dizisinde temsil eder. Ağırlıklı sürüm ikinci diziyle küçük ağacı büyüğe bağlar. Kök aramasında düğümü iki seviye yukarı bağlamak sonraki yolları kısaltır. Bu sayede etiketleri baştan yazma işi ortadan kalkar.

Bileşen, kimlerin birbiriyle bağlantılı olduğunu verir. Temasın hangi kişiler üzerinden gerçekleştiğini göstermek için özgün kenarlardan bir komşuluk listesi oluşturup BFS sırasında önceki düğümleri saklamak gerekir.

\* Ortalama sayımda uygun hash dağılımı ve ağırlıklı temsil varsayılır.

## 6 Ay sonu küme sonuçları

![Şekil 3. Aynı kişi haritası üzerinde temas sayılarına göre union-find medyanları.](rapor-gorselleri/03-union-find-sureleri.png)

*Şekil 3. Aynı kişi haritası üzerinde temas sayılarına göre union-find medyanları.*

Tam kümede Quick Find 6.146,23 ms, Quick Union 14,37 ms ve ağırlıklı Quick Union 5,93 ms sürdü. 2.000 ve 4.000 temaslık öneklerde düz Quick Union öndeydi. Kısa kök yollarında boy ve ebeveyn güncellemelerinin maliyeti ölçümü etkiliyor. Tam veri üzerinde daha kısa yolların kazancı öne çıktı ve test listesini ağırlıklı sürümle çıkardık.

![Şekil 4. Gün sonu test listesi. Kesikli çizgi iki indeks vakanın ilk birleştiği günü gösterir.](rapor-gorselleri/04-gunluk-test-listesi.png)

*Şekil 4. Gün sonu test listesi. Kesikli çizgi iki indeks vakanın ilk birleştiği günü gösterir.*

İlk ortak bileşen 24. gün sonunda oluştu. Ay sonunda 14.681 kişi 1.642 kümeye ayrıldı. En büyük kümede 9.406 kişi vardı. İndeks vakaların kümeleri birleşik olarak sayıldığında test listesi 9.408 kişiydi.

## 7 Aday hatlardan kampüs ağına geç

`7-kampus-ve-organizasyon.py`

campus_links.csv içindeki hatları Kruskal için 5. adımın merge sort'uyla maliyete göre sıraladık. Bir hattın iki ucu 6. adımın union-find yapısında aynı köke çıkıyorsa hattı elemek döngüyü önledi. Prim, Data Center'dan başlayarak ağaca en düşük maliyetle eklenebilecek binayı satır taramasıyla buldu.

İki yöntem 23 hat ve 4.515 bin TL toplam maliyet verdi. Bütün aday hatlara göre 29.232 bin TL tasarruf edildi. Simetrik matrisin alt üçgeninde 576 yerine 300 hücre tuttuk. Kapsayıcı belleği 6.200 bayttan 2.520 bayta indi ve 3.680 bayt tasarruf ettik. Sıfır tabanlı i ≥ j için indeks i(i+1)/2 + j.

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
| Özyinelemeli yönetici sayımı | O(t) | O(t) | O(t) | O(t) üst sınır | Alt ağaçtaki her düğüme bir kez uğranır. |
| Sol çocuk–sağ kardeş | O(n) | O(n) | O(n) | O(n) | Her düğüm için bir ikili düğüm. |
| DFS / BFS | O(n) | O(n) | O(n) | O(h) / O(w) + çıktı | Üç DFS sırası ve seviye taraması. |
| Mirror / şekil / tür | O(n) | O(n) | O(n) | O(n) üst sınır | Bağ değişimi veya tüm düğüm koşulları. |

Graf doğrusal olmayan ve ağırlıklıdır. Dinamik, heterojen kenar listesi Kruskal'a yalnız adayları verir. Sabit boyutlu ve homojen matris Prim'e her çift için doğrudan erişim sağlar. Sıradan kenar listesinde bir çiftin maliyetini aramak tarama gerektirir. Her aday kenar için DFS/BFS ile döngü kontrolü yapmak O(EV) maliyete çıkabilir. Yoğun 2.000 binalı graf için matrisli Prim O(V²), kenar sıralayan Kruskal O(V² log V) çalışır.

Organizasyon ağaçları doğrusal olmayan, dinamik ve heterojen alanlıdır. Düz bir satır listesinde yöneticinin ekibini bulmak tarama ister. İlk çocuk sol, sonraki kardeş sağ bağlantıya geçti. Pre-order yöneticiyi ekibinden önce okur. Tam veride kök yalnız sol çocuk taşır, bu yüzden full ve perfect kontrolleri False çıktı. Sağ yuva boşken sonraki seviyelerde düğümler vardır ve kökün alt ağaç yüksekliklerinin farkı 16 kenardır. Complete ve balanced da False çıktı. İki aynalama ilk bağlantıları geri getirdi.

\* Kimlik tablosu için beklenen hash dağılımı varsayılır.

## 8 Reçetelerden ve ziyaretlerden son tablolara geç

`8-eczane-ve-veri.py`

Reçeteleri hasta × ilaç matrisine çevirdik. Doz adetlerini fiyat vektörüyle çarpıp günlük maliyeti, matrisi transpoze edip sütunları toplayarak stok ihtiyacını aldık. Acil ek doz matrisi eklendiğinde hangi hastaların sentetik günlük maliyetinin değiştiğini notebook'ta gösterdik.

Tam örnekte 60.000 hücrenin 6.098'i doluydu. Dense kapsayıcıları 674.040 bayt, COO kapsayıcıları 492.136 bayt tuttu. Kapsayıcı hesabı paylaşılan sayı nesnelerini içermez. Dense, sabit boyutlu ve homojen bir sayısal matristir. Her hücreye doğrudan erişim sağlar. COO doğrusal ve dinamik bir listedir, aynı tür sayısal üçlülerle yalnız dolu hücreleri sakladığı için bu örnekte daha az yer kapladı.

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

6 ve 8 saat için Öklid ile EBOB 2, EKOK 24 çıktı. Aynı sentetik gün içinde yalnız 00:00 birlikte gelir. İki işaretçi sıralı ziyaret dizilerinde sabit ek alan kullanır. Set yöntemi ikinci liste için dinamik bir hash tablosu kurar. Her iki gösterim de aynı tür hasta kimliklerini tutar. Sıralı ziyaret dizileri doğrusal, gün başına oluşturulur ve ileri taramaya uygundur. İkisi aynı 159 hastayı verdi. Medyanlar sırasıyla 0,98 ms ve 0,27 ms oldu.

Sıfırları sona taşırken dolu slotların sırası korundu. Caesar örneğinde şifreli adları ayrı bir CSV'ye yazıp 26 anahtarı denedik. Anahtar uzayı küçük ve harf sıklığı korunuyor. Bu iki nedenle gerçek kayıtlar için güvenlik sağlamaz. Son taramada sentetik örneklerde her başlangıç için 6 ve 8 karakterlik ters tamamlayıcı pencereler denetlendi.

\* Hash için beklenen dağılım varsayılır. Küme yöntemi en kötü durumda çakışmalardan etkilenir.

## 9 Çıktıları sakla ve ölçümleri tekrar et

Notebook'un sonunda cikti/ozet.csv oluşur. Numaralı ayrıntı CSV'leri ve gün sonu temas grafiği, her sonucun hangi kod adımından geldiğini izlemeyi sağlar. Terminal menüsünde modül seçmek için calistir.py, tam ölçümleri yeniden almak için 9-olcumler.py kullanılır.
