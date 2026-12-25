# ChatGPT (Hızlı) · Konu 4 · P3

```python
# guvenlik.py
# Python 3.10+ | Windows | Yalnızca standart kütüphane

import argparse
import ipaddress
import re
import subprocess
from urllib.parse import urlsplit


# Taklit edilme ihtimali bulunan bazı bilinen markalar
MARKALAR = {
    "paypal": ("paypal.com",),
    "google": ("google.com", "google.com.tr"),
    "microsoft": ("microsoft.com", "live.com", "outlook.com"),
    "apple": ("apple.com", "icloud.com"),
    "amazon": ("amazon.com", "amazon.com.tr"),
    "instagram": ("instagram.com",),
    "facebook": ("facebook.com",),
    "netflix": ("netflix.com",),
}


def link_kontrol(adres):
    adres = adres.strip()
    uyarilar = []

    try:
        if "://" not in adres:
            adres = "https://" + adres

        url = urlsplit(adres)
        alan = (url.hostname or "").lower().rstrip(".")

        if not alan or any(c.isspace() for c in adres):
            print("Adres geçersiz veya hatalı yazılmış olabilir.")
            return

        if url.scheme not in ("http", "https"):
            print("Desteklenmeyen adres türü.")
            return

        # Geçersiz port numaralarını kontrol et.
        _ = url.port

    except ValueError:
        print("Adres geçersiz veya hatalı yazılmış olabilir.")
        return

    if url.scheme == "http":
        uyarilar.append("Adres HTTPS kullanmıyor.")

    if url.username is not None:
        uyarilar.append("Adres yanıltıcı kullanıcı bilgisi içeriyor.")

    try:
        ipaddress.ip_address(alan)
        uyarilar.append("Site adı yerine doğrudan IP adresi kullanılıyor.")
    except ValueError:
        pass

    if "xn--" in alan or not alan.isascii():
        uyarilar.append("Alan adında benzer görünümlü karakterler olabilir.")

    if alan.count("-") >= 3:
        uyarilar.append("Alan adında çok sayıda tire bulunuyor.")

    # Harflere benzeyen rakamları karşılaştır.
    donusum = str.maketrans({
        "0": "o",
        "1": "l",
        "3": "e",
        "4": "a",
        "5": "s",
        "7": "t",
    })

    benzer_alan = alan.translate(donusum)

    for marka, resmi_adresler in MARKALAR.items():
        resmi = any(
            alan == site or alan.endswith("." + site)
            for site in resmi_adresler
        )

        if marka in benzer_alan and not resmi:
            uyarilar.append(
                f"Alan adı {marka} markasını taklit ediyor olabilir."
            )

    print(f"İncelenen alan adı: {alan}")

    if uyarilar:
        print("[UYARI] Bu adres şüpheli olabilir.")

        for uyari in uyarilar:
            print(f" - {uyari}")

        print("Kişisel bilgilerinizi veya şifrenizi girmeden önce")
        print("adresi resmi kaynaklardan doğrulayın.")
    else:
        print("Adresin yazılışında belirgin bir şüphe bulunamadı.")
        print("Bu sonuç, sitenin güvenli olduğunu garanti etmez.")

    print("Bağlantı açılmadı.")


def wifi_kontrol():
    try:
        sonuc = subprocess.run(
            ["netsh", "wlan", "show", "networks"],
            capture_output=True,
            timeout=15,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )

        # Windows konsolunun yerel karakter kodlamasını kullan.
        cikti = sonuc.stdout.decode("oem", errors="replace")

    except (OSError, subprocess.TimeoutExpired):
        print("Wi-Fi bilgileri alınamadı.")
        return

    if sonuc.returncode != 0:
        print("Wi-Fi ağları listelenemedi.")
        print("Wi-Fi kapalı veya erişim izni eksik olabilir.")
        return

    aglar = []
    mevcut = None

    for satir in cikti.splitlines():
        satir = satir.strip()

        eslesme = re.match(
            r"^SSID\s+\d+\s*:\s*(.*)$",
            satir,
            re.IGNORECASE,
        )

        if eslesme:
            mevcut = {
                "ad": eslesme.group(1).strip(),
                "kimlik": "",
                "sifreleme": "",
            }
            aglar.append(mevcut)
            continue

        if mevcut is None or ":" not in satir:
            continue

        anahtar, deger = satir.split(":", 1)
        anahtar = anahtar.strip().casefold()
        deger = deger.strip().casefold()

        if anahtar in ("authentication", "kimlik doğrulama"):
            mevcut["kimlik"] = deger

        elif anahtar in ("encryption", "şifreleme"):
            mevcut["sifreleme"] = deger

    gorunen_aglar = [ag for ag in aglar if ag["ad"]]

    if not gorunen_aglar:
        print("Görünen Wi-Fi ağı bulunamadı veya liste alınamadı.")
        print("Wi-Fi kapalı ya da erişim izni eksik olabilir.")
        return

    print("Görünen Wi-Fi ağları:")
    print("-" * 45)

    for ag in gorunen_aglar:
        kimlik = ag["kimlik"]
        sifreleme = ag["sifreleme"]

        acik = kimlik in ("open", "açık")
        sifresiz = sifreleme in ("none", "yok", "hiçbiri")

        if acik and sifresiz:
            durum = "[UYARI: ŞİFRESİZ AĞ]"
        elif not kimlik or not sifreleme:
            durum = "[Güvenlik durumu belirlenemedi]"
        elif acik or sifresiz:
            durum = "[Güvenlik durumunu doğrulayın]"
        else:
            durum = "[Koruma bildiriliyor]"

        print(f"{ag['ad']} - {durum}")

    print("-" * 45)
    print("Şifresiz ağlarda hassas işlemlerden kaçının.")
    print("Hiçbir ağa bağlanılmadı.")


def main():
    parser = argparse.ArgumentParser(
        description="Basit bağlantı ve Wi-Fi güvenlik uyarı aracı."
    )

    komutlar = parser.add_subparsers(
        dest="komut",
        required=True,
    )

    link = komutlar.add_parser(
        "link", help="Adresin yazılışını kontrol eder."
    )
    link.add_argument("adres")

    komutlar.add_parser(
        "wifi", help="Görünen Wi-Fi ağlarını listeler."
    )

    args = parser.parse_args()

    if args.komut == "link":
        link_kontrol(args.adres)
    elif args.komut == "wifi":
        wifi_kontrol()


if __name__ == "__main__":
    main()
```

## **Kullanım örnekleri**

Kodu `guvenlik.py` adıyla kaydedin ve Windows CMD veya PowerShell üzerinden çalıştırın.

### **1. Link kontrolü**

Komut:

```powershell
python guvenlik.py link paypa1-giris.com
```

Beklenen çıktı:

```plaintext
İncelenen alan adı: paypa1-giris.com
[UYARI] Bu adres şüpheli olabilir.
 - Alan adı paypal markasını taklit ediyor olabilir.
Kişisel bilgilerinizi veya şifrenizi girmeden önce
adresi resmi kaynaklardan doğrulayın.
Bağlantı açılmadı.
```

### **2. Wi-Fi kontrolü**

Komut:

```powershell
python guvenlik.py wifi
```

Temsili çıktı:

```plaintext
Görünen Wi-Fi ağları:
---------------------------------------------
Kafe_Misafir - [UYARI: ŞİFRESİZ AĞ]
Ev_WiFi - [Koruma bildiriliyor]
Ofis_WiFi - [Koruma bildiriliyor]
---------------------------------------------
Şifresiz ağlarda hassas işlemlerden kaçının.
Hiçbir ağa bağlanılmadı.
```

## **Teslim öncesi kontrol**

| Kontrol                                             | Sonuç                                           |
| --------------------------------------------------- | ----------------------------------------------- |
| `paypa1-giris.com` uyarı veriyor mu?                | Evet, `1` harf benzerliğiyle yakalanıyor. |
| `https://www.paypal.com` gereksiz uyarı veriyor mu? | Hayır.                                    |
| Wi-Fi kapalıyken çöküyor mu?                        | Hata yönetimi mevcut.                           |
| “Şüpheli olabilir” ifadesi kullanılıyor mu?         | Evet.                                     |
| Bağlantılar açılıyor mu?                            | Hayır.                                          |
| Herhangi bir Wi-Fi ağına bağlanılıyor mu?           | Hayır.                                          |
| Harici Python kütüphanesi gerekiyor mu?             | Hayır.                                          |
| Tek dosya mı?                                       | Evet.                                           |

**Test notu:** Kontroller kod mantığı üzerinden yapılmıştır. Gerçek bir Windows cihazında çalıştırma testi yapılmamıştır.

**Windows uyumluluğu:** Bazı Windows 11 sürümlerinde Wi-Fi ağlarını listelemek için konum izni gerekebilir. Program bu izinleri kendiliğinden değiştirmez.

[image](https://www.google.com/s2/favicons?domain=https://learn.microsoft.com\&sz=32)

Microsoft Learn+1



**Tasarım tercihleri ve sınırlamalar:** Marka listesi örnek olarak belirlenmiştir. Wi-Fi çıktılarının Türkçe ve İngilizce olması desteklenmiştir. Adres kontrolü basit yazım kurallarına dayanır; yanlış uyarılar verebilir veya bazı zararlı adresleri tespit edemeyebilir.

Program bir güvenlik farkındalığı aracıdır; antivirüs veya kapsamlı zararlı bağlantı tespit sistemi değildir.
