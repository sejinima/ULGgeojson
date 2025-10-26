import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import plotly.graph_objects as go
import requests
import json
import tempfile
import os

class HaritaUygulamasi:
    def __init__(self, root):
        self.root = root #self.root ana pencere olur tkinter window için
        self.root.title("3D Konum Yöneticisi")
        self.root.geometry("1600x1000")
        self.root.configure(bg='#1a1a2e')
        
        self.mevcut_lat = 39.0 #varsayılan konum değerleri
        self.mevcut_lon = 35.0
        self.konum_adi = "Konumunuz"
        self.geojson_data = None  # GeoJSON verisi için
        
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
        
        # Butonlar frame - Tek satır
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
            command=self.otomatik_konum, #buton fonksiyonu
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
        
        tk.Button(
            btn_frame, 
            text="📂 GeoJSON Yükle", 
            command=self.geojson_yukle,
            font=('Arial', 11, 'bold'),
            bg='#e94560',
            fg='white',
            activebackground='#0f3460',
            relief='raised',
            bd=3,
            padx=10,
            pady=8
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
        
        self.text_bilgi = tk.Text( #çok satırlı metin gösterme/düzenleme widgetı
            console_frame, 
            height=8, 
            width=100, 
            wrap="word", #alt satıra geçerken kelime kelime geç
            bg="#0a0a0a",
            fg="#00ff00",
            font=("Courier New", 10),
            insertbackground='white' #imleç rengi
        )
        self.text_bilgi.pack(fill="both", expand=True, padx=2, pady=2)
        
        ilk_mesaj = """🌍 3D DÜNYA HARİTASI SİSTEMİ v2.0 | Önce "IP'den Konum Bul" sonra "3D Dünya Küresi" butonuna bas!
📂 GeoJSON dosyalarını yükleyip görselleştirebilirsiniz."""
        
        self.text_bilgi.insert(tk.END, ilk_mesaj)
        self.text_bilgi.config(state="disabled")
        
        # HARİTA GÖRÜNTÜLEME ALANI (HTML İÇİN)
        harita_frame = tk.Frame(self.root, bg='#0a0a0a', relief='sunken', bd=2)
        harita_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # HTML görüntüleyici için tkinterweb veya basit metin
        self.harita_container = tk.Frame(harita_frame, bg='#0a0a0a')
        self.harita_container.pack(fill="both", expand=True, padx=10, pady=10)
        #fill=both hem yetay hem dikey genişlet
        #expand=True boş alanda max genişle
        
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
    
    def geojson_yukle(self):
        """GeoJSON dosyası yükler ve görselleştirir"""
        try:
            # Dosya seçme dialogu
            dosya_yolu = filedialog.askopenfilename(
                title="GeoJSON Dosyası Seç",
                filetypes=[
                    ("GeoJSON Dosyaları", "*.geojson"),
                    ("JSON Dosyaları", "*.json"),
                    ("Tüm Dosyalar", "*.*")
                ]
            )
            
            if not dosya_yolu:
                return  # Kullanıcı iptal etti
            
            self.log_yaz(f"⏳ GeoJSON dosyası yükleniyor: {os.path.basename(dosya_yolu)}")
            
            # GeoJSON dosyasını oku
            with open(dosya_yolu, 'r', encoding='utf-8') as f:
                self.geojson_data = json.load(f)
            
            # GeoJSON'ı görselleştir
            self.geojson_goruntule()
            
        except json.JSONDecodeError as e:
            error_msg = f"❌ Geçersiz GeoJSON formatı: {str(e)}"
            self.log_yaz(error_msg)
            messagebox.showerror("Hata", error_msg)
        except Exception as e:
            error_msg = f"❌ Dosya yüklenirken hata: {str(e)}"
            self.log_yaz(error_msg)
            messagebox.showerror("Hata", error_msg)
    
    def geojson_goruntule(self):
        """Yüklenen GeoJSON verisini harita üzerinde gösterir"""
        if not self.geojson_data:
            messagebox.showwarning("Uyarı", "Önce bir GeoJSON dosyası yükleyin!")
            return
        
        # Kullanıcıya görselleştirme türünü sor
        dialog = tk.Toplevel(self.root)
        dialog.title("Görselleştirme Seçimi")
        dialog.geometry("500x300")
        dialog.configure(bg='#1a1a2e')
        dialog.transient(self.root)
        dialog.grab_set()
        
        secim_var = tk.StringVar(value="normal")
        
        tk.Label(
            dialog,
            text="🎨 Harita Görselleştirme Türü Seçin",
            font=("Arial", 16, "bold"),
            bg='#1a1a2e',
            fg='#00ff88'
        ).pack(pady=20)
        
        tk.Radiobutton(
            dialog,
            text="📍 Normal Harita (Noktalar, Çizgiler, Poligonlar)",
            variable=secim_var,
            value="normal",
            font=("Arial", 11),
            bg='#1a1a2e',
            fg='white',
            selectcolor='#0f3460'
        ).pack(anchor='w', padx=40, pady=5)
        
        tk.Radiobutton(
            dialog,
            text="🔥 Yoğunluk Haritası (Nokta Yoğunluğu - Heatmap)",
            variable=secim_var,
            value="heatmap",
            font=("Arial", 11),
            bg='#1a1a2e',
            fg='white',
            selectcolor='#0f3460'
        ).pack(anchor='w', padx=40, pady=5)
        
        tk.Radiobutton(
            dialog,
            text="🌈 Renkli Poligonlar (Özellik Değerine Göre)",
            variable=secim_var,
            value="choropleth",
            font=("Arial", 11),
            bg='#1a1a2e',
            fg='white',
            selectcolor='#0f3460'
        ).pack(anchor='w', padx=40, pady=5)
        
        def devam_et():
            dialog.destroy()
            self._geojson_ciz(secim_var.get())
        
        tk.Button(
            dialog,
            text="✅ Devam Et",
            command=devam_et,
            font=("Arial", 12, "bold"),
            bg='#0f3460',
            fg='white',
            padx=20,
            pady=10
        ).pack(pady=20)
        
        dialog.wait_window()
    
    def _geojson_ciz(self, gorsellesme_turu):
        """GeoJSON'ı seçilen türde çizer"""
        try:
            self.log_yaz(f"⏳ GeoJSON haritası oluşturuluyor ({gorsellesme_turu})...")
            
            fig = go.Figure()
            
            # GeoJSON'daki özellikleri sayıyoruz
            feature_count = 0
            if 'features' in self.geojson_data:
                feature_count = len(self.geojson_data['features'])
            
            if gorsellesme_turu == "heatmap":
                # YOĞUNLUK HARİTASI (HEATMAP)
                all_points = []
                
                for feature in self.geojson_data.get('features', []):
                    geometry = feature.get('geometry', {})
                    properties = feature.get('properties', {})
                    
                    if geometry.get('type') == 'Point':
                        coords = geometry.get('coordinates', [])
                        if len(coords) >= 2:
                            all_points.append((coords[1], coords[0]))  # (lat, lon)
                    
                    elif geometry.get('type') == 'MultiPoint':
                        for point in geometry.get('coordinates', []):
                            if len(point) >= 2:
                                all_points.append((point[1], point[0]))
                    
                    # Polygon ve MultiPolygon için merkez noktası veya sınır noktaları ekle
                    elif geometry.get('type') in ['Polygon', 'MultiPolygon']:
                        coords = geometry.get('coordinates', [])
                        if geometry.get('type') == 'Polygon':
                            coords = [coords]
                        
                        # Nüfus/yoğunluk bilgisi varsa kullan
                        weight = 1
                        for key in ['pop_est', 'population', 'density', 'count', 'nüfus', 'yoğunluk']:
                            if key in properties and properties[key]:
                                try:
                                    weight = max(1, int(float(properties[key]) / 1000000))  # Milyon başına nokta
                                    break
                                except:
                                    pass
                        
                        # Her polygon için noktalar oluştur
                        for polygon in coords:
                            for ring in polygon:
                                # Polygon üzerinde eşit aralıklı noktalar
                                step = max(1, len(ring) // 20)  # Her 20 noktada bir al
                                for i in range(0, len(ring), step):
                                    point = ring[i]
                                    if len(point) >= 2:
                                        # Nüfusa göre birden fazla nokta ekle
                                        for _ in range(weight):
                                            all_points.append((point[1], point[0]))  # (lat, lon)
                
                if all_points:
                    lats, lons = zip(*all_points)
                    
                    # Yoğunluk haritası oluştur
                    fig.add_trace(go.Densitymapbox(
                        lat=lats,
                        lon=lons,
                        radius=20,
                        colorscale=[
                            [0, 'rgba(0,0,255,0)'],      # Mavi - az yoğun
                            [0.3, 'rgba(0,255,0,0.5)'],   # Yeşil
                            [0.5, 'rgba(255,255,0,0.7)'], # Sarı
                            [0.7, 'rgba(255,165,0,0.9)'], # Turuncu
                            [1, 'rgba(255,0,0,1)']        # Kırmızı - çok yoğun
                        ],
                        showscale=True,
                        colorbar=dict(title="Yoğunluk")
                    ))
                    
                    # Mapbox stil
                    fig.update_layout(
                        mapbox_style="open-street-map",
                        mapbox=dict(
                            center=dict(lat=sum(lats)/len(lats), lon=sum(lons)/len(lons)),
                            zoom=5
                        )
                    )
                    
                    self.log_yaz(f"✅ Yoğunluk haritası oluşturuldu! ({len(all_points)} nokta)")
                else:
                    messagebox.showwarning("Uyarı", "GeoJSON'da görselleştirilebilir veri bulunamadı!")
                    return
            
            elif gorsellesme_turu == "choropleth":
                # RENKLİ POLIGONLAR (Özellik değerine göre)
                import numpy as np
                
                # Önce tüm nüfus değerlerini topla
                all_populations = []
                valid_features = []
                
                for feature in self.geojson_data.get('features', []):
                    properties = feature.get('properties', {})
                    
                    # GÜÇLÜ FİLTRELEME
                    # 1. featurecla kontrolü
                    feature_type = str(properties.get('featurecla', '')).lower()
                    if any(x in feature_type for x in ['ocean', 'sea', 'water', 'lake', 'marine', 'bathymetry']):
                        continue
                    
                    # 2. type kontrolü
                    type_field = str(properties.get('type', '')).lower()
                    if 'country' not in type_field and 'sovereign' not in type_field:
                        if type_field and 'dependency' not in type_field and 'territory' not in type_field:
                            continue
                    
                    # 3. Ülke adı kontrolü
                    name = properties.get('name', properties.get('admin', ''))
                    if not name or str(name).lower() in ['', 'unknown', 'null', 'none']:
                        continue
                    
                    # 4. Nüfus kontrolü
                    value = None
                    for key in ['pop_est', 'population', 'density', 'count', 'value', 'nüfus', 'yoğunluk', 'gdp_md']:
                        if key in properties and properties[key]:
                            try:
                                value = float(properties[key])
                                if value > 0:
                                    break
                            except:
                                pass
                    
                    if value is None or value <= 0:
                        continue
                    
                    all_populations.append(value)
                    valid_features.append(feature)
                
                self.log_yaz(f"📊 Filtreleme: Toplam {len(self.geojson_data.get('features', []))} öğeden {len(valid_features)} ülke seçildi")
                
                if not valid_features:
                    messagebox.showwarning("Uyarı", "Görselleştirilebilir ülke verisi bulunamadı!")
                    return
                
                # Nüfus aralıklarını percentile'lere göre hesapla
                if all_populations:
                    all_populations.sort()
                    # Gerçek dünya nüfus dağılımı için eşikler
                    threshold_20 = np.percentile(all_populations, 20)
                    threshold_40 = np.percentile(all_populations, 40)
                    threshold_60 = np.percentile(all_populations, 60)
                    threshold_80 = np.percentile(all_populations, 80)
                    
                    self.log_yaz(f"📊 Nüfus eşikleri:")
                    self.log_yaz(f"   🔵 Mavi: < {threshold_20/1e6:.1f}M")
                    self.log_yaz(f"   🟢 Yeşil: {threshold_20/1e6:.1f}M - {threshold_40/1e6:.1f}M")
                    self.log_yaz(f"   🟡 Sarı: {threshold_40/1e6:.1f}M - {threshold_60/1e6:.1f}M")
                    self.log_yaz(f"   🟠 Turuncu: {threshold_60/1e6:.1f}M - {threshold_80/1e6:.1f}M")
                    self.log_yaz(f"   🔴 Kırmızı: > {threshold_80/1e6:.1f}M")
                else:
                    threshold_20 = 5_000_000
                    threshold_40 = 20_000_000
                    threshold_60 = 50_000_000
                    threshold_80 = 100_000_000
                
                country_count = 0
                
                for feature in valid_features:
                    geometry = feature.get('geometry', {})
                    properties = feature.get('properties', {})
                    
                    if geometry.get('type') not in ['Polygon', 'MultiPolygon']:
                        continue
                    
                    coords = geometry.get('coordinates', [])
                    if geometry.get('type') == 'Polygon':
                        coords = [coords]
                    
                    # Nüfus değerini al
                    value = None
                    value_name = "Nüfus"
                    for key in ['pop_est', 'population', 'density', 'count', 'value', 'nüfus', 'yoğunluk', 'gdp_md']:
                        if key in properties and properties[key]:
                            try:
                                value = float(properties[key])
                                if key == 'pop_est':
                                    value_name = 'Nüfus'
                                elif key == 'gdp_md':
                                    value_name = 'GSYİH'
                                break
                            except:
                                pass
                    
                    if value is None or value <= 0:
                        continue
                    
                    name = properties.get('name', properties.get('admin', 'Bilinmeyen'))
                    
                    # Renk hesapla
                    if value < threshold_20:
                        color = 'rgba(100,150,255,0.8)'
                    elif value < threshold_40:
                        color = 'rgba(50,255,150,0.8)'
                    elif value < threshold_60:
                        color = 'rgba(255,230,50,0.8)'
                    elif value < threshold_80:
                        color = 'rgba(255,150,50,0.85)'
                    else:
                        color = 'rgba(255,50,50,0.9)'
                    
                    # Değer formatı
                    if value > 1_000_000:
                        display_value = f"{value/1_000_000:.1f}M"
                    elif value > 1000:
                        display_value = f"{value/1000:.1f}K"
                    else:
                        display_value = f"{value:.0f}"
                    
                    # Tüm polygon'ları birleştir
                    all_lons = []
                    all_lats = []
                    
                    for polygon in coords:
                        for ring in polygon:
                            ring_lons = [c[0] for c in ring] + [ring[0][0]] + [None]
                            ring_lats = [c[1] for c in ring] + [ring[0][1]] + [None]
                            all_lons.extend(ring_lons)
                            all_lats.extend(ring_lats)
                    
                    fig.add_trace(go.Scattergeo(
                        lon=all_lons,
                        lat=all_lats,
                        mode='lines',
                        line=dict(width=0.5, color='rgba(80,80,80,0.4)'),
                        fill='toself',
                        fillcolor=color,
                        name=name,
                        text=f"<b>{name}</b><br>{value_name}: {display_value}",
                        hoverinfo='text',
                        showlegend=False
                    ))
                    
                    country_count += 1
                
                self.log_yaz(f"✅ Renkli poligon haritası oluşturuldu! ({country_count} ülke)")
            
            else:
                # NORMAL HARİTA
                if 'type' in self.geojson_data and self.geojson_data['type'] == 'FeatureCollection':
                    for feature in self.geojson_data.get('features', []):
                        geometry = feature.get('geometry', {})
                        properties = feature.get('properties', {})
                        
                        if geometry.get('type') == 'Point':
                            coords = geometry.get('coordinates', [])
                            if len(coords) >= 2:
                                lon, lat = coords[0], coords[1]
                                name = properties.get('name', 'Nokta')
                                
                                fig.add_trace(go.Scattergeo(
                                    lon=[lon],
                                    lat=[lat],
                                    text=[name],
                                    mode='markers+text',
                                    marker=dict(size=10, color='red'),
                                    textposition='top center',
                                    name=name
                                ))
                        
                        elif geometry.get('type') in ['LineString', 'MultiLineString']:
                            coords = geometry.get('coordinates', [])
                            if geometry.get('type') == 'LineString':
                                coords = [coords]
                            
                            for line in coords:
                                lons = [c[0] for c in line]
                                lats = [c[1] for c in line]
                                name = properties.get('name', 'Çizgi')
                                
                                fig.add_trace(go.Scattergeo(
                                    lon=lons,
                                    lat=lats,
                                    mode='lines',
                                    line=dict(width=2, color='blue'),
                                    name=name
                                ))
                        
                        elif geometry.get('type') in ['Polygon', 'MultiPolygon']:
                            coords = geometry.get('coordinates', [])
                            if geometry.get('type') == 'Polygon':
                                coords = [coords]
                            
                            for polygon in coords:
                                for ring in polygon:
                                    lons = [c[0] for c in ring] + [ring[0][0]]
                                    lats = [c[1] for c in ring] + [ring[0][1]]
                                    name = properties.get('name', properties.get('admin', 'Alan'))
                                    
                                    fig.add_trace(go.Scattergeo(
                                        lon=lons,
                                        lat=lats,
                                        mode='lines',
                                        line=dict(width=2, color='green'),
                                        fill='toself',
                                        fillcolor='rgba(0,255,0,0.2)',
                                        name=name
                                    ))
            
            # Harita görünümü ayarları
            if gorsellesme_turu != "heatmap":
                fig.update_geos(
                    projection_type="natural earth",
                    showcountries=True,
                    countrycolor="rgba(200,200,200,0.3)",
                    showocean=True,
                    oceancolor="rgba(200,230,255,0.3)",  # Açık mavi okyanus
                    showland=True,
                    landcolor="rgba(240,240,240,0.2)",   # Çok açık gri arkaplan
                    showlakes=True,
                    lakecolor="rgba(200,230,255,0.2)",
                    coastlinecolor="rgba(150,150,150,0.4)",
                    bgcolor='rgba(255,255,255,1)'  # Beyaz arkaplan
                )
            
            # Layout ayarları
            baslik = {
                "normal": "📂 GeoJSON Haritası",
                "heatmap": "🔥 Yoğunluk Haritası",
                "choropleth": "🌈 Renkli Poligon Haritası"
            }
            
            fig.update_layout(
                title=dict(
                    text=f'{baslik[gorsellesme_turu]} ({feature_count} özellik)',
                    font=dict(size=24, color='#333333')
                ),
                paper_bgcolor='#ffffff',  # Beyaz arkaplan
                plot_bgcolor='#ffffff',
                height=700,
                margin=dict(l=0, r=0, t=50, b=0),
                showlegend=True
            )
            
            # HTML dosyası oluştur
            html_file = tempfile.NamedTemporaryFile(delete=False, suffix='.html', mode='w', encoding='utf-8').name
            fig.write_html(html_file)
            
            self.log_yaz(f"✅ GeoJSON haritası oluşturuldu! ({feature_count} özellik)")
            
            # GUI içinde göster
            self.harita_goster(html_file)
            
        except Exception as e:
            import traceback
            error_msg = f"❌ GeoJSON görselleştirme hatası: {str(e)}"
            self.log_yaz(error_msg)
            self.log_yaz(f"Detay: {traceback.format_exc()}")
            messagebox.showerror("Hata", error_msg)
    
    def otomatik_konum(self):
        """IP adresinden konumu bulur"""
        try:
            self.text_bilgi.config(state="normal")
            self.text_bilgi.delete(1.0, tk.END)
            self.log_yaz("⏳ IP adresinizden konum tespit ediliyor...")
            
            # ipapi servisi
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
            return #iptal butonu aksiyonu
        
        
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
