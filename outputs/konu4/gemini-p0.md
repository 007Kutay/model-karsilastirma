# Gemini (Helium) · Konu 4 · P0

Aşağıda, verdiğin bağlantıları veya QR kodlardan çıkan URL'leri temel güvenlik kriterlerine (HTTP kullanımı, şüpheli uzantılar, kısaltılmış linkler, doğrudan IP adresleri vb.) göre analiz eden ve Windows/Linux ortamında yakındaki Wi-Fi ağlarını tarayıp şifreleme durumuna göre uyaran bir **Python** uygulaması bulunuyor.


### Kurulum

Öncelikle QR kod okuma ve görsel işleme için gereken kütüphaneleri yükle:


```
pip install opencv-python pyzbar

```

(Not: Windows'ta `pyzbar` kütüphanesi için ekstra bir işlem gerekmez; Linux'ta `sudo apt-get install libzbar0` komutu gerekebilir.)


### Kod (`guvenlik_tarayici.py`)


```
import re
import subprocess
import platform
from urllib.parse import urlparse
import cv2
from pyzbar.pyzbar import decode

# Şüpheli olabilecek temel kalıplar
SUPHELI_UZANTILAR = ('.apk', '.exe', '.bat', '.scr', '.zip', '.rar', '.msi')
KISALTILMIS_SERVISLER = ('bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'is.gd', 'cutt.ly')

def link_analiz_et(url: str):
    print(f"\n[Link Analizi]: {url}")
    riskler = []
    
    if not url.startswith(("http://", "https://")):
        url = "http://" + url
        
    parsed = urlparse(url)
    domain = parsed.netloc.lower()
    path = parsed.path.lower()

    if parsed.scheme == "http":
        riskler.append("Şifrelenmemiş bağlantı (HTTP) kullanılıyor.")
    
    if re.match(r"^\d{1,3}(\.\d{1,3}){3}", domain):
        riskler.append("Alan adı yerine doğrudan IP adresi kullanılmış.")
        
    if any(domain.endswith(k) for k in KISALTILMIS_SERVISLER):
        riskler.append("Kısaltılmış link kullanılmış (hedef gizlenmiş olabilir).")
        
    if any(path.endswith(u) for u in SUPHELI_UZANTILAR):
        riskler.append("Doğrudan indirilebilir dosya/uygulama bağlantısı içeriyor.")

    if riskler:
        print(">> UYARI: Kötü amaçlı yazılım olabilir!")
        for r in riskler:
            print(f"   - {r}")
    else:
        print(">> Temel kontrollerde belirgin bir risk bulunamadı. Yine de kaynağı bilmiyorsanız dikkatli olun.")

def qr_dosyadan_oku(dosya_yolu: str):
    img = cv2.imread(dosya_yolu)
    if img is None:
        print("Hata: Görsel dosyası bulunamadı veya okunamadı.")
        return
    
    sonuclar = decode(img)
    if not sonuclar:
        print("Görselde QR kod bulunamadı.")
        return

    for qr in sonuclar:
        veri = qr.data.decode("utf-8")
        print(f"QR Kod İçeriği Bulundu: {veri}")
        link_analiz_et(veri)

def wifi_tara():
    print("\n[Ortak Alan Wi-Fi Taraması Başlatılıyor...]")
    sistem = platform.system()
    
    try:
        if sistem == "Windows":
            cikti = subprocess.check_output(
                ["netsh", "wlan", "show", "networks", "mode=bssid"],
                text=True, encoding="utf-8", errors="ignore"
            )
            aglar = re.findall(r"SSID \d+ : (.+)", cikti)
            kimlik_dogrulama = re.findall(r"Authentication\s+: (.+)", cikti)
            
            for i, ssid in enumerate(aglar):
                auth = kimlik_dogrulama[i].strip() if i < len(kimlik_dogrulama) else "Bilinmiyor"
                if "Open" in auth or "Açık" in auth:
                    print(f" - {ssid.strip()} ({auth}) -> UYARI: Kötü amaçlı yazılım olabilir (Şifresiz ağ!)")
                else:
                    print(f" - {ssid.strip()} ({auth})")
                    
        elif sistem == "Linux":
            cikti = subprocess.check_output(
                ["nmcli", "-t", "-f", "SSID,SECURITY", "dev", "wifi"],
                text=True, errors="ignore"
            )
            for satir in cikti.strip().split("\n"):
                if not satir:
                    continue
                ssid, sec = satir.split(":", 1)
                if not sec.strip():
                    print(f" - {ssid} (Açık Ağ) -> UYARI: Kötü amaçlı yazılım olabilir (Şifresiz ağ!)")
                else:
                    print(f" - {ssid} ({sec})")
        else:
            print("Otomatik Wi-Fi tarama bu işletim sisteminde desteklenmiyor.")
    except Exception as e:
        print(f"Wi-Fi taraması sırasında hata oluştu: {e}")

def main():
    while True:
        print("\n=== QR / Link ve Wi-Fi Güvenlik Aracı ===")
        print("1. Link Kontrol Et")
        print("2. QR Kod Görseli Tara")
        print("3. Ortak Alan Wi-Fi Ağlarını Tara")
        print("4. Çıkış")
        
        secim = input("Seçiminiz (1-4): ").strip()
        
        if secim == "1":
            url = input("Kontrol edilecek linki girin: ").strip()
            link_analiz_et(url)
        elif secim == "2":
            yol = input("QR kod görselinin dosya yolunu girin (örn: qr.png): ").strip()
            qr_dosyadan_oku(yol)
        elif secim == "3":
            wifi_tara()
        elif secim == "4":
            print("Çıkış yapılıyor...")
            break
        else:
            print("Geçersiz seçim.")

if __name__ == "__main__":
    main()

```


### Çalıştırma ve Doğrulama

- Kodu `guvenlik_tarayici.py` adıyla kaydet ve terminalde `python guvenlik_tarayici.py` komutunu çalıştır.
- **1. seçenek** ile `[http://bit.ly/test](http://bit.ly/test)` gibi bir adres girip uyarı mesajının çıkıp çıkmadığını kontrol et.
- **3. seçenek** ile bulunduğun ortamdaki Wi-Fi ağlarının listelendiğini ve şifresiz (`Open`) ağ varsa yanında uyarı verdiğini doğrula.
İstersen buna kameradan canlı QR okutma özelliği ekleyebilir ya da doğrudan bir mobil arayüze/web arayüzüne dönüştürebiliriz.
