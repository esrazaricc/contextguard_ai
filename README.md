# ContextGuard AI

**ContextGuard AI**, endüstriyel tesisler, akıllı depolar, lojistik merkezler ve havalimanı apronları gibi iş makineleri ile yayaların bir arada çalıştığı dinamik operasyonel alanlarda yakınlık risklerini analiz etmek için geliştirilmiş yapay zeka tabanlı bir video analiz prototipidir.

Sistem; forklift, personel ve endüstriyel araç gibi nesneleri video üzerinden tespit eder, nesneler arasındaki piksel tabanlı mesafeyi hesaplar ve belirlenen eşik değerin altına düşen durumlarda kritik risk uyarısı üretir.

Bu proje, iş sağlığı ve güvenliği alanında yapay zeka destekli görsel analiz yaklaşımını göstermek amacıyla hazırlanmış bir **MVP / Proof of Concept** çalışmasıdır.

---

## Demo Görselleri

Aşağıdaki görsellerde farklı eşik değerleri kullanılarak sistemin nasıl tepki verdiği incelenmiştir.

### Eşik Değeri: 50 px

Düşük eşik değerinde sistem yalnızca personel ve iş makinesi birbirine çok yaklaştığında kritik uyarı üretir.

![Eşik 50](assets/esik50.png)

---

### Eşik Değeri: 100 px

100 px eşik değerinde sistem daha erken uyarı vermeye başlar. Bu değer, yakın temas öncesi riskli durumları gözlemlemek için kullanılmıştır.

![Eşik 100](assets/esik100.png)

---

### Eşik Değeri: 350 px

350 px eşik değerinde sistem daha hassas davranır ve daha geniş bir alanı riskli kabul eder. Bu durum, sistemin farklı eşik değerlerinde nasıl tepki verdiğini gözlemlemek için kullanılmıştır.

![Eşik 350](assets/esik350.png)

---

### Personel Algılanmayan Senaryo

Bu senaryoda personel algılanmadığında sistemin davranışı incelenmiştir. Bu test, nesne tespit başarısının risk üretimi üzerindeki etkisini görmek amacıyla eklenmiştir.

![Personel Algılanmayan Senaryo](assets/noneperson.png)

---

## Projenin Amacı

Endüstriyel alanlarda forklift, endüstriyel araç ve personelin aynı sahayı paylaşması ciddi iş sağlığı ve güvenliği riskleri oluşturabilir. Bu projede amaç, kamera görüntüsü üzerinden bu nesneleri algılayarak yakınlık durumlarını otomatik şekilde analiz etmek ve kritik mesafe durumlarını görünür hale getirmektir.

Sistem temel olarak şu soruya cevap arar:

> Bir iş makinesi ile personel tehlikeli yakınlık sınırına girdi mi?

---

## Temel Özellikler

- Video dosyası üzerinden analiz yapma
- YOLO-World tabanlı nesne tespiti
- Prompt ile aranacak nesneleri belirleme
- Forklift, personel ve endüstriyel araç tespiti
- Piksel tabanlı mesafe hesaplama
- Ayarlanabilir uzamsal tehlike eşiği
- Ayarlanabilir model güven skoru
- Kritik durumlarda canlı risk logu oluşturma
- Görüntü üzerinde kutu, çizgi ve mesafe gösterimi
- Kuş bakışı / top-down risk haritası
- Farklı eşik değerlerinde sistem tepkisini gözlemleme

---

## Kullanılan Teknolojiler

- Python
- Streamlit
- OpenCV
- Ultralytics YOLO-World
- NumPy
- yt-dlp

---

## Proje Yapısı

```text
contextguard_ai/
│
├── app.py
├── download_test_videos.py
├── requirements.txt
├── README.md
│
└── assets/
    ├── esik50.png
    ├── esik100.png
    ├── esik350.png
    └── noneperson.png
```

---

## Kurulum

Projeyi bilgisayarınıza indirin:

```bash
git clone https://github.com/kullanici-adin/contextguard-ai.git
cd contextguard-ai
```

Gerekli Python kütüphanelerini yükleyin:

```bash
pip install -r requirements.txt
```

Uygulamayı başlatın:

```bash
streamlit run app.py
```

---

## requirements.txt

Projede kullanılan temel kütüphaneler:

```txt
streamlit
opencv-python
ultralytics
numpy
yt-dlp
```

---

## Kullanım

1. Uygulamayı başlatın.
2. Sol panelden `.mp4` formatında bir test videosu yükleyin.
3. Aranacak nesneleri prompt alanına yazın.

Örnek prompt:

```text
forklift, person, industrial truck
```

4. Uzamsal tehlike eşiğini piksel cinsinden ayarlayın.
5. Model güven skorunu belirleyin.
6. **Canlı Akışı Başlat** butonuna basın.
7. Sistem, tespit edilen nesneler arasındaki mesafeyi analiz eder.
8. Kritik mesafe durumlarında risk log paneline uyarı kaydı eklenir.

---

## Risk Analiz Mantığı

Sistem, video karesi üzerinde tespit edilen personel ve iş makinesi nesnelerinin merkez noktalarını hesaplar. Daha sonra bu merkez noktaları arasındaki piksel mesafesi ölçülür.

Risk kararı şu mantıkla verilir:

```text
Eğer personel ile araç arasındaki mesafe < belirlenen eşik değeri
→ CRITICAL risk logu oluşturulur.
```

Örnek risk logu:

```text
CRITICAL — INDUSTRIAL TRUCK #1 ile Personel #2 kritik sınırda!
Mesafe: 163px
```

---

## Eşik Değeri Deneyleri

Bu projede farklı uzamsal tehlike eşikleri denenerek sistemin nasıl tepki verdiği incelenmiştir.

Eşik değeri düştüğünde sistem yalnızca çok yakın durumlarda alarm üretir. Eşik değeri yükseldiğinde ise daha uzak mesafeler de riskli kabul edilir.

Bu deneylerde kullanılan eşik değerleri:

| Eşik Değeri | Sistem Davranışı |
|---|---|
| 50 px | Yalnızca çok yakın durumlarda kritik uyarı üretir. |
| 100 px | Yakın temas öncesi durumları daha erken yakalar. |
| 350 px | Daha geniş alanı riskli kabul eder. |
| Personel yok | Personel tespiti olmadığında sistem davranışı gözlemlenir. |

---

## Test Videosu İndirme

Projede test amaçlı videolar kullanılabilir. Video indirme işlemi için `download_test_videos.py` dosyası kullanılabilir.

```bash
python download_test_videos.py
```





## Lisans

Bu proje araştırma, prototipleme ve portföy sunumu amacıyla paylaşılmıştır. Kullanım koşulları için ayrıca bir lisans dosyası eklenebilir.
