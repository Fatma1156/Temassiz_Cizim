import cv2                                # Görüntü işleme ve kameradan görüntü almak için.
import numpy as np                        # Matris işlemleri ve koordinat hesaplama.
import tkinter as tk                      # Ana pencere ve buton arayüzü.
from tkinter import colorchooser          # Renk seçme penceresi.
from tkinter import filedialog            # Dosya seçme (PDF seçme) penceresi.
from PIL import Image, ImageTk            # Resimleri arayüze uygun formata çevirme. ###pillow
import fitz                               # PDF dosyaları üzerinde işlem yapabilmek için.   ###PyMuPDF
from el_takip_modulu import ElTakipModulu # El ve parmak hareketlerini analiz etme.
from cizim_modulu import CizimModulu      # Ekrana çizgi çizme işlemlerini yönetme.

class TemassizSunumApp:
    def __init__(self, window):
        self.window = window
        self.window.title("Sayısal Görüntü İşleme Final Projesi")
        
        # Ekran ve Pencere Ayarları
        sw, sh = self.window.winfo_screenwidth(), self.window.winfo_screenheight()  # Bilgisayarın ekran boyutunu öğrenir.
        self.ww, self.wh = int(sw * 0.95), int(sh * 0.85)   # Pencereyi ekranın %95'i kadar boyutlandırır.
        self.window.geometry(f"{self.ww}x{self.wh}")        # Hesaplanan boyutları pencereye uygular.
        self.window.configure(bg="#1a1a1a")               # Arka planı koyu gri yapar.

        # Modüller 
        self.el_takip = ElTakipModulu()  # modülü başlatır.
        self.cizim = CizimModulu()       # modülü başlatır.
        self.cap = cv2.VideoCapture(0)   # Bilgisayarın kamerasını kullanıma açar.
        
        # Değişkenler
        self.sidebar_w = 240                           # Sol taraftaki menü panelinin genişliğini belirler.
        self.canvas_w = self.ww - self.sidebar_w - 40  # Çizim yapılacak alanın genişliğini hesaplar.
        self.canvas_h = self.wh - 60                   # Çizim yapılacak alanın yüksekliğini hesaplar.
        self.color = (255, 0, 0) # BGR Mavi            # İlk çizim rengini Mavi (BGR formatında) olarak ayarlar.
        self.cizim_modu_aktif = False                  # Başlangıçta çizim modunu kapalı tutar.
        self.all_strokes = []                          # Kaydedilen tüm çizgileri tutacak boş liste.
        self.current_stroke_points = []                # O an çizilen çizginin noktalarını tutan liste.
        self.pdf_doc = None                            # Henüz PDF yüklenmediği için boş bırakır.
        self.current_page = 0                          # PDF başlangıç sayfasını 0 (ilk sayfa) yapar.
        
        # Koordinat Haritalama (Sola erişim çözümü)
        self.map_x_min, self.map_x_max = 0.15, 0.85   # Kameradaki el hareket alanının yatay sınırları.
        self.map_y_min, self.map_y_max = 0.20, 0.80   # Kameradaki el hareket alanının dikey sınırları.
                                                      # Küçük bir alan içinde el hareketleriyle tüm ekranı tarayabilmek için

        self.setup_ui()                               # Butonları ve panelleri ekrana yerleştirir.
        self.create_welcome_screen()                  # Ekrana başlangıçtaki karşılama yazısını basar.
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)   # Çarpıya basınca kamerayı kapatmasını sağlar.
        self.update()    # Kamera görüntüsünü sürekli güncelleyen ana döngüyü başlatır.

    def setup_ui(self):
        # Yan Panel (Sidebar)
        self.sidebar = tk.Frame(self.window, bg="#2c3e50", width=self.sidebar_w)   # Sol taraf için koyu renkli bir dikey panel oluşturur.
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)   # Paneli pencerenin soluna yerleştirir ve aşağı doğru tam doldurur.
        self.sidebar.pack_propagate(False)   # Panelin boyutunun içindeki butonlara göre değişmesini engellemektedir (sabit tutar).

        tk.Label(self.sidebar, text="KONTROL PANELİ", fg="white", bg="#2c3e50", font=("Arial", 12, "bold")).pack(pady=15) # Panel başlığını ekler.
        
        self.btn_mode = tk.Button(self.sidebar, text="ÇİZİM: KAPALI", command=self.toggle_draw_mode,  # Çizim modunu açıp kapatan buton
                                 bg="#e67e22", fg="white", font=("Arial", 10, "bold"), height=2)
        self.btn_mode.pack(pady=5, padx=10, fill=tk.X)  # Butonu ekler ve yatayda (X ekseni) paneli kaplamasını sağlar.

        # PDF Yükleme Butonu 
        tk.Button(self.sidebar, text="PDF YÜKLE", command=self.load_pdf, bg="#27ae60", fg="white").pack(pady=5, padx=10, fill=tk.X)
        
        # Sayfa Değiştirme Paneli (İleri/Geri butonlarını yan yana tutmak için küçük bir çerçeve)
        p_frame = tk.Frame(self.sidebar, bg="#2c3e50")
        p_frame.pack(pady=10)
        tk.Button(p_frame, text="<", command=self.prev_page, width=4).pack(side=tk.LEFT, padx=2)
        self.lbl_page = tk.Label(p_frame, text="0 / 0", bg="#2c3e50", fg="white")
        self.lbl_page.pack(side=tk.LEFT, padx=5)
        tk.Button(p_frame, text=">", command=self.next_page, width=4).pack(side=tk.LEFT, padx=2)

        # Çizgi kalınlığını ayarlayan kaydırma çubuğu
        self.scale = tk.Scale(self.sidebar, from_=1, to=20, orient=tk.HORIZONTAL, bg="#2c3e50", fg="white", label="Kalınlık")
        self.scale.set(5)
        self.scale.pack(pady=10, padx=10, fill=tk.X)
        
        # Renk seçme ve ekranı temizleme butonları
        tk.Button(self.sidebar, text="RENK SEÇ", command=self.choose_color, bg="#3498db", fg="white").pack(pady=5, padx=10, fill=tk.X)
        tk.Button(self.sidebar, text="TEMİZLE", command=self.clear_canvas, bg="#c0392b", fg="white").pack(pady=20, padx=10, fill=tk.X)

        # Kamera ve Çizimlerin Gösterileceği Ana Alan
        ######## Dinamik Arayüz Entegrasyonu (GUI Integration)
        self.display_label = tk.Label(self.window, bg="black", bd=0)
        self.display_label.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)

    def create_welcome_screen(self):
        base = np.zeros((self.canvas_h, self.canvas_w, 3), dtype=np.uint8)   # canvas_h ve canvas_w boyutlarında siyah bir matris (boş resim) oluşturur.
        cv2.rectangle(base, (0,0), (self.canvas_w, self.canvas_h), (25, 20, 15), -1) # Tüm ekranı çok koyu lacivert/gri bir renkle doldurur
        font = cv2.FONT_HERSHEY_TRIPLEX  # Yazı tipini belirler.
        t1, t2 = "SAYISAL GORUNTU ISLEME FINAL PROJESI", "EKRANA TEMASSIZ CIZGI CIZME UYGULAMASI"
        sz1 = cv2.getTextSize(t1, font, 0.8, 2)[0]   # Yazıların boyutlarını hesaplar 
        sz2 = cv2.getTextSize(t2, font, 0.6, 1)[0]   # (ortalamak için gereklidir).
        cv2.putText(base, t1, ((self.canvas_w-sz1[0])//2, 50), font, 0.8, (255, 255, 255), 2, cv2.LINE_AA)  # Ana başlığı ekranın üst-orta kısmına beyaz (255, 255, 255) olarak yazar.
        cv2.putText(base, t2, ((self.canvas_w-sz2[0])//2, 85), font, 0.6, (0, 180, 255), 1, cv2.LINE_AA) # Alt başlığı mavi tonda (0, 180, 255) merkeze yazar.
        cv2.line(base, (50, 105), (self.canvas_w-50, 105), (60, 60, 60), 1)  # Yazıların altına ince, koyu renkli bir ayraç çizgisi çeker.
        self.bg_original = base     # Hazırlanan bu ekranı ana arka plan olarak saklar.
        self.paintWindow = self.bg_original.copy()   # Çizimlerin yapılacağı kopyayı oluşturur.

    def load_pdf(self):  # Bilgisayardaki dosyalar arasından bir PDF seçmeyi sağlar.
        path = filedialog.askopenfilename(filetypes=[("PDF Dosyası", "*.pdf")])  # Dosya gezginini açar ve sadece .pdf uzantılı dosyaları gösterir.
        if path:    # Eğer bir dosya seçildiyse:
            self.pdf_doc = fitz.open(path)   # PyMuPDF (fitz) ile PDF dosyasını açar.
            self.current_page = 0            # Sayfayı en başa (0. indeks) sarar.
            self.render_pdf_page()           # İlk sayfayı ekrana çizdirir.

    def render_pdf_page(self):  # Seçilen PDF sayfasını üzerine çizim yapılabilecek bir resme dönüştürür.
        if self.pdf_doc:   # Eğer yüklü bir PDF varsa:
            page = self.pdf_doc.load_page(self.current_page)  # İstenen sayfayı hafızaya alır.
            ######## PDF'den Görüntüye Dönüştürme (PDF Rendering)
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # Sayfayı 2x2 oranında (yüksek kalite) bir resme (pixmap) çevirir.
            img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)  # Resim verisini (bytes) numpy dizisine (matris) dönüştürür.
            ###### RGB-BGR Renk Uzayı Dönüşümü
            img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)  # PDF'den gelen RGB renk formatını OpenCV'nin kullandığı BGR formatına çevirir.
            self.bg_original = cv2.resize(img, (self.canvas_w, self.canvas_h))   # Resmi uygulamanın çizim alanı boyutlarına tam sığacak şekilde yeniden boyutlandırır.
            self.lbl_page.config(text=f"{self.current_page + 1} / {len(self.pdf_doc)}")  # Arayüzdeki sayfa numarası bilgisini (Örn: 1 / 10) günceller.
            self.clear_canvas()  # Yeni sayfaya geçerken eski çizimleri temizler.

    def toggle_draw_mode(self): 
        self.cizim_modu_aktif = not self.cizim_modu_aktif   # Çizim modunun durumu (Açıksa kapatır, kapalıysa açar).
        self.btn_mode.config(text="ÇİZİM: AÇIK" if self.cizim_modu_aktif else "ÇİZİM: KAPALI", 
                             bg="#2ecc71" if self.cizim_modu_aktif else "#e67e22") 
        # Butonun metnini ve rengini (Açık: Yeşil, Kapalı: Turuncu) duruma göre günceller.

    def choose_color(self):
        c = colorchooser.askcolor()[1]   # İşletim sisteminin renk seçme penceresini açar ve seçilen rengi alır.
        if c:
            r, g, b = int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)   # Hex formatındaki rengi (#RRGGBB) parçalar ve tamsayıya çevirir.
            ####### RGB-BGR Renk Uzayı Dönüşümü
            self.color = (b, g, r)  # OpenCV BGR formatını kullandığı için renkleri Mavi-Yeşil-Kırmızı sırasıyla kaydeder.

    def clear_canvas(self):    
        self.paintWindow = self.bg_original.copy()  # Çizim penceresini orijinal arka planın (PDF veya karşılama ekranı) üzerine sıfırlar.
        self.all_strokes = []            # Kaydedilmiş tüm çizgi verilerini (vuruşları) 
        self.current_stroke_points = []  # ve mevcut noktaları siler.

    def prev_page(self):   # Eğer bir PDF yüklüyse ve ilk sayfada değilsek bir önceki sayfaya geçer.
        if self.pdf_doc and self.current_page > 0:
            self.current_page -= 1; self.render_pdf_page()

    def next_page(self):  # Eğer bir PDF yüklüyse ve son sayfada değilsek bir sonraki sayfaya geçer.
        if self.pdf_doc and self.current_page < len(self.pdf_doc)-1:
            self.current_page += 1; self.render_pdf_page()

    def on_closing(self):  
        if self.cap.isOpened(): self.cap.release()  # Uygulama kapatılırken kamerayı serbest bırakır (donanım hatasını önler).
        self.window.destroy()  # Tkinter penceresini tamamen kapatır.

    def update(self): 
        ret, frame = self.cap.read()    # Kameradan bir kare görüntü alır.
        if ret:
            #########Görüntü Önişleme ve Ayna Etkisi (Image Flipping)
            frame = cv2.flip(frame, 1)   # Görüntüyü yatayda aynalar (sağ-sol karışıklığını önler).
            el = self.el_takip.el_tespit_et(frame) # Görüntüdeki eli ve parmakları analiz eder.
            ########Katmanlı Görüntü Birleştirme ve Arayüz Bindirme
            display_canvas = self.bg_original.copy()  # Temiz arka planın bir kopyasını oluşturur.
            self.cizim.cizim_yap(display_canvas, self.all_strokes)  # Kaydedilmiş eski çizgileri ekrana çizer.

            if el['tespit_edildi']:
                raw_x, raw_y = el['coords']  # Elin kameradaki ham koordinatlarını alır.
                # Koordinat Haritalama: Kamera koordinatlarını uygulama ekranı boyutuna oranlar.)
                ######Dinamik Koordinat Haritalama (Interpolation)
                screen_x = int(np.interp(raw_x, [self.map_x_min, self.map_x_max], [0, self.canvas_w])) 
                screen_y = int(np.interp(raw_y, [self.map_y_min, self.map_y_max], [0, self.canvas_h]))
                # Koordinatların ekran dışına taşmasını engeller.
                pos = (np.clip(screen_x, 0, self.canvas_w), np.clip(screen_y, 0, self.canvas_h))


                # --- ÇİZİM KONTROLÜ ---
                # Çizim modu açıksa VE işaret parmağı havadaysa çizim yapar.
                # İşaret parmağı (1) açık, diğerleri (2:) kapalı kontrolü
                ######Jest Tanıma ve Baş Parmak Kilidi (Gesture Control)  
                if self.cizim_modu_aktif and el['parmaklar'][1] == 1 and sum(el['parmaklar'][2:]) == 0:
                    self.current_stroke_points.append(pos) # Yeni noktayı mevcut çizgiye ekler.
                    # O anki canlı çizgiyi ekrana çizer.
                    self.cizim.cizim_yap(display_canvas, [{'points': self.current_stroke_points, 'color': self.color, 'thickness': self.scale.get()}])
                    ###########33Katmanlı Görüntü Birleştirme ve Arayüz Bindirme
                    cv2.circle(display_canvas, pos, 5, (0, 255, 0), -1)  # İmleci yeşil (çiziyor) yapar.
                else:  
                    if len(self.current_stroke_points) > 1: # Parmak kapandıysa mevcut çizgiyi bitirip ana listeye kaydeder.
                        self.all_strokes.append({'points': list(self.current_stroke_points), 'color': self.color, 'thickness': self.scale.get()})
                    self.current_stroke_points = [] # Nokta listesini bir sonraki çizgi için sıfırlar.
                    cv2.circle(display_canvas, pos, 5, (0, 0, 255), 2)  # İmleci kırmızı (beklemede) yapar.
            else:
                if len(self.current_stroke_points) > 1:  # El ekrandan çıktıysa yarım kalan çizgiyi kaydeder ve listeyi temizler.
                    self.all_strokes.append({'points': list(self.current_stroke_points), 'color': self.color, 'thickness': self.scale.get()})
                self.current_stroke_points = []

            # Görüntüyü Tkinter'de gösterilebilmesi için format değiştirir (BGR -> RGB -> PhotoImage).
            img = Image.fromarray(cv2.cvtColor(display_canvas, cv2.COLOR_BGR2RGB))
            img_tk = ImageTk.PhotoImage(image=img)
            self.display_label.img_tk = img_tk
            self.display_label.configure(image=img_tk)
            ###### Dinamik Arayüz Entegrasyonu (GUI Integration)

        self.window.after(1, self.update) # Fonksiyonu 1 milisaniye sonra tekrar çağırarak canlı akış oluşturur.

if __name__ == "__main__":
    root = tk.Tk()                 # Tkinter'in temel pencere motorunu oluşturur.
    app = TemassizSunumApp(root)   # Tüm sınıfları ve mantığı bu pencereye yükler.
    root.mainloop()                # Pencereniyi kapatana kadar ekranda açık kalmasını sağlar.