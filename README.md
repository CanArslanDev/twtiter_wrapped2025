# Twitter Wrapped 2025 🎉

Yıllık Twitter/X aktivitelerinizi analiz eden, Spotify Wrapped tarzında kişiselleştirilmiş istatistikler ve özel anlar sunan web uygulaması.

![Twitter Wrapped](https://img.shields.io/badge/Twitter-Wrapped-1DA1F2?style=for-the-badge&logo=twitter)
![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python)
![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask)

## ✨ Özellikler

### 📊 Temel Metrikler
- **Toplam Tweet Sayısı**: Yıl boyunca attığınız özgün tweetler
- **Toplam Etkileşim**: Aldığınız beğeni, yanıt ve retweet toplamı
- **Etkileşim Verimliliği**: Tweet başına düşen beğeni oranı
- **Ratio Anınız**: En çok yanıt alıp az beğenilen tweetiniz

### 🤝 Sosyal Ağ Analizi
- **Twitter Kankası**: En çok etkileşimde bulunduğunuz kullanıcı
- **Platonik Etkileşim**: Yanıt attığınız ama karşılık alamadığınız kullanıcı
- **Blok/Susturma İstatistikleri**: Toplam blok ve mute sayınız

### 📖 İçerik Analizi
- **Kelime Bulutu**: En sık kullandığınız kelimeler
- **Top 3 Emoji**: Favori emojileriniz
- **Konu Başlıkları**: En popüler 5 hashtag'iniz ve kategorileri
- **Duygu Analizi**: En pozitif ve negatif tweetleriniz

### ⏰ Zaman Analizi
- **Saatlik Aktivite**: 24 saatlik aktivite dağılımınız
- **En Aktif Gün**: Haftanın en çok aktif olduğunuz günü
- **Tweet Maratonları**: Kısa sürede çok tweet attığınız anlar
- **Kişilik Etiketi**: Gece Kuşu 🦉 veya Sabah Şekeri ☀️

### 🎭 Kişilik Tipleri
Aktivitelerinize göre size bir Twitter kişiliği atanır:
- **Gizli Gözlemci** 👁️: Çok beğenip az paylaşan
- **Fikir İnsanı** 🎓: Görüş lideri
- **Tepkici** ⚡: Hızlı yanıt veren, tartışmacı
- **Yayıncı** 📢: Monolog seven
- **Sosyalleşen** 🤝: Karşılıklı etkileşimi seven
- **Maraton Koşucusu** 🏃: Tweet patlaması yapan

## 🚀 Kurulum

### Gereksinimler
- Python 3.8 veya üzeri
- Modern web tarayıcısı (Chrome, Firefox, Edge, Safari)

### Adım 1: Depoyu Klonlayın
```bash
git clone <repository-url>
cd twtiter_wrapped
```

### Adım 2: Python Bağımlılıklarını Yükleyin
```bash
pip install -r requirements.txt
```

### Adım 3: Backend Sunucusunu Başlatın
```bash
cd backend
python app.py
```

Sunucu `http://localhost:5000` adresinde çalışmaya başlayacak.

### Adım 4: Frontend'i Açın
Başka bir terminal veya tarayıcıda:
```bash
cd frontend
# Basit bir HTTP sunucu başlatın (Python ile)
python -m http.server 8000
```

Ardından tarayıcınızda `http://localhost:8000` adresine gidin.

**Alternatif**: `frontend/index.html` dosyasını doğrudan tarayıcınızda açabilirsiniz, ancak API URL'sini düzenlemeniz gerekebilir.

## 📥 Twitter Arşivinizi İndirme

1. **Twitter/X'e Giriş Yapın**: [twitter.com](https://twitter.com) veya [x.com](https://x.com)
2. **Ayarlar ve Gizlilik** → **Hesabınız** → **Verilerinizi İndirin**
3. Şifrenizi girin ve **Arşiv İste** butonuna tıklayın
4. 24-48 saat içinde e-posta gelecek
5. E-postadaki linkten **ZIP dosyasını** indirin

Detaylı rehber için uygulamadaki "Twitter arşivimi nasıl indirebilirim?" butonuna tıklayın.

## 💻 Kullanım

1. Backend sunucusunun çalıştığından emin olun (`python backend/app.py`)
2. Frontend'i açın (`http://localhost:8000`)
3. Twitter arşiv ZIP dosyanızı yükleyin
4. Analiz sonuçlarınızı görüntüleyin!
5. Sonuçları sosyal medyada paylaşın 🎉

## 📁 Proje Yapısı

```
twtiter_wrapped/
├── backend/
│   ├── app.py                    # Flask API sunucusu
│   ├── data_parser.py            # Twitter arşiv parser
│   ├── metrics_calculator.py     # Temel metrik hesaplayıcı
│   ├── network_analyzer.py       # Sosyal ağ analizi
│   ├── content_analyzer.py       # İçerik ve duygu analizi
│   ├── timing_analyzer.py        # Zaman analizi
│   └── personality_assigner.py   # Kişilik atama
├── frontend/
│   ├── index.html               # Ana sayfa
│   ├── styles.css               # Modern CSS tasarımı
│   └── app.js                   # Frontend logic
└── requirements.txt             # Python bağımlılıkları
```

## 🎨 Özelleştirme

### Yılı Değiştirme
`frontend/app.js` dosyasında:
```javascript
const TARGET_YEAR = 2025; // İstediğiniz yılı girin
```

### API URL'sini Değiştirme
`frontend/app.js` dosyasında:
```javascript
const API_URL = 'http://localhost:5000/api'; // API adresinizi girin
```

### Renk Temasını Değiştirme
`frontend/styles.css` dosyasındaki `:root` değişkenlerini düzenleyin.

## 🔒 Gizlilik

- **Tüm veriler yerel olarak işlenir**: Twitter arşiviniz sunucunuza yüklenir ve analiz edilir
- **Harici API yok**: Hiçbir veri üçüncü tarafa gönderilmez
- **Geçici dosyalar**: İşlem sonrası otomatik olarak silinir

## 🐛 Sorun Giderme

### "CORS hatası" alıyorum
Backend'i başlattığınızdan ve `flask-cors` kütüphanesinin yüklü olduğundan emin olun.

### "Dosya bulunamadı" hatası
Twitter arşivinizin tam ve doğru bir ZIP dosyası olduğundan emin olun. Arşivi Twitter'dan indirdikten sonra açmayın veya değiştirmeyin.

### 2025 yılına ait tweet bulunamadı
Twitter arşivinizde 2025 yılına ait tweet olmayabilir. `frontend/app.js` dosyasındaki `TARGET_YEAR` değişkenini değiştirin.

### Backend bağlanamıyor
- Backend sunucusunun çalıştığından emin olun
- `http://localhost:5000/api/health` adresine giderek API'nin çalıştığını kontrol edin
- Firewall veya antivirus ayarlarınızı kontrol edin

## 📝 Lisans

Bu proje eğitim ve kişisel kullanım içindir.

## 🙏 Teşekkürler

- **Chart.js** - Görselleştirmeler için
- **Flask** - Backend API için
- **Twitter/X** - Veri arşivi için

## 📧 İletişim

Sorularınız için bir issue açabilirsiniz.

---

**Not**: Bu uygulama resmi bir Twitter/X ürünü değildir. Kullanıcıların kendi verilerini analiz etmelerine yardımcı olmak için oluşturulmuştur.

Keyifli analizler! 🚀✨
