import sys
import pandas as pd
from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt, QPoint
from PyQt5.QtGui import QFont

class CarApp(QWidget):
    def __init__(self):
        super().__init__()
        self.veriyi_yukle()
        self.initUI()
        self.arac_ara() # İlk açılışta tüm veriyi listele

    def veriyi_yukle(self):
        dosya_yolu = r"C:\Users\Selcuk\Downloads\archive\turkey_used_cars.csv"
        try:
            # 1. Veriyi Oku (Farklı dil kodlamalarına karşı esnek)
            try:
                self.df = pd.read_csv(dosya_yolu, encoding='utf-8')
            except UnicodeDecodeError:
                self.df = pd.read_csv(dosya_yolu, encoding='ISO-8859-9')

            # 2. Sütun İsimlerini Ayarla
            self.df.columns = ['marka', 'model', 'motor', 'yil', 'km', 'renk', 'fiyat', 'sehir']
            
            # 3. VERİ TEMİZLEME MOTORU
            # Fiyat ve KM içindeki TL, nokta, boşluk gibi sayı olmayan her şeyi siler
            for col in ['fiyat', 'km']:
                self.df[col] = self.df[col].astype(str).str.replace(r'[^\d]', '', regex=True)
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce')

            # Yılı sayısal veriye çevir
            self.df['yil'] = pd.to_numeric(self.df['yil'], errors='coerce')
            
            # Metin bazlı sütunlardaki gereksiz boşlukları temizle
            metin_sutunlari = ['marka', 'model', 'motor', 'renk', 'sehir']
            for col in metin_sutunlari:
                self.df[col] = self.df[col].astype(str).str.strip()

            # Fiyatı ve markası boş/hatalı olan geçersiz satırları sil
            self.df = self.df.dropna(subset=['fiyat', 'marka']) 
            
        except FileNotFoundError:
            QMessageBox.critical(self, "Hata", f"Dosya bulunamadı!\nLütfen şu yolu kontrol et:\n{dosya_yolu}")
            sys.exit()
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Beklenmeyen bir veri hatası:\n{str(e)}")
            sys.exit()

    def initUI(self):
        # --- ANA PENCERE AYARLARI ---
        self.setWindowTitle("Bu Araba Kaç Para")
        self.setWindowFlags(Qt.FramelessWindowHint) # Çerçevesiz tasarım
        self.resize(1200, 800)
        self.setStyleSheet("background-color: #f0f2f5; font-family: 'Segoe UI'; font-size: 10pt;")

        # Sürükleme işlemi için pozisyon tutucu
        self.oldPos = self.pos()

        main_layout = QHBoxLayout(self)

        # ==========================================
        # SOL PANEL (FİLTRELER)
        # ==========================================
        left_frame = QFrame()
        left_frame.setFixedWidth(340)
        left_frame.setStyleSheet("background-color: white; border-radius: 10px;")
        left_layout = QVBoxLayout(left_frame)
        left_layout.setSpacing(12)

        # Üst Başlık ve Kapatma Butonu
        header_layout = QHBoxLayout()
        baslik = QLabel("FİLTRELEME")
        baslik.setFont(QFont("Segoe UI", 14, QFont.Bold))
        baslik.setStyleSheet("color: #1a1a1a;")
        
        kapat_btn = QPushButton("✕ Kapat")
        kapat_btn.setFixedSize(80, 30)
        kapat_btn.setStyleSheet("background-color: #ff4757; color: white; font-weight: bold; border-radius: 5px;")
        kapat_btn.clicked.connect(self.close)
        
        header_layout.addWidget(baslik)
        header_layout.addStretch()
        header_layout.addWidget(kapat_btn)
        left_layout.addLayout(header_layout)
        
        left_layout.addWidget(QLabel("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"))

        # 1. Marka (Bağımsız)
        left_layout.addWidget(QLabel("Marka:"))
        self.marka_cb = QComboBox()
        self.marka_cb.addItem("Tümü")
        self.marka_cb.addItems(sorted(self.df['marka'].unique()))
        self.marka_cb.currentTextChanged.connect(self.marka_degisti)
        self.marka_cb.setStyleSheet("padding: 5px;")
        left_layout.addWidget(self.marka_cb)

        # 2. Model (Markaya Bağımlı)
        left_layout.addWidget(QLabel("Model:"))
        self.model_cb = QComboBox()
        self.model_cb.addItem("Tümü")
        self.model_cb.setEnabled(False)
        self.model_cb.currentTextChanged.connect(self.model_degisti)
        self.model_cb.setStyleSheet("padding: 5px;")
        left_layout.addWidget(self.model_cb)

        # 3. Motor / Paket (Modele Bağımlı)
        left_layout.addWidget(QLabel("Motor / Paket:"))
        self.motor_cb = QComboBox()
        self.motor_cb.addItem("Tümü")
        self.motor_cb.setEnabled(False)
        self.motor_cb.setStyleSheet("padding: 5px;")
        left_layout.addWidget(self.motor_cb)

        # 4. Şehir (Arama Yapılabilir)
        left_layout.addWidget(QLabel("Şehir (Ara ve Seç):"))
        self.sehir_cb = QComboBox()
        self.sehir_cb.setEditable(True)
        self.sehir_cb.addItem("Tümü")
        self.sehir_cb.addItems(sorted(self.df['sehir'].unique()))
        self.sehir_cb.setStyleSheet("padding: 5px;")
        left_layout.addWidget(self.sehir_cb)

        # 5. Yıl Aralığı
        yil_layout = QHBoxLayout()
        self.yil_min = QSpinBox()
        self.yil_min.setRange(2000, 2026)
        self.yil_min.setValue(2000)
        self.yil_max = QSpinBox()
        self.yil_max.setRange(2000, 2026)
        self.yil_max.setValue(2026)
        yil_layout.addWidget(QLabel("Yıl En Az:"))
        yil_layout.addWidget(self.yil_min)
        yil_layout.addWidget(QLabel("En Çok:"))
        yil_layout.addWidget(self.yil_max)
        left_layout.addLayout(yil_layout)

        # 6. Fiyat Aralığı
        fiyat_layout = QHBoxLayout()
        self.fiyat_min = QLineEdit()
        self.fiyat_min.setPlaceholderText("En Az...")
        self.fiyat_max = QLineEdit()
        self.fiyat_max.setPlaceholderText("En Çok...")
        fiyat_layout.addWidget(QLabel("Fiyat:"))
        fiyat_layout.addWidget(self.fiyat_min)
        fiyat_layout.addWidget(self.fiyat_max)
        left_layout.addLayout(fiyat_layout)

        # 7. Kilometre Aralığı
        km_layout = QHBoxLayout()
        self.km_min = QLineEdit()
        self.km_min.setPlaceholderText("Min KM...")
        self.km_max = QLineEdit()
        self.km_max.setPlaceholderText("Max KM...")
        km_layout.addWidget(QLabel("KM:"))
        km_layout.addWidget(self.km_min)
        km_layout.addWidget(self.km_max)
        left_layout.addLayout(km_layout)

        # 8. Renk (Çoklu Seçim)
        left_layout.addWidget(QLabel("Renk (Çoklu seçim için CTRL'ye basılı tutun):"))
        self.renk_list = QListWidget()
        self.renk_list.setSelectionMode(QAbstractItemView.MultiSelection)
        self.renk_list.addItems(sorted(self.df['renk'].unique()))
        self.renk_list.setFixedHeight(100)
        left_layout.addWidget(self.renk_list)

        left_layout.addStretch()

        # Ara Butonu
        self.ara_btn = QPushButton("Araç Ara")
        self.ara_btn.setStyleSheet("background-color: #2e86de; color: white; font-size: 14px; font-weight: bold; padding: 12px; border-radius: 5px;")
        self.ara_btn.clicked.connect(self.arac_ara)
        left_layout.addWidget(self.ara_btn)

        # ==========================================
        # SAĞ PANEL (SONUÇLAR)
        # ==========================================
        right_frame = QFrame()
        right_layout = QVBoxLayout(right_frame)

        # Üst Bilgi ve Sıralama Barı
        top_right_layout = QHBoxLayout()
        self.sonuc_bilgi = QLabel("Sistem Hazır.")
        self.sonuc_bilgi.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.sonuc_bilgi.setStyleSheet("color: #333;")
        
        self.siralama_cb = QComboBox()
        self.siralama_cb.addItems(["Sıralama Yok", "En Ucuzdan En Pahalıya", "En Pahalıdan En Ucuza"])
        self.siralama_cb.currentTextChanged.connect(self.arac_ara) # Değiştiği an yeniden sırala
        self.siralama_cb.setFixedWidth(200)

        top_right_layout.addWidget(self.sonuc_bilgi)
        top_right_layout.addStretch()
        top_right_layout.addWidget(QLabel("Sırala:"))
        top_right_layout.addWidget(self.siralama_cb)
        right_layout.addLayout(top_right_layout)

        # Tablo Görünümü
        self.tablo = QTableWidget()
        self.tablo.setColumnCount(8)
        self.tablo.setHorizontalHeaderLabels(['Marka', 'Model', 'Motor', 'Yıl', 'KM', 'Renk', 'Fiyat', 'Şehir'])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tablo.setEditTriggers(QAbstractItemView.NoEditTriggers) # Hücreler değiştirilemez
        self.tablo.setSelectionBehavior(QAbstractItemView.SelectRows) # Tüm satırı seç
        self.tablo.setStyleSheet("""
            QTableWidget { background-color: white; border-radius: 10px; alternate-background-color: #f9f9f9; }
            QHeaderView::section { background-color: #2e86de; color: white; font-weight: bold; padding: 5px; }
        """)
        self.tablo.setAlternatingRowColors(True)
        right_layout.addWidget(self.tablo)

        # Panelleri Ana Ekrana Ekle
        main_layout.addWidget(left_frame)
        main_layout.addWidget(right_frame)

    # --- FİLTRE BAĞIMLILIK MANTIKLARI ---
    def marka_degisti(self, secilen_marka):
        self.model_cb.clear()
        self.model_cb.addItem("Tümü")
        self.motor_cb.clear()
        self.motor_cb.addItem("Tümü")

        if secilen_marka == "Tümü":
            self.model_cb.setEnabled(False)
            self.motor_cb.setEnabled(False)
        else:
            self.model_cb.setEnabled(True)
            modeller = sorted(self.df[self.df['marka'] == secilen_marka]['model'].unique())
            self.model_cb.addItems(modeller)

    def model_degisti(self, secilen_model):
        secilen_marka = self.marka_cb.currentText()
        self.motor_cb.clear()
        self.motor_cb.addItem("Tümü")

        if secilen_model == "Tümü" or secilen_model == "":
            self.motor_cb.setEnabled(False)
        else:
            self.motor_cb.setEnabled(True)
            filtre = (self.df['marka'] == secilen_marka) & (self.df['model'] == secilen_model)
            motorlar = sorted(self.df[filtre]['motor'].unique())
            self.motor_cb.addItems(motorlar)

    # --- ARAMA, FİLTRELEME VE SIRALAMA ---
    def arac_ara(self):
        sonuc_df = self.df.copy()

        # 1. Hiyerarşik Filtreler (Marka, Model, Motor, Şehir)
        if self.marka_cb.currentText() != "Tümü":
            sonuc_df = sonuc_df[sonuc_df['marka'] == self.marka_cb.currentText()]
        if self.model_cb.currentText() != "Tümü" and self.model_cb.isEnabled():
            sonuc_df = sonuc_df[sonuc_df['model'] == self.model_cb.currentText()]
        if self.motor_cb.currentText() != "Tümü" and self.motor_cb.isEnabled():
            sonuc_df = sonuc_df[sonuc_df['motor'] == self.motor_cb.currentText()]
        if self.sehir_cb.currentText() != "Tümü":
            sonuc_df = sonuc_df[sonuc_df['sehir'] == self.sehir_cb.currentText()]

        # 2. Yıl Filtresi
        sonuc_df = sonuc_df[(sonuc_df['yil'] >= self.yil_min.value()) & (sonuc_df['yil'] <= self.yil_max.value())]

        # 3. Renk Filtresi
        secilen_renkler = [item.text() for item in self.renk_list.selectedItems()]
        if secilen_renkler:
            sonuc_df = sonuc_df[sonuc_df['renk'].isin(secilen_renkler)]

        # 4. Fiyat Filtresi
        try:
            min_fiyat = float(self.fiyat_min.text()) if self.fiyat_min.text().strip() else 0
            max_fiyat = float(self.fiyat_max.text()) if self.fiyat_max.text().strip() else float('inf')
            
            # Alt ve üst limit aynıysa sadece o fiyatı ara
            if self.fiyat_min.text().strip() and self.fiyat_max.text().strip() and min_fiyat == max_fiyat:
                sonuc_df = sonuc_df[sonuc_df['fiyat'] == min_fiyat]
            else:
                sonuc_df = sonuc_df[(sonuc_df['fiyat'] >= min_fiyat) & (sonuc_df['fiyat'] <= max_fiyat)]
        except ValueError:
            pass # Harf yazılırsa filtreyi yoksay

        # 5. KM Filtresi
        try:
            min_km = float(self.km_min.text()) if self.km_min.text().strip() else 0
            max_km = float(self.km_max.text()) if self.km_max.text().strip() else float('inf')
            sonuc_df = sonuc_df[(sonuc_df['km'] >= min_km) & (sonuc_df['km'] <= max_km)]
        except ValueError:
            pass

        # 6. Sıralama
        siralama = self.siralama_cb.currentText()
        if siralama == "En Ucuzdan En Pahalıya":
            sonuc_df = sonuc_df.sort_values(by='fiyat', ascending=True)
        elif siralama == "En Pahalıdan En Ucuza":
            sonuc_df = sonuc_df.sort_values(by='fiyat', ascending=False)

        # Sonuçları Tabloya Bas
        self.tabloyu_guncelle(sonuc_df)

    def tabloyu_guncelle(self, df):
        # RAM optimizasyonu: Ekrana en fazla 2000 araç çiz (Veri kaybı yok, sadece gösterim limiti)
        gosterilecek_limit = 2000
        gosterilecek_df = df.head(gosterilecek_limit)

        self.tablo.setRowCount(len(gosterilecek_df))
        
        for satir_idx, row in enumerate(gosterilecek_df.values):
            for sutun_idx, deger in enumerate(row):
                # Sayısal verilerin okunabilirliğini artır (Nokta ve TL ekle)
                if sutun_idx == 6: # Fiyat
                    metin = f"{deger:,.0f} TL".replace(",", ".")
                elif sutun_idx == 4: # KM
                    metin = f"{deger:,.0f}".replace(",", ".")
                elif sutun_idx == 3: # Yıl
                    metin = f"{int(deger)}"
                else:
                    metin = str(deger)
                
                item = QTableWidgetItem(metin)
                item.setTextAlignment(Qt.AlignCenter if sutun_idx in [3, 4, 6] else Qt.AlignVCenter | Qt.AlignLeft)
                self.tablo.setItem(satir_idx, sutun_idx, item)

        # Bilgi Metni
        toplam_bulunan = len(df)
        if toplam_bulunan > gosterilecek_limit:
            self.sonuc_bilgi.setText(f"Toplam {toplam_bulunan} Araç Bulundu. (Performans için ilk {gosterilecek_limit} listelendi)")
        else:
            self.sonuc_bilgi.setText(f"Toplam {toplam_bulunan} Araç Bulundu.")

    # --- PENCEREYİ SÜRÜKLEME MANTIĞI ---
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.oldPos = event.globalPos()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            delta = QPoint(event.globalPos() - self.oldPos)
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.oldPos = event.globalPos()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = CarApp()
    ex.show()
    sys.exit(app.exec_())