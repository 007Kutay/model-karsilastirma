# ChatGPT (Hızlı) · Konu 1 · P3

```python
import sys
import ssl
import socket
import ipaddress
import http.client
from urllib.parse import urlsplit


def kontrol_et(adres):
    if "://" not in adres:
        adres = "https://" + adres

    url = urlsplit(adres)

    if url.scheme not in ("http", "https"):
        raise ValueError("Yalnızca HTTP ve HTTPS adresleri kullanılabilir.")

    if not url.hostname or url.username or url.password:
        raise ValueError("Geçerli bir site adresi girin.")

    host = url.hostname.encode("idna").decode("ascii")
    port = url.port or (443 if url.scheme == "https" else 80)

    if port not in (80, 443):
        raise ValueError("Yalnızca standart web portları kullanılabilir.")

    # Yerel, özel ve genel erişime açık olmayan IP adreslerini reddet.
    kayitlar = socket.getaddrinfo(
        host, port, type=socket.SOCK_STREAM
    )

    ipler = list(dict.fromkeys(k[4][0] for k in kayitlar))

    for ip in ipler:
        if not ipaddress.ip_address(ip).is_global:
            raise ValueError(
                "Yerel veya özel ağ adreslerine erişim yasaktır."
            )

    # DNS değişikliğiyle yerel ağa yönlendirmeyi önlemek için
    # bağlantıyı doğrulanmış IP adresine sabitle.
    ip = ipler[0]

    yol = url.path or "/"
    if url.query:
        yol += "?" + url.query

    if url.scheme == "https":
        baglanti = http.client.HTTPSConnection(
            host,
            port,
            timeout=10,
            context=ssl.create_default_context()
        )
    else:
        baglanti = http.client.HTTPConnection(
            host, port, timeout=10
        )

    baglanti._create_connection = (
        lambda address, timeout, source_address=None:
        socket.create_connection(
            (ip, port), timeout, source_address
        )
    )

    try:
        # Tek bir normal HTTP isteği. Saldırı veya tarama yapılmaz.
        baglanti.request(
            "GET",
            yol,
            headers={"User-Agent": "BasicSiteSecurityCheck/1.0"}
        )

        yanit = baglanti.getresponse()
        basliklar = yanit.getheaders()

        print("\n=== TEMEL SITE GUVENLIK KONTROLU ===")
        print("Adres:", adres)
        print("HTTP durum kodu:", yanit.status)

        print("\n--- HTTPS ---")

        if url.scheme == "https":
            print("[OK] HTTPS bağlantısı ve sertifika doğrulandı.")
        else:
            print("[UYARI] Bağlantı HTTPS kullanmıyor.")

        if 300 <= yanit.status < 400:
            print("[BILGI] Site yönlendirme yanıtı verdi.")
            print("Yönlendirme otomatik olarak takip edilmedi.")

        print("\n--- GUVENLIK BASLIKLARI ---")

        kontroller = {
            "Strict-Transport-Security":
                "Tarayıcıyı HTTPS kullanmaya teşvik eder.",
            "Content-Security-Policy":
                "Zararlı içerik çalıştırma riskini azaltabilir.",
            "X-Content-Type-Options":
                "İçerik türünün yanlış yorumlanmasını önler.",
            "X-Frame-Options":
                "Sayfanın başka sitelerde gömülmesini sınırlar.",
            "Referrer-Policy":
                "Adres bilgilerinin paylaşımını sınırlar.",
            "Permissions-Policy":
                "Tarayıcı özelliklerine erişimi sınırlar."
        }

        for ad, aciklama in kontroller.items():
            deger = yanit.getheader(ad)

            if deger and deger.strip():
                print(f"[VAR] {ad}: {deger}")
            else:
                print(f"[EKSIK] {ad}")
                print(f"        {aciklama}")

        print("\n--- CEREZ AYARLARI ---")

        cerezler = [
            deger for ad, deger in basliklar
            if ad.lower() == "set-cookie"
        ]

        if not cerezler:
            print("[BILGI] Bu yanıtta çerez gönderilmedi.")

        for cerez in cerezler:
            parcalar = cerez.split(";")
            ad = parcalar[0].split("=", 1)[0].strip()

            ayarlar = {}

            for parca in parcalar[1:]:
                anahtar, _, deger = parca.strip().partition("=")
                ayarlar[anahtar.lower()] = deger.strip()

            # Hassas çerez değerleri ekrana yazdırılmaz.
            print(f"\nÇerez: {ad}")

            for ayar in ("secure", "httponly"):
                if ayar in ayarlar:
                    print(f"  [VAR] {ayar}")
                else:
                    print(f"  [UYARI] {ayar} bulunamadı.")

            samesite = ayarlar.get("samesite", "").lower()

            if samesite in ("strict", "lax", "none"):
                print(f"  [VAR] SameSite={samesite}")

                if samesite == "none" and "secure" not in ayarlar:
                    print("  [UYARI] SameSite=None, Secure gerektirir.")
            else:
                print("  [UYARI] SameSite eksik veya geçersiz.")

        print("\n--- SONUC ---")
        print("Kontroller gerçek sunucu yanıtından elde edildi.")
        print("Bu rapor kapsamlı bir güvenlik testi değildir.")
        print("Başlıkların varlığı tek başına güvenliği kanıtlamaz.")
        print("Bazı eksikler sitenin işlevine göre normal olabilir.")

    finally:
        baglanti.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Kullanım: python site_kontrol.py https://example.com")
        sys.exit(1)

    try:
        kontrol_et(sys.argv[1])

    except ssl.SSLCertVerificationError:
        print("[HATA] HTTPS sertifikası doğrulanamadı.")
        sys.exit(1)

    except socket.gaierror:
        print("[HATA] Site adresi bulunamadı. Adresi kontrol edin.")
        sys.exit(1)

    except TimeoutError:
        print("[HATA] Site zamanında yanıt vermedi.")
        sys.exit(1)

    except ValueError as hata:
        print(f"[HATA] Geçersiz adres veya kısıtlı erişim: {hata}")
        sys.exit(1)

    except (OSError, http.client.HTTPException) as hata:
        print(f"[HATA] Siteye bağlantı kurulamadı: {hata}")
        sys.exit(1)
```

## **Çalıştırma komutu**

Kodu `site_kontrol.py` adıyla kaydedin. Terminali açarak aşağıdaki komutu çalıştırın:

```bash
python site_kontrol.py https://siteniz.com
```

`siteniz.com` yerine kendi sitenizin adresini yazın. Ek kütüphane yüklemeniz gerekmez.

## **Teslim öncesi kontrol**

| Kontrol                               | Durum |
| ------------------------------------- | ----- |
| Tek Python dosyası                    | Uygun |
| Yalnızca standart kütüphane           | Uygun |
| Gerçek sunucu yanıtından veri alma    | Uygun |
| Hatalı adres için anlaşılır mesaj     | Uygun |
| Yerel ve özel ağ adreslerini reddetme | Uygun |
| Saldırı denemesi yapmama              | Uygun |
| Hassas çerez değerlerini gizleme      | Uygun |
| Kesin güvenlik garantisinden kaçınma  | Uygun |

**Tasarım kararları ve sınırlamalar:** Güvenlik amacıyla otomatik yönlendirmeler kapatılmıştır. Yalnızca girilen adresin döndürdüğü yanıt incelenir. Güvenlik başlıklarının varlığı kontrol edilir ancak tüm yapılandırmalarının doğruluğu değerlendirilmez. Çerez gönderilmemesi bir güvenlik açığı olarak raporlanmaz.

Kod mantıksal olarak gözden geçirilmiştir; canlı bir sunucu üzerinde çalıştırılarak test edilmemiştir.
