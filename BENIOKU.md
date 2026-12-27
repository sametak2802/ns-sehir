# NS Şehir

TV'de tarayıcıdan açılan, telefonların kumanda olduğu özgün açık dünya aksiyon oyunu. Şehir, karakterler, görevler ve müzik bu oyuna özeldir.

- Oyun: `index.html` (GitHub Pages: Settings → Pages → main / root)
- Kaynak kod: `src/`, `index.src.html`. Derlemek için: `npm install && sh derle.sh`
- Grafik ayarı adresten de verilebilir: `?g=tv`, `?g=dusuk`, `?g=orta`, `?g=yuksek`
- TV açılışta kendini ölçer: ekran kartının gerçek hızına göre çözünürlük, görüş mesafesi ve kare hızı seçilir. Telefonda MENÜ > Görüntü ölçümü sayıları ekrana yazar, MENÜ > Grafik ile Otomatik / Daha akıcı / Daha net seçilir

- Ada `src/ada.js` içinde (köprü, çevre yolu, havalimanı, zirve yolu, köy, marina), şehir `src/sehir.js` içinde
- Doğu Yakası `src/dogu.js` içinde: geçit, Kızıltaş Çölü, Neon Vadi, nehir, Karaçam Ormanı, Ayna Gölü, gözlemevi. Tabela yazıları da orada çizilir
- Tekerlekler `src/jant.js` içinde kodla çizilir (eksen hep düz). Yeni araba eklenince `JANT` tablosuna satır ekle
- Çatılar: `kutuEkle(...).c` çatı yüksekliğidir; bu değer varsa üstüne inilir ve yürünür
- Telefondan gelen kamera dönüşü `src/bakis.js` içinde yumuşatılır: paketler zaman bilgisi taşır, gecikince son hızla devam eder
- Araç tablosu `src/arac.js`, araç şekilleri `varlik/arac2.bin`, dokuları `varlik/ar_*` (b: büyük, k: küçük, astc: TV için sıkıştırılmış)
- Gökyüzü `src/gok.js`: bulutlar `uretim/bulut.c` ile hesaplanıp `varlik/gok.*` dosyasına yazılır (kırmızı sabah, yeşil öğle, mavi akşam ışığı, alfa örtme)
- Palmiyeler `src/bitki.js`, sahil otelleri ve kafeler `src/otel.js`. Yeni eklenenler kendi rastgele dizisini kullanır, şehrin kalanı kaymaz
- Gölgeler: uzak harita `src/sehir.js`, oyuncunun çevresindeki keskin gölge `src/golge.js`, araç ve insan gölgesi `temel.js` içinde `yereGolge`. `?yg=0` keskin gölgeyi kapatır (hız karşılaştırmak için)
- Bisiklet ve göz hizası gidon `src/bisiklet.js`, savrulan kırıklar `src/kirik.js`, göz hizası kamera `dunya.js` içinde `gozKam`. Telefonda KAMERA, klavyede V
- Bina yüzeyleri Blender'da ışıklandırılıp dokuya yazıldı: `uretim/cephe_pisir.py`, sonra `kat2.py` ve `astc.py`. `uretim/` klasörü oyunda yüklenmez, resimleri yeniden üretmek içindir
- Araba kapıları: `src/kapi.js` her modelin kendi ön kapısını kaportadan keser (`src/kapi.json`, üreten `uretim/yan.py` ve `uretim/kapi.py`), menteşesinden açar. Spor arabada yukarı kalkar, otobüste kayar. İçeride koltuk, direksiyon ve torpido vardır
- Göz hizası (KAMERA): arabada şoför koltuğundan bakılır; direksiyon, eller ve hız göstergesi `src/kapi.js` içindeki kokpit bölümünde
- Tekneler `src/tekne.js`: sürat teknesi (Poyraz 28), balıkçı (Ekmek Teknesi) ve Selim'in yatı. Fiziği `tekneSur`, bağlı durdukları yerler `dunya.js` içinde `TKY`
- Ara sahneler `src/sinema.js` (kamera, altyazı, siyah bant, müzik); sahnelerin kendisi `src/gorev.js` içinde: `acilis`, `yatFilm`, `kraliceFilm`, `sonFilm`, `iskeleFilm`. Garaj seti `uretim/garaj.py` ile Blender'da ışıklandırıldı, `varlik/garaj.*`. `?film=0` açılış filmini atlar
- Görevler `src/gorev.js` içindeki `BOLUM` listesinde; kayıt görevin adına (`id`) göre tutulur, araya yeni görev eklenebilir. Telefonda GÖREV düğmesi listeyi açar
- Dükkân içleri: `uretim/vitrin.py` 12 odayı Blender'da çizer, `vitrin_paket.py` ile `varlik/vitrin.*` dosyasına toplanır. Oyunda camın arkası `temel.js` içindeki `vitrin()` ile derinlikli görünür; hangi dükkân olduğu tabelaya göre `sehir.js` içinde `vitrin(...)` ile seçilir
- Uzaktaki arabalar: `src/arac.js` içinde `uzakG` (orta ayrıntılı kaporta + sade tekerlek)
- Kalabalık: `src/insan.js` ve `src/halk.json`; uzaktaki insanlar tek çizimle basılır
- Helikopter: gaz yükseltir, fren alçaltır, kol yön verir. Sahilde, havalimanında, hastanenin ve Güneş Sarayı'nın çatısında, Hurda Pist'te durur. Havadayken İN'e iki kez basınca paraşütle atlanır

## Kullanılan açık lisanslı malzemeler

| Malzeme | Kaynak | Lisans |
|---|---|---|
| İnsan modelleri ve hareketleri (sadeleştirildi) | Microsoft Rocketbox Avatar Library | MIT |
| Binek, taksi, polis, klasik ve yarış arabaları (sadeleştirildi, rozet ve plakalar kaldırıldı) | NS Yarış oyunundaki Sketchfab modelleri: Evo, Ddiaz Design; Doğan, Andrasfi Games; diğerlerinin yapımcı adları NS Yarış'ta kayıtlı değil, eklenmeli | Evo: CC BY-NC-SA. Hiçbiri ticari kullanılamaz |
| Kamyonet, otobüs, ambulans (uyarlandı; Kayalık arazi aracı bu oyun için yeniden tasarlandı) | osrf/gazebo_models, Nathan Koenig | CC BY 3.0 |
| Spor araba (sadeleştirildi, logolar çıkarıldı) | Khronos glTF Sample Assets, Car Concept: Eric Chadwick, Darmstadt Graphics Group | CC BY 4.0 |
| Zemin ve duvar dokuları | ambientCG, OSM2World-default-style üzerinden | CC0 |
| Motor, lastik sesi | Kenney Starter Kit Racing; lastik: Landeplage | CC0 |
| Kaza ve sürtme sesleri (karıştırılıp uyarlandı) | Halleck, freesound.org; Stunt Rally (CryHam) üzerinden | CC BY 4.0 |
| Su sesleri | CGEffex ve JustinBW, freesound.org; Stunt Rally üzerinden | CC BY 4.0 |
| Yağmur sesi | jimsim, freesound.org; Stunt Rally üzerinden | CC BY 4.0 |
| Yazı tipleri | Anton, Source Sans 3 | SIL OFL |
| three.js, PeerJS, qrcode-generator | npm | MIT |

Bulutlar, bitkiler, bina cepheleri, sahil otelleri, bisiklet, tekerlekler, helikopterler, Palmira Adası, Doğu Yakası, köprüler, havalimanı, uçaklar, tekneler, tabelalar, reklamlar, binalar, silah sesleri ve radyo müzikleri bu oyun için üretildi.
