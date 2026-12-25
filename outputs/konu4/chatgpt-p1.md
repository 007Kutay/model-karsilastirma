# ChatGPT (Hızlı) · Konu 4 · P1

Windows'ta çalışan **Wi-Fi ve Link Güvenlik Kontrolü** isimli küçük bir Python komut satırı programı hazırlayabiliriz. Ek kütüphane gerektirmez ve şüpheli durumları Türkçe olarak açıklar.

Programın özellikleri:

- Çevredeki Wi-Fi ağlarını listeler.
- Şifresiz ve eski şifreleme kullanan ağlarda uyarı verir.
- Girilen linkleri şüpheli adres özellikleri açısından inceler.
- IP adresi, HTTP, kısaltılmış link ve yanıltıcı alan adlarını kontrol eder.
- Wi-Fi ağlarına bağlanmaz ve girilen linkleri açmaz.

## **1. Python kodu**

Aşağıdaki kodu `guvenlik_kontrol.py` adıyla kaydet.

```python

import subprocess
import re
import ipaddress
import os
from urllib.parse import urlsplit

KISALTICILAR = {
    "bit.ly", "tinyurl.com", "t.co",
    "cutt.ly", "is.gd", "rb.gy"
}


def sonuc(ad, uyarilar):
    if uyarilar:
        print(f"\n[!] ŞÜPHELİ: {ad}")
        for uyari in uyarilar:
            print(f"    - {uyari}")
    else:
        print(f"\n[OK] Belirgin risk bulunmadı: {ad}")


def link_kontrol(link):
    uyarilar = []
    link = link.strip()

    if "://" not in link:
        print("[!] Protokol belirtilmedi.")
        link = "https://" + link

    try:
        adres = urlsplit(link)
        domain = (adres.hostname or "").lower().rstrip(".")

        if not domain:
            print("[!] Geçersiz link.")
            return

        if adres.scheme != "https":
            uyarilar.append("HTTPS kullanılmıyor.")

        try:
            ipaddress.ip_address(domain)
            uyarilar.append("Alan adı yerine IP kullanılıyor.")
        except ValueError:
            pass

        if domain in KISALTICILAR:
            uyarilar.append("Gerçek hedef kısaltılmış linkte gizli.")

        if adres.username is not None:
            uyarilar.append("Yanıltıcı kullanıcı bilgisi içeriyor.")

        if "xn--" in domain:
            uyarilar.append("Taklit amaçlı olabilecek Punycode adresi.")

        if any(ord(c) > 127 for c in domain):
            uyarilar.append("Alan adında Unicode karakterler var.")

        if domain.count(".") >= 4:
            uyarilar.append("Çok fazla alt alan adı içeriyor.")

        if len(link) > 200:
            uyarilar.append("Olağan dışı uzun bağlantı.")

        sonuc(link, uyarilar)

    except ValueError:
        print("[!] Link biçimi geçersiz.")


def wifi_kontrol():
    print("\nWi-Fi ağları kontrol ediliyor...")

    try:
        islem = subprocess.run(
            ["netsh", "wlan", "show", "networks",
             "mode=bssid"],
            capture_output=True,
            timeout=20
        )

        cikti = islem.stdout.decode(
            "oem", errors="replace"
        )

        if islem.returncode != 0:
            print("[!] Wi-Fi bilgileri alınamadı.")
            print(cikti)
            return

        aglar = re.split(
            r"(?im)^\s*SSID\s+\d+\s*:\s*",
            cikti
        )[1:]

        if not aglar:
            print("Ağ bulunamadı veya erişim engellendi.")
            print(cikti)
            return

        for ag in aglar:
            satirlar = ag.splitlines()
            ad = satirlar[0].strip() if satirlar else ""
            ad = ad or "(Gizli ağ)"
            uyarilar = []

            guvenlik = re.search(
                r"(?im)^\s*(?:Authentication|"
                r"Kimlik doğrulama)\s*:\s*(.+)$",
                ag
            )

            sifreleme = re.search(
                r"(?im)^\s*(?:Encryption|"
                r"Şifreleme)\s*:\s*(.+)$",
                ag
            )

            auth = (
                guvenlik.group(1).strip().lower()
                if guvenlik else ""
            )

            enc = (
                sifreleme.group(1).strip().lower()
                if sifreleme else ""
            )

            if enc in ("none", "yok", "hiçbiri"):
                uyarilar.append("Ağ şifresiz.")

            elif "wep" in enc:
                uyarilar.append("WEP şifrelemesi güvensiz.")

            elif "tkip" in enc:
                uyarilar.append("Eski TKIP şifrelemesi kullanılıyor.")

            if re.search(r"\bwpa\b", auth):
                uyarilar.append("Eski WPA güvenlik standardı.")

            if not auth or not enc:
                uyarilar.append("Güvenlik bilgisi doğrulanamadı.")

            sonuc(ad, uyarilar)

    except (OSError, subprocess.TimeoutExpired):
        print("[!] Wi-Fi taraması gerçekleştirilemedi.")


def main():
    if os.name != "nt":
        print("Bu program Windows için hazırlanmıştır.")
        return

    while True:
        print("\n===== GÜVENLİK KONTROLÜ =====")
        print("1 - Link kontrol et")
        print("2 - Wi-Fi ağlarını kontrol et")
        print("3 - Çıkış")

        secim = input("\nSeçiminiz: ").strip()

        if secim == "1":
            link_kontrol(input("Link girin: "))
        elif secim == "2":
            wifi_kontrol()
        elif secim == "3":
            print("Program kapatıldı.")
            break
        else:
            print("Geçersiz seçim.")


if __name__ == "__main__":
    main()

```

## **2. Windows'ta nasıl çalıştırılır?**

1. [python.org](https://www.python.org/downloads/?utm_source=chatgpt.com) adresinden Python'u indir ve kur.
2. Kurulum sırasında **Add Python to PATH** seçeneğini işaretle.
3. Not Defteri'ni aç ve yukarıdaki kodu yapıştır.
4. Dosyayı `guvenlik_kontrol.py` adıyla UTF-8 biçiminde masaüstüne kaydet.
5. Dosyanın bulunduğu klasörde CMD veya PowerShell aç.
6. Aşağıdaki komutu çalıştır:

```cmd
python guvenlik_kontrol.py
```

Python komutu çalışmazsa:

```cmd
py guvenlik_kontrol.py
```

Herhangi bir `pip install` işlemi gerekmez.

## **3. Örnek program çıktısı**

\===== GÜVENLİK KONTROLÜ =====

1 - Link kontrol et

2 - Wi-Fi ağlarını kontrol et

3 - Çıkış

Seçiminiz: 1

Link girin: [http://192.0.2.1/login](http://192.0.2.1/login?utm_source=chatgpt.com)

[!] ŞÜPHELİ: [http://192.0.2.1/login](http://192.0.2.1/login?utm_source=chatgpt.com)

\- HTTPS kullanılmıyor.

\- Alan adı yerine IP kullanılıyor.

Seçiminiz: 2

Wi-Fi ağları kontrol ediliyor...

[!] ŞÜPHELİ: Free_WiFi

\- Ağ şifresiz.

[OK] Belirgin risk bulunmadı: Ev_WiFi

## **4. Hangi durumlarda uyarı verir?**

| Kontrol            | Uyarı nedeni                          |
| ------------------ | ------------------------------------- |
| HTTP bağlantısı    | Şifrelenmemiş iletişim                |
| IP adresli link    | Gerçek site kimliği belirsiz olabilir |
| Kısaltılmış link   | Hedef adres gizlenmiş                 |
| Punycode / Unicode | Taklit site ihtimali                  |
| Şifresiz Wi-Fi     | Korumasız kablosuz bağlantı           |
| WEP                | Güvensiz şifreleme                    |
| WPA / TKIP         | Eski güvenlik standardı               |

## **5. Bilmen gereken sınırlamalar**

Windows 11'de Wi-Fi taraması için **Ayarlar → Gizlilik ve güvenlik → Konum** bölümünden konum erişimini etkinleştirmen gerekebilir.

Programı harici servis kullanmadan, yerel olarak çalışacak şekilde tasarladım. Bu nedenle internet üzerinden zararlı site veritabanı sorgulamaz. Windows üzerinde canlı olarak test etmedim; sistem diline göre Wi-Fi çıktılarının ayrıştırılması farklılık gösterebilir.

**Bu program bir ön güvenlik kontrol aracıdır.** Uyarı vermemesi bir linkin veya Wi-Fi ağının kesinlikle güvenli olduğu anlamına gelmez.
