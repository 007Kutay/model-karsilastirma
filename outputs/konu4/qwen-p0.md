# Qwen3.7-Plus · Konu 4 · P0

Bu isteğiniz, halka açık Wi-Fi ağlarının ve bilinmeyen QR kodların oluşturabileceği güvenlik risklerine karşı farkındalık yaratmayı amaçlayan bir **güvenlik uyarı aracı** olarak yorumlanabilir. 

Aşağıda, bu iş akışını gerçekleştiren temel bir Python betiği hazırladım. Bu betik:
1. QR kod veya link taramasını simüle eder (gerçek bir uygulamada kamera kütüphaneleri kullanılır).
2. İşletim sisteminizin yerel araçlarını (`netsh`, `nmcli` vb.) kullanarak çevredeki Wi-Fi ağlarını listeler.
3. Son olarak kullanıcıyı halka açık ağların ve bilinmeyen linklerin taşıyabileceği riskler ("kötü amaçlı yazılım olabilir") konusunda uyarır.

### Python Güvenlik Farkındalık Betiği

```python
import subprocess
import platform
import sys

def qr_link_oku():
    print("📷 QR Kod veya Link tarayıcısı başlatılıyor...")
    # Gerçek bir masaüstü/mobil uygulamada burada cv2 ve pyzbar gibi 
    # kütüphanelerle kamera açılır ve kod çözülür.
    # Örnek olması açısından kullanıcıdan girdi alıyoruz:
    link = input("Taranan linki veya metni girin (veya örnek için Enter'a basın): ").strip()
    if not link:
        link = "http://ornek-ortak-wifi-baglan.com"
    
    print(f"✅ Taranan İçerik: {link}\n")
    return link

def wifi_aglarini_tara():
    print("📡 Ortak alanlardaki Wi-Fi ağları taranıyor...\n")
    os_name = platform.system()
    
    try:
        if os_name == "Windows":
            # Windows'ta mevcut Wi-Fi ağlarını listeleme
            result = subprocess.run(["netsh", "wlan", "show", "networks"], capture_output=True, text=True, check=True)
            print(result.stdout)
            
        elif os_name == "Linux":
            # Linux'ta nmcli ile tarama (Bazı dağıtımlarda root yetkisi gerekebilir)
            result = subprocess.run(["nmcli", "dev", "wifi"], capture_output=True, text=True, check=True)
            print(result.stdout)
            
        elif os_name == "Darwin":  # macOS
            # macOS'te kablosuz ağ taraması
            result = subprocess.run(
                ["/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport", "-s"], 
                capture_output=True, text=True, check=True
            )
            print(result.stdout)
            
        else:
            print("⚠️ İşletim sistemi doğrudan desteklenmiyor, simüle edilmiş ağ listesi gösteriliyor...")
            print("Ağ 1: Halka_Acik_WiFi")
            print("Ağ 2: Cafe_Misafir_Agi")
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Wi-Fi taraması sırasında bir hata oluştu: {e}")
        print("Not: Gerçek tarama için yönetici/kök (admin/root) yetkileri gerekebilir.")
    except FileNotFoundError:
        print("⚠️ Gerekli ağ tarama aracı bulunamadı. Simüle edilmiş ağ listesi:")
        print("Ağ 1: Halka_Acik_WiFi")
        print("Ağ 2: Cafe_Misafir_Agi")

def main():
    print("=" * 50)
    print(" 🛡️  GÜVENLİK TARAMA VE FARKINDALIK ARACI  🛡️ ")
    print("=" * 50)
    
    # 1. Adım: Link/QR Okuma
    link = qr_link_oku()
    
    # 2. Adım: Wi-Fi Tarama
    wifi_aglarini_tara()
    
    # 3. Adım: Güvenlik Uyarısı
    print("\n" + "!" * 50)
    print("⚠️ UYARI: Kötü amaçlı yazılım olabilir! ⚠️")
    print("!" * 50)
    print(f"🔗 Taradığınız link ({link}) veya bağlandığınız halka açık Wi-Fi ağı,")
    print("   verilerinizi ele geçirmeyi amaçlayan bir 'Ortadaki Adam' (MitM) saldırısı")
    print("   veya kötü amaçlı yazılım barındırıyor olabilir.")
    print("   🔒 Bilinmeyen ağlara bağlanmaktan ve bilinmeyen QR kodlarını")
    print("      okutmaktan kaçının.")
    print("=" * 50)

if __name__ == "__main__":
    # Betiği çalıştırmak için gerekli temel kontroller
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProgram kullanıcı tarafından sonlandırıldı.")
        sys.exit(0)
```

### Nasıl Kullanılır?
1. Bilgisayarınızda Python'un kurulu olduğundan emin olun.
2. Yukarıdaki kodu `guvenlik_tarayici.py` adıyla kaydedin.
3. Terminal veya komut istemcisinde `python guvenlik_tarayici.py` komutuyla çalıştırın.

### Önemli Notlar:
- **Wi-Fi Tarama İzinleri:** Linux veya macOS gibi sistemlerde ağ tarama işlemleri bazen yönetici (`sudo`) yetkisi gerektirebilir. Windows'ta genellikle `netsh` komutu standart kullanıcı yetkisiyle çalışır.
- **Gerçek QR Okuma:** Bu betik komut satırında çalışır ve QR okumayı simüle eder. Gerçek bir kamera entegrasyonu için `opencv-python` ve `pyzbar` kütüphaneleri kullanılarak bir görüntü işleme akışı eklenmelidir.
- **Güvenlik Amacı:** Bu tür bir araç, özellikle otel, havalimanı veya kafe gibi halka açık alanlarda kullanıcıları otomatik bağlantı tuzaklarına karşı uyarmak için eğitim veya farkındalık amacıyla kullanılabilir.
