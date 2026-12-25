# DeepSeek (Akıllı Arama açık) · Konu 4 · P1

Wi-Fi Ağ Kontrol Aracı

Aşağıdaki program Windows'ta netsh komutunu kullanarak çevredeki Wi-Fi ağlarını listeler ve bazı temel kriterlere göre şüpheli olanları işaretler.

Kod (wifi_checker.py)
python
Kopyala
İndir
import subprocess
import re
import sys
import os

# Şüpheli SSID kalıpları (küçük harfle karşılaştırılır)
SUSPICIOUS_KEYWORDS = [
    "free", "ucretsiz", "bedava", "public", "guest", "misafir",
    "open", "hotspot", "wifi-free", "internet", "hack", "test"
]

# Şüpheli sayılabilecek şifreleme türleri
WEAK_AUTH = ["Açık", "Open", "WEP"]

# Türkçe/İngilizce karakterleri güvenli hale getir
def safe(s):
    return s.encode("utf-8", errors="replace").decode("utf-8")


def get_wifi_networks():
    """netsh ile çevredeki Wi-Fi ağlarını döndürür."""
    try:
        # /f utf8 çıktıyı UTF-8 verir
        result = subprocess.run(
            ["netsh", "wlan", "show", "networks", "mode=Bssid"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
    except FileNotFoundError:
        print("HATA: netsh bulunamadı. Bu araç yalnızca Windows'ta çalışır.")
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        print("HATA: Wi-Fi bilgisi alınamadı.")
        print("  Kablosuz adaptör kapalı veya yönetici izni gerekebilir.")
        print(f"  Detay: {e}")
        sys.exit(1)

    return parse_networks(result.stdout)


def parse_networks(output):
    """netsh çıktısını ayrıştırıp ağ listesi döndürür."""
    networks = []
    current = None

    for line in output.splitlines():
        line = line.strip()
        if not line:
            continue

        # SSID satırı (BSSID satırından ayırmak için ': ' ve öncesi SSID olmalı)
        m = re.match(r"^SSID\s+\d+\s*:\s*(.*)$", line)
        if m:
            if current:
                networks.append(current)
            ssid = m.group(1).strip()
            current = {"ssid": ssid, "auth": "", "enc": "", "signal": "", "bssids": 0}
            continue

        if current is None:
            continue

        m = re.match(r"^Authentication\s*:\s*(.*)$", line)
        if m:
            current["auth"] = m.group(1).strip()
            continue

        m = re.match(r"^Encryption\s*:\s*(.*)$", line)
        if m:
            current["enc"] = m.group(1).strip()
            continue

        m = re.match(r"^Signal\s*:\s*(.*)$", line)
        if m:
            # İlk sinyal değerini al
            if not current["signal"]:
                current["signal"] = m.group(1).strip()
            continue

        if line.startswith("BSSID"):
            current["bssids"] += 1

    if current:
        networks.append(current)

    return networks


def analyze(net):
    """Ağı inceler ve (şüpheli mi, neden listesi) döndürür."""
    reasons = []
    ssid_lower = net["ssid"].lower()

    # 1) SSID boş olamaz
    if not net["ssid"]:
        reasons.append("SSID gizli/boş (kimliğini saklıyor olabilir)")

    # 2) Şifreleme zayıf mı?
    auth_lower = net["auth"].lower()
    enc_lower = net["enc"].lower()

    if "open" in auth_lower or "açık" in auth_lower:
        reasons.append("Ağ şifresiz (Open) — trafiğiniz dinlenebilir")
    elif "wep" in enc_lower or "wep" in auth_lower:
        reasons.append("WEP şifreleme kullanılıyor — kırılması çok kolay")
    elif "wpa" not in auth_lower and "wpa" not in enc_lower:
        reasons.append("Bilinmeyen/zayıf kimlik doğrulama türü")

    # 3) Şüpheli anahtar kelimeler
    for kw in SUSPICIOUS_KEYWORDS:
        if kw in ssid_lower:
            reasons.append(f"SSID'de '{kw}' kelimesi var (sahte/ücretsiz ağ olabilir)")
            break

    # 4) Aynı SSID için çok fazla BSSID (sahte AP / evil twin işareti)
    if net["bssids"] > 1:
        reasons.append(
            f"Aynı SSID için {net['bssids']} farklı BSSID var "
            "(sahte erişim noktası / evil twin riski)"
        )

    # 5) Çok güçlü sinyal + şifresiz birleşimi zaten 2. maddede yakalanıyor.
    # Ek olarak: sinyal çok yüksekse ve isim genel geçerse uyarı
    if net["signal"] and net["signal"].endswith("%"):
        try:
            sig = int(net["signal"].rstrip("%"))
            if sig >= 90 and any(k in ssid_lower for k in ("free", "public", "guest")):
                reasons.append("Çok güçlü sinyal + genel isim (yakın sahte AP olabilir)")
        except ValueError:
            pass

    return len(reasons) > 0, reasons


def main():
    print("=" * 60)
    print(" Wi-Fi Ağ Kontrol Aracı")
    print("=" * 60)

    networks = get_wifi_networks()

    if not networks:
        print("Hiç Wi-Fi ağı bulunamadı.")
        print("Kablosuz adaptörün açık olduğundan emin olun.")
        return

    print(f"{len(networks)} ağ bulundu.\n")

    suspicious_count = 0
    for i, net in enumerate(networks, 1):
        is_suspicious, reasons = analyze(net)
        tag = "[ŞÜPHELİ]" if is_suspicious else "[OK]     "

        if is_suspicious:
            suspicious_count += 1

        ssid_display = safe(net["ssid"]) if net["ssid"] else "(gizli)"
        print(f"{i:2d}. {tag} SSID: {ssid_display}")
        print(f"       Kimlik Doğrulama : {safe(net['auth']) or '-'}")
        print(f"       Şifreleme        : {safe(net['enc']) or '-'}")
        print(f"       Sinyal           : {net['signal'] or '-'}")
        print(f"       BSSID sayısı     : {net['bssids']}")

        if is_suspicious:
            print("       Neden şüpheli:")
            for r in reasons:
                print(f"         - {safe(r)}")
        print()

    print("=" * 60)
    print(f"Toplam: {len(networks)} ağ | Şüpheli: {suspicious_count}")
    print("=" * 60)


if __name__ == "__main__":
    main()
Nasıl Çalıştırılır?
1. Gereksinim

Windows 10/11

Python 3.7+ (kurulu değilse: https://www.python.org/downloads/ — kurulumda "Add Python to PATH" işaretli olsun)

Ekstra paket gerekmez (yalnızca standart kütüphane)

2. Dosyayı kaydet

Yukarıdaki kodu wifi_checker.py adıyla bir klasöre kaydet (örn. C:\wifi_checker.py).

3. Çalıştır

Komut İstemi (CMD) veya PowerShell aç:

cmd
Kopyala
İndir
cd C:\
python wifi_checker.py

Not: Bazı sistemlerde netsh wlan show networks için yönetici izni gerekmez, ama adaptör kapalıysa hata verir. Hata alırsan CMD'yi "Yönetici olarak çalıştır" ile açmayı dene.

4. Örnek çıktı
text
Kopyala
İndir
============================================================
 Wi-Fi Ağ Kontrol Aracı
============================================================
5 ağ bulundu.

 1. [OK]      SSID: Evim_5G
       Kimlik Doğrulama : WPA2-Personal
       Şifreleme        : CCMP
       Sinyal           : 88%
       BSSID sayısı     : 1

 2. [ŞÜPHELİ] SSID: Free_WiFi
       Kimlik Doğrulama : Open
       Şifreleme        : None
       Sinyal           : 95%
       BSSID sayısı     : 1
       Neden şüpheli:
         - Ağ şifresiz (Open) — trafiğiniz dinlenebilir
         - SSID'de 'free' kelimesi var (sahte/ücretsiz ağ olabilir)
         - Çok güçlü sinyal + genel isim (yakın sahte AP olabilir)
============================================================
Toplam: 5 ağ | Şüpheli: 1
============================================================
Şüpheli Sayılma Kriterleri (Türkçe Özet)

Şifresiz (Open) ağlar – trafiğiniz kolayca dinlenebilir.

WEP şifreleme – günümüzde saniyeler içinde kırılabilir.

Şüpheli SSID isimleri – free, guest, public, bedava, hack gibi kelimeler sahte ağlarda sık kullanılır.

Aynı SSID için birden fazla BSSID – "evil twin" (sahte erişim noktası) saldırısı işareti olabilir.

Çok güçlü sinyal + genel isim – yanınızda kurulmuş sahte bir AP olabilir.

⚠️ Bu araç yardımcı bir uyarı sistemidir, kesin güvenlik analizi yapmaz. Kurumsal ortamlarda WIDS/WIPS veya profesyonel araçlar (örn. Wireshark, Kismet) tercih edilmelidir.