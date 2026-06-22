
# PROJE ADI : EKRANA ÇİZGİ ÇİZME UYGULAMASI (TEMASSIZ) 

# PROJE AMACI : 
Kullanıcıların fare veya dokunmatik ekran kullanmadan, yalnızca el hareketleriyle ekranda çizim yapabilmelerini sağlamaktır. Proje, bilgisayara bağlı bir kamera aracılığıyla el hareketlerini algılayarak, el hareketini dijital kalem olarak kullanır. Bu sayede eş zamanlı çizimler yapabilme imkanı sağlar. 

# KULLANILAN TEKNOLOJİLER
•	Python
•	OpenCV (Görüntü işleme)
•	Mediapipe (El takibi ve parmak algılama)
•	NumPy
•	Tkinter (Basit arayüz tasarımı)

# KULLANILAN KÜTÜPHANELER
•	cv2
•	NumPy
•	Deque (from collections)

# SİSTEM MİMARİSİ VE TASARIMI
Uygulama üç ana bileşenden oluşmaktadır:
1.	Kamera Girişi Modülü: Gerçek zamanlı görüntüyü alır.
2.	El Takip Modülü: Elimizi seçtiğimiz renk özelliğine göre tutup tespit eder.
3.	Çizim Modülü: Parmağın hareketine göre ekrana dinamik çizim yapar.


# UYGULAMA VE İŞLEVLER
•	El hareketiyle ekranda serbest çizim yapma
•	Renk seçenekleri(Temel renkler bulunacak)
•	Temizleme (silme) özelliği
•	Gerçek zamanlı el takibi ve parmak konum güncellemesi
•	Fare veya dokunmatik girdi olmadan tamamen temassız kontrol


# TEKNİKLER 
•	Renk Uzayı Dönüşümleri (Color Space Conversions)
•   Görüntü Aynalama (Image Flipping)
•   İskeletsel Takip ve Öznitelik Tespiti (Skeletal Tracking & Feature Detection)
•   Görüntü Eşikleme ve Maskeleme (Thresholding & Masking)
•   Doğrusal İnterpolasyon ve Yumuşatma (Linear Interpolation & Anti-aliasing)
•   Veri Filtreleme ve Yumuşatma (Data Smoothing)


# GELİŞTİRİLMEYE AÇIK YÖNLERİ
•	Online eğitim sistemlerine entegre etmek (ders anlatım sürecindeki verimliliği arttıracaktır.)
•	Kalem çeşitleri ve kalem kalınlığı seçme
•	Renk seçeneklerini çoğaltma ( veriseti ( dictionary) formatında renkleri çoğaltma)


## Gereksinimler

- Python 3.7 veya üzeri
- Web kamerası

## Kurulum

1. Gerekli kütüphaneleri yükleyin:
```bash
pip install -r requirements.txt