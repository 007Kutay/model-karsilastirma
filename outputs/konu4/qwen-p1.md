# Qwen3.7-Plus · Konu 4 · P1

İşte Windows üzerinde çalışacak, bağımlılık gerektirmeyen (sadece Python'ın kendi kütüphanelerini kullanan), hem çevredeki Wi-Fi ağlarını tarayan hem de yapıştırdığınız linkleri analiz eden küçük bir komut satırı aracı. 

Şüpheli durumları (şifresiz ağlar, sahte hotspot isimleri, HTTP linkleri, IP adresli linkler, şüpheli uzantılar vb.) tespit eder ve **nedenini kısa bir Türkçe cümleyle** açıklar.

### Python Kodu (`guvenlik_tarama.py`)

```python
import subprocess
import re
from urllib.parse import urlparse

def wifi_aglarini_tara():
    print("\n📡 ÇEVREDEKİ Wİ-Fİ AĞLARI TARANIYOR...")
    şüpheli_ağlar = []
    
    try:
        # 'oem' kodlaması Windows'un yerel dil ayarına (Türkçe/İngilizce) göre doğru çıktıyı verir.
        cikti = subprocess.check_output(['netsh', 'wlan', 'show', 'networks'], text=True, encoding='oem', errors='ignore')
        
        bloklar = cikti.strip().split('\n\n')
        for blok in bloklar:
            ssid = None
            auth = None
            
            for satir in blok.split('\n'):
                if satir.strip().startswith('SSID'):
                    ssid = satir.split(':', 1)[1].strip()
                # Hem İngilizce hem Türkçe Windows çıktısını destekler
                if 'Doğrulama' in satir or 'Authentication' in satir:
                    auth = satir.split(':', 1)[1].strip()
            
            if ssid:
                sebepler = []
                
                # 1. Şifresiz Ağ Kontrolü
                if auth in ['Açık', 'Open', 'Yok', 'None']:
                    sebepler.append("Şifresiz (Açık) ağ. Verileriniz başkaları tarafından kolayca çalınabilir.")
                
                # 2. Taklit / Halka Açık Hotspot İsimleri
                taklit_kelimeler = ['free', 'guest', 'airport', 'starbucks', 'hotel', 'ücretsiz', 'misafir', 'market', 'cafe']
                if any(kelime in ssid.lower() for kelime in taklit_kelimeler):
                    sebepler.append("Halka açık ağ taklidi olabilir. 'Evim' veya 'Ofis' adında değilse dikkatli olun.")
                
                # 3. Yazıcı / Direkt Bağlantı Ağları
                if ssid.startswith('HP-') or ssid.startswith('DIRECT-') or 'Print' in ssid:
                    sebepler.append("Bu bir yazıcı veya cihaz yayınını (Wi-Fi Direct) olabilir, güvenli internet sağlamaz.")
                
                if sebepler:
                    şüpheli_ağlar.append((ssid, sebepler))
                    
        if not şüpheli_ağlar:
            print("✅ Çevredeki ağlarda bariz bir şüpheli durum bulunamadı.")
        else:
            for ag, sebepler in şüpheli_ağlar:
                print(f"\n⚠️  ŞÜPHELİ AĞ: [{ag}]")
                for sebep in sebepler:
                    print(f"   ➤ {sebep}")
                    
    except Exception as e:
        print(f"❌ Wi-Fi taranamadı (Adaptör kapalı olabilir veya hata oluştu): {e}")

def link_kontrol_et(url):
    print(f"\n🔗 LİNK ANALİZ EDİLİYOR: {url}")
    if not url.startswith('http'):
        url = 'http://' + url
        
    parsed = urlparse(url)
    domain = parsed.netloc
    sebepler = []
    
    # 1. HTTPS Kontrolü
    if not parsed.scheme == 'https':
        sebepler.append("Bağlantı şifrelenmemiş (HTTP). Girdiğiniz veriler okunabilir.")
        
    # 2. IP Adresi Kontrolü
    if re.match(r'^\d{1,3}(\.\d{1,3}){3}$', domain):
        sebepler.append("Domain yerine direkt IP adresi kullanılmış. Bu genellikle oltalama (phishing) taktiğidir.")
        
    # 3. Şüpheli Uzantı (TLD) Kontrolü
    uzanti = domain.split('.')[-1]
    tehlikeli_uzantilar = ['zip', 'mov', 'top', 'xyz', 'country', 'click', 'link', 'su']
    if uzanti in tehlikeli_uzantilar:
        sebepler.append(f"Uzantısı (.{uzanti}) son dönemde dolandırıcılar tarafından sıkça kullanılıyor.")
        
    # 4. Alt Alan (Subdomain) Sayısı
    if domain.count('.') > 3:
        sebepler.append("Link aşırı fazla alt alan (subdomain) içeriyor. Gerçek siteyi gizlemek için kullanılmış olabilir.")
        
    # 5. URL Kısaltıcılar
    kisalticilar = ['bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'is.gd', 'ly.com']
    if any(k in domain for k in kisalticilar):
        sebepler.append("Kısaltılmış link. Nereye gittiğiniz gizlenmiş durumda.")

    if sebepler:
        print(f"\n⚠️  ŞÜPHELİ LİNK TESPİT EDİLDİ!")
        for sebep in sebepler:
            print(f"   ➤ {sebep}")
    else:
        print("✅ Link yapısı standart görünüyor. (Yine de bilmediğiniz sitelere kişisel bilgilerinizi girmeyin.)")

def main():
    print("="*45)
    print("       HIZLI GÜVENLİK TARAMA ARACI (Windows)")
    print("="*45)
    
    wifi_aglarini_tara()
    
    print("\n" + "-"*45)
    link = input("\n🔍 Kontrol etmek istediğiniz linki yapıştırın (veya Enter'a basıp geçin): ").strip()
    if link:
        link_kontrol_et(link)
    else:
        print("Link girilmedi, geçiliyor.")
        
    print("\n" + "="*45)
    print("Tarama tamamlandı. İyi günler!")

if __name__ == "__main__":
    main()
```

### Nasıl Çalıştırılır?

1. **Python'un Yüklü Olduğundan Emin Olun:** 
   Komut istemcisini (CMD) açıp `python --version` yazın. Eğer bir sürüm numarası görüyorsanız Python yüklüdür. (Yüklü değilse [python.org](https://www.python.org/) adresinden indirirken *"Add Python to PATH"* kutucuğunu işaretlemeyi unutmayın).
2. **Kodu Kaydedin:** 
   Yukarıdaki kodu kopyalayın ve bilgisayarınızda `guvenlik_tarama.py` adıyla bir metin belgesine kaydedin.
3. **Çalıştırın:**
   * Kodun bulunduğu klasörde boş bir yere `Shift` tuşuna basılı tutarak **Sağ Tıklayın** ve *"PowerShell penceresini burada aç"* veya *"Terminalde aç"* deyin. (Veya CMD'yi açıp `cd` komutuyla klasöre gidin).
   * Şu komutu yazıp Enter'a basın:
     ```bash
     python guvenlik_tarama.py
     ```

### Program Neleri "Şüpheli" Bulur?
* **Wi-Fi İçin:** Şifresi olmayan (Açık/Open) ağları, "Free", "Guest", "Ücretsiz" gibi halka açık hotspot taklidi yapan isimleri ve doğrudan cihaz/yazıcı yayınlarını (HP-Print, DIRECT) uyarı olarak verir.
* **Linkler İçin:** `HTTPS` yerine `HTTP` kullananları, domain yerine direkt IP adresi (örn: `192.168.x.x` veya `45.xx.xx.xx`) içerenleri, `.zip`, `.top`, `.xyz` gibi kötüye kullanıma açık uzantıları, aşırı uzun alt alanlı (subdomain) linkleri ve `bit.ly` gibi hedefi gizleyen kısaltıcıları flag'ler.
