import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import plotly.graph_objects as go
import requests
import json
import tempfile
import os

class HaritaUygulamasi:
    def __init__(self, root):
        self.root = root
        self.root.title("3D Konum Yöneticisi")
        self.root.geometry("1600x1000")
        self.root.configure(bg='#1a1a2e')
        
        self.mevcut_lat = 39.0
        self.mevcut_lon = 35.0
        self.konum_adi = "Konumunuz"
        
        self.arayuz_olustur()
    
    def arayuz_olustur(self):
        """GUI'yi oluşturur"""
        
        # ÜSTTEKI KONTROL PANELI
        frame_panel = tk.Frame(self.root, height=100, bg='#16213e')
        frame_panel.pack(fill="x", padx=5, pady=5)
        frame_panel.pack_propagate(False)
        
        title_label = tk.Label(
            frame_panel, 
            text="🌍 3D DÜNYA HARİTASI", 
            font=("Arial", 20, "bold"),
            bg='#16213e',
            fg='#00ff88'
        )
        title_label.pack(pady=10)
        
        # Butonlar frame
        btn_frame = tk.Frame(frame_panel, bg='#16213e')
        btn_frame.pack()
        
        btn_style = {
            'font': ('Arial', 11, 'bold'),
            'bg': '#0f3460',
            'fg': 'white',
            'activebackground': '#e94560',
            'relief': 'raised',
            'bd': 3,
            'padx': 10,
            'pady': 8
        }
        
        tk.Button(
            btn_frame, 
            text="🔍 IP'den Konum Bul", 
            command=self.otomatik_konum,
            **btn_style
        ).pack(side="left", padx=5)
        
        tk.Button(
            btn_frame, 
            text="📍 Manuel Konum", 
            command=self.manuel_konum,
            **btn_style
        ).pack(side="left", padx=5)
        
        tk.Button(
            btn_frame, 
            text="🌍 3D Dünya Küresi", 
            command=self.dunya_3d_kure,
            **btn_style
        ).pack(side="left", padx=5)
        
        tk.Button(
            btn_frame, 
            text="🇹🇷 3D Türkiye Küresi", 
            command=self.turkiye_3d_kure,
            **btn_style
        ).pack(side="left", padx=5)
        
        tk.Button(
            btn_frame, 
            text="🗺️ Google Maps", 
            command=self.google_mapste_ac,
            **btn_style
        ).pack(side="left", padx=5)
        
        # BILGI PANELI
        info_frame = tk.Frame(self.root, bg='#16213e', height=60)
        info_frame.pack(fill="x", padx=5, pady=5)
        info_frame.pack_propagate(False)
        
        self.label_bilgi = tk.Label(
            info_frame, 
            text=f"📍 Konum: {self.konum_adi} | 🌍 Enlem: {self.mevcut_lat:.4f} | 🌎 Boylam: {self.mevcut_lon:.4f}",
            font=("Arial", 13, "bold"),
            bg='#16213e',
            fg='#00ff88'
        )
        self.label_bilgi.pack(fill="both", expand=True)
        
        # KONSOL BÖLÜMÜ
        console_frame = tk.Frame(self.root, bg='#0f0f0f')
        console_frame.pack(fill="x", padx=5, pady=5)
        
        self.text_bilgi = tk.Text(
            console_frame, 
            height=8, 
            width=100, 
            wrap="word",
            bg="#0a0a0a",
            fg="#00ff00",
            font=("Courier New", 10),
            insertbackground='white'
        )
        self.text_bilgi.pack(fill="both", expand=True, padx=2, pady=2)
        
        ilk_mesaj = """🌍 3D DÜNYA HARİTASI SİSTEMİ v2.0 | Önce "IP'den Konum Bul" sonra "3D Dünya Küresi" butonuna bas!"""
        
        self.text_bilgi.insert(tk.END, ilk_mesaj)
        self.text_bilgi.config(state="disabled")
        
        # HARİTA GÖRÜNTÜLEME ALANI (HTML İÇİN)
        harita_frame = tk.Frame(self.root, bg='#0a0a0a', relief='sunken', bd=2)
        harita_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # HTML görüntüleyici için tkinterweb veya basit metin
        self.harita_container = tk.Frame(harita_frame, bg='#0a0a0a')
        self.harita_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.harita_label = tk.Label(
            self.harita_container,
            text="🗺️ Harita burada görüntülenecek...\n\n(Bir harita seçeneği seçin)",
            font=("Arial", 16),
            bg='#0a0a0a',
            fg='#666666',
            justify='center'
        )
        self.harita_label.pack(expand=True)
    
    def log_yaz(self, mesaj):
        """Konsola mesaj yazar"""
        self.text_bilgi.config(state="normal")
        self.text_bilgi.insert(tk.END, "\n" + mesaj)
        self.text_bilgi.see(tk.END)
        self.text_bilgi.config(state="disabled")
        self.root.update()
    
    def otomatik_konum(self):
        """IP adresinden konumu bulur"""
        try:
            self.text_bilgi.config(state="normal")
            self.text_bilgi.delete(1.0, tk.END)
            self.log_yaz("⏳ IP adresinizden konum tespit ediliyor...")
            
            # ipapi.co servisi
            response = requests.get("http://ipapi.co/json/", timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                
                self.mevcut_lat = float(data.get("latitude", 39.0))
                self.mevcut_lon = float(data.get("longitude", 35.0))
                city = data.get("city", "Bilinmiyor")
                country = data.get("country_name", "Bilinmiyor")
                ip = data.get("ip", "Bilinmiyor")
                
                self.konum_adi = f"{city}, {country}"
                
                bilgi = f"✅ IP: {ip} | 📍 {self.konum_adi} | 🌍 {self.mevcut_lat:.4f}° | 🌎 {self.mevcut_lon:.4f}°"
                
                self.log_yaz(bilgi)
                self.label_bilgi.config(
                    text=f"📍 {self.konum_adi} | 🌍 {self.mevcut_lat:.4f}° | 🌎 {self.mevcut_lon:.4f}°"
                )
                
            else:
                raise Exception(f"API Hatası: {response.status_code}")
                
        except Exception as e:
            self.log_yaz(f"❌ HATA: {str(e)}")
            self.log_yaz("⚠️ Alternatif servis deneniyor...")
            
            try:
                # Alternatif servis
                response = requests.get("https://ipinfo.io/json", timeout=5)
                data = response.json()
                loc = data.get("loc", "39.0,35.0").split(",")
                
                self.mevcut_lat = float(loc[0])
                self.mevcut_lon = float(loc[1])
                self.konum_adi = f"{data.get('city', 'Bilinmiyor')}, {data.get('country', 'Bilinmiyor')}"
                
                self.log_yaz(f"✅ Alternatif servis başarılı: {self.konum_adi}")
                self.label_bilgi.config(
                    text=f"📍 {self.konum_adi} | 🌍 {self.mevcut_lat:.4f}° | 🌎 {self.mevcut_lon:.4f}°"
                )
            except:
                messagebox.showerror("Hata", "Konum tespit edilemedi. Manuel konum deneyin.")
    
    def manuel_konum(self):
        """Manuel konum girişi"""
        dialog_lat = simpledialog.askfloat(
            "Konum Girişi", 
            "Enlem (Latitude):", 
            initialvalue=self.mevcut_lat, 
            minvalue=-90, 
            maxvalue=90
        )
        if dialog_lat is None:
            return
        
        dialog_lon = simpledialog.askfloat(
            "Konum Girişi", 
            "Boylam (Longitude):", 
            initialvalue=self.mevcut_lon, 
            minvalue=-180, 
            maxvalue=180
        )
        if dialog_lon is None:
            return
        
        dialog_ad = simpledialog.askstring(
            "Konum Girişi", 
            "Konum Adı:", 
            initialvalue=self.konum_adi
        )
        if dialog_ad is None:
            return
        
        self.mevcut_lat = dialog_lat
        self.mevcut_lon = dialog_lon
        self.konum_adi = dialog_ad
        
        self.label_bilgi.config(
            text=f"📍 {self.konum_adi} | 🌍 {self.mevcut_lat:.4f}° | 🌎 {self.mevcut_lon:.4f}°"
        )
        
        self.log_yaz(f"✅ Manuel konum kaydedildi: {self.konum_adi}")
    
    def harita_goster(self, html_file):
        """HTML haritasını GUI içinde gösterir"""
        # Mevcut içeriği temizle
        for widget in self.harita_container.winfo_children():
            widget.destroy()
        
        import webbrowser
        
        # HTML'i oku
        with open(html_file, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        # Bilgi göster
        info_frame = tk.Frame(self.harita_container, bg='#1a1a2e')
        info_frame.pack(fill="both", expand=True)
        
        info_text = f"""
╔═══════════════════════════════════════════════════════════════╗
║                  🌍 3D HARITA HAZIR!                          ║
╚═══════════════════════════════════════════════════════════════╝

✅ Harita başarıyla oluşturuldu!
📍 Konum: {self.konum_adi}
🌍 Koordinatlar: {self.mevcut_lat:.4f}°, {self.mevcut_lon:.4f}°

🔧 GUI İÇİNDE GÖSTERIM:
   Tkinter'ın sınırlamaları nedeniyle 3D interaktif haritalar
   doğrudan GUI içinde gösterilemiyor.

💡 ÇÖZÜMLER:
   1. Harita otomatik olarak tarayıcınızda açılacak
   2. Tarayıcıda mouse ile döndürebilir, zoom yapabilirsiniz
   3. Tekrar görmek için butona tekrar basın

🚀 Tarayıcı açılıyor...
        """
        
        label = tk.Label(
            info_frame,
            text=info_text,
            font=("Courier New", 11),
            bg='#1a1a2e',
            fg='#00ff88',
            justify='left',
            padx=30,
            pady=30
        )
        label.pack(expand=True)
        
        # Tarayıcıda aç butonu
        btn_ac = tk.Button(
            info_frame,
            text="🌐 Tarayıcıda Tekrar Aç",
            command=lambda: webbrowser.open('file://' + os.path.realpath(html_file)),
            font=("Arial", 12, "bold"),
            bg='#0f3460',
            fg='white',
            padx=20,
            pady=10
        )
        btn_ac.pack(pady=10)
        
        # Otomatik tarayıcıda aç
        webbrowser.open('file://' + os.path.realpath(html_file))
    
    def dunya_3d_kure(self):
        """3D Dünya küresi oluşturur"""
        self.log_yaz("⏳ 3D Dünya Küresi oluşturuluyor...")
        
        try:
            # 3D Küre oluştur
            fig = go.Figure()
            
            # Dünya küresi
            fig.add_trace(go.Scattergeo(
                lon=[self.mevcut_lon],
                lat=[self.mevcut_lat],
                text=[self.konum_adi],
                mode='markers+text',
                marker=dict(
                    size=15,
                    color='red',
                    symbol='circle'
                ),
                textposition='top center',
                textfont=dict(size=14, color='red')
            ))
            
            # 3D Küre görünümü
            fig.update_geos(
                projection_type="orthographic",
                showcountries=True,
                countrycolor="white",
                showocean=True,
                oceancolor="LightBlue",
                showland=True,
                landcolor="lightgreen",
                showlakes=True,
                lakecolor="LightBlue",
                coastlinecolor="gray",
                center=dict(lat=self.mevcut_lat, lon=self.mevcut_lon)
            )
            
            fig.update_layout(
                title=dict(
                    text=f'🌍 3D DÜNYA KÜRESİ - {self.konum_adi}',
                    font=dict(size=24, color='white')
                ),
                geo=dict(
                    bgcolor='rgba(0,0,0,0)',
                ),
                paper_bgcolor='#0a0a0a',
                height=700,
                margin=dict(l=0, r=0, t=50, b=0)
            )
            
            # HTML dosyası oluştur
            html_file = tempfile.NamedTemporaryFile(delete=False, suffix='.html', mode='w', encoding='utf-8').name
            fig.write_html(html_file)
            
            self.log_yaz("✅ 3D Dünya Küresi oluşturuldu!")
            
            # GUI içinde göster
            self.harita_goster(html_file)
            
        except Exception as e:
            self.log_yaz(f"❌ HATA: {str(e)}")
            messagebox.showerror("Hata", f"3D harita oluşturulamadı: {str(e)}")
    
    def turkiye_3d_kure(self):
        """3D Türkiye küresi oluşturur"""
        self.log_yaz("⏳ 3D Türkiye Küresi oluşturuluyor...")
        
        try:
            fig = go.Figure()
            
            # Türkiye konumu işareti
            fig.add_trace(go.Scattergeo(
                lon=[self.mevcut_lon],
                lat=[self.mevcut_lat],
                text=[self.konum_adi],
                mode='markers+text',
                marker=dict(
                    size=18,
                    color='red',
                    symbol='star'
                ),
                textposition='top center',
                textfont=dict(size=16, color='red', family='Arial Black')
            ))
            
            # Türkiye merkezli 3D küre
            fig.update_geos(
                projection_type="orthographic",
                showcountries=True,
                countrycolor="white",
                showocean=True,
                oceancolor="LightBlue",
                showland=True,
                landcolor="lightgreen",
                showlakes=True,
                lakecolor="LightBlue",
                coastlinecolor="gray",
                center=dict(lat=39.0, lon=35.0),
                projection_rotation=dict(lon=35, lat=39, roll=0)
            )
            
            fig.update_layout(
                title=dict(
                    text=f'🇹🇷 3D TÜRKİYE KÜRESİ - {self.konum_adi}',
                    font=dict(size=24, color='white')
                ),
                geo=dict(
                    bgcolor='rgba(0,0,0,0)',
                ),
                paper_bgcolor='#0a0a0a',
                height=700,
                margin=dict(l=0, r=0, t=50, b=0)
            )
            
            html_file = tempfile.NamedTemporaryFile(delete=False, suffix='.html', mode='w', encoding='utf-8').name
            fig.write_html(html_file)
            
            self.log_yaz("✅ 3D Türkiye Küresi oluşturuldu!")
            
            # GUI içinde göster
            self.harita_goster(html_file)
            
        except Exception as e:
            self.log_yaz(f"❌ HATA: {str(e)}")
            messagebox.showerror("Hata", f"3D harita oluşturulamadı: {str(e)}")
    
    def google_mapste_ac(self):
        """Google Maps'te açar"""
        import webbrowser
        url = f"https://www.google.com/maps/@{self.mevcut_lat},{self.mevcut_lon},10z"
        webbrowser.open(url)
        self.log_yaz(f"🗺️ Google Maps açıldı")


if __name__ == "__main__":
    root = tk.Tk()
    app = HaritaUygulamasi(root)
    root.mainloop()
