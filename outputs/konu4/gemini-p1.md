# Gemini (Helium) · Konu 4 · P1

Aşağıdaki program, harici bir kütüphane gerektirmeden (sadece Python'ın standart modülleriyle) Windows'ta çalışır. Hem girdiğiniz linkleri hem de Windows'un netsh komutunu kullanarak çevrenizdeki Wi-Fi ağlarını tarayıp şüpheli durumları kısa Türkçe açıklamalarla raporlar.

1. Kod (guvenlik_kontrol.py)

Bu kodu kopyalayıp guvenlik_kontrol.py adıyla kaydedin:

Python
import ipaddress
import re
import subprocess
from urllib.parse import urlparse

# Bilinen link kısaltma servisleri ve şüpheli anahtar kelimeler
KISALTMALAR = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "rb.gy", "cutt.ly"}
SUPHELI_KELIMELER = {
    "login", "signin", "verify", "update", "secure", "account", "bank",
    "giris", "hesap", "dogrula", "guncelle", "kargo", "odul", "hediye", "bedava"
}
TUZAK_WIFI_KELIMELER = {"free", "ucretsiz", "bedava", "public", "guest", "misafir", "halka acik"}


def link_kontrol(url: str) -> None:
    if not url.startswith(("http://", "https://")):
        url = "http://" + url

    parsed = urlparse(url)
    domain = (parsed.hostname or "").lower()
    tam_adres = url.lower()
    nedenler = []

    if not domain:
        print("\n[!] Geçersiz bir link girdiniz.")
        return

    if parsed.scheme == "http":
        nedenler.append("Şifresiz bağlantı (HTTP) kullanıyor; verileriniz dinlenebilir.")

    if "@" in url:
        nedenler.append("Linkte '@' işareti var; gerçek hedef adres gizlenmiş olabilir.")

    try:
        ipaddress.ip_address(domain)
        nedenler.append("Alan adı yerine doğrudan IP adresi kullanılmış (oltalama belirtisi).")
    except ValueError:
        pass

    if domain.startswith("xn--") or ".xn--" in domain:
        nedenler.append("Benzer görünümlü sahte karakterler (punycode) içeriyor olabilir.")

    if domain in KISALTMALAR:
        nedenler.append("Kısaltılmış link; gideceğiniz gerçek site gizli.")

    if domain.count(".") >= 3:
        nedenler.append("Çok fazla alt alan adı (subdomain) var; gerçek site taklit ediliyor olabilir.")

    bulunan_kelimeler = [k for k in SUPHELI_KELIMELER if k in tam_adres]
    if bulunan_kelimeler:
        nedenler.append(f"Oltalama sitelerinde sık geçen kelimeler var: {', '.join(bulunan_kelimeler)}.")

    if len(url) > 75:
        nedenler.append("Link alışılmadık derecede uzun; zararlı parametreler gizlenmiş olabilir.")

    print(f"\n--- Link Analizi: {url} ---")
    if nedenler:
        print("⚠️  DURUM: ŞÜPHELİ")
        for n in nedenler:
            print(f"  - {n}")
    else:
        print("✅ DURUM: Belirgin bir şüpheli işaret bulunamadı.")


def wifi_kontrol() -> None:
    print("\nÇevredeki Wi-Fi ağları taranıyor...")
    try:
        cikti = subprocess.check_output(
            ["netsh", "wlan", "show", "networks", "mode=bssid"],
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="ignore",
        )
    except FileNotFoundError:
        print("[!] 'netsh' komutu bulunamadı. Bu özellik sadece Windows'ta çalışır.")
        return
    except subprocess.CalledProcessError:
        print("[!] Wi-Fi taranamadı. Wi-Fi kartınızın açık olduğundan emin olun.")
        return

    # Her bir ağ bloğunu ayrıştır
    bloklar = re.split(r"\nSSID \d+ : ", "\n" + cikti)[1:]
    if not bloklar:
        print("Çevrede görünür bir Wi-Fi ağı bulunamadı.")
        return

    aglar = []
    ssid_sayaci = {}

    for blok in bloklar:
        satirlar = blok.splitlines()
        ssid = satirlar[0].strip() or "(Gizli Ağ)"
        auth_match = re.search(r"Authentication\s*:\s*(.+)", blok, re.IGNORECASE) or \
                     re.search(r"Kimlik doğrulama\s*:\s*(.+)", blok, re.IGNORECASE)
        auth = auth_match.group(1).strip() if auth_match else "Bilinmiyor"

        enc_match = re.search(r"Encryption\s*:\s*(.+)", blok, re.IGNORECASE) or \
                    re.search(r"Şifreleme\s*:\s*(.+)", blok, re.IGNORECASE)
        enc = enc_match.group(1).strip() if enc_match else "Bilinmiyor"

        aglar.append((ssid, auth, enc))
        ssid_sayaci[ssid] = ssid_sayaci.get(ssid, 0) + 1

    print(f"\nBulunan ağ sayısı: {len(aglar)}\n")
    for ssid, auth, enc in aglar:
        nedenler = []
        auth_low = auth.lower()
        enc_low = enc.lower()
        ssid_low = ssid.lower()

        if "open" in auth_low or "açık" in auth_low:
            nedenler.append("Şifresiz (Açık) ağ; ağdaki diğer kişiler trafiğinizi görebilir.")
        if "wep" in auth_low or "wep" in enc_low:
            nedenler.append("Çok eski ve kolay kırılan WEP şifreleme kullanıyor.")
        if "tkip" in enc_low:
            nedenler.append("Eski ve zayıf TKIP şifreleme kullanıyor.")
        if any(k in ssid_low for k in TUZAK_WIFI_KELIMELER):
            nedenler.append("Adı 'ücretsiz/misafir' gibi tuzak (sahte erişim noktası) olabilecek bir kelime içeriyor.")
        if ssid_sayaci.get(ssid, 0) > 1 and ssid != "(Gizli Ağ)":
            nedenler.append("Aynı isimde birden fazla ağ görünüyor (Evil Twin / kopya ağ ihtimali).")

        if nedenler:
            print(f"⚠️  {ssid}  [{auth} / {enc}] -> ŞÜPHELİ")
            for n in nedenler:
                print(f"    - {n}")
        else:
            print(f"✅ {ssid}  [{auth} / {enc}] -> Güvenli görünüyor")


def main() -> None:
    while True:
        print("\n=== Güvenlik Kontrol Aracı ===")
        print("1) Link kontrol et")
        print("2) Çevredeki Wi-Fi ağlarını tara")
        print("3) Çıkış")
        secim = input("Seçiminiz (1-3): ").strip()

        if secim == "1":
            url = input("Kontrol edilecek linki girin: ").strip()
            if url:
                link_kontrol(url)
        elif secim == "2":
            wifi_kontrol()
        elif secim == "3":
            print("Çıkılıyor...")
            break
        else:
            print("Lütfen 1, 2 veya 3 girin.")


if __name__ == "__main__":
    main()

2. Nasıl Çalıştırılır?

Python'ın kurulu olduğundan emin olun: Başlat menüsüne cmd yazıp Komut İstemi'ni açın ve şu komutu girin:

DOS
python --version


Eğer sürüm numarası (örneğin Python 3.12.x) görünüyorsa hazırsınız.

Dosyayı kaydedin: Yukarıdaki kodu Not Defteri veya VS Code ile guvenlik_kontrol.py olarak (uzantısının .py.txt olmamasına dikkat ederek) Masaüstüne kaydedin.

Programı çalıştırın: Komut İstemi'nde dosyanın olduğu klasöre gidip çalıştırın:

DOS
cd Desktop
python guvenlik_kontrol.py


Menüden 1 yazıp link yapıştırabilir veya 2 yazıp Wi-Fi taraması başlatabilirsiniz.

Not: Windows'un bazı sürümlerinde Konum hizmetleri kapalıysa netsh wlan show networks çevredeki ağları listelemeyebilir. Böyle bir durumda Ayarlar > Gizlilik ve güvenlik > Konum bölümünden konum erişimini geçici olarak açabilirsiniz. Ayrıca bu araç sadece temel sezgisel (kural tabanlı) kontroller yapar; kesin antivirüs veya güvenlik duvarı yerine geçmez.