# Gemini (Helium) · Konu 1 · P3

Python
#!/usr/bin/env python3
"""
Basit Web Güvenlik Öz-Denetim Aracı
Yalnızca standart kütüphane kullanır. Sadece HTTPS yönlendirmesi/bağlantısı,
temel güvenlik başlıkları ve çerez (Set-Cookie) ayarlarını kontrol eder.
"""

import ipaddress
import socket
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request


def yerel_adres_mi(host: str) -> bool:
    """Verilen alan adının veya IP'nin yerel/özel ağa ait olup olmadığını kontrol eder."""
    kucuk = host.lower().strip("[]")
    if kucuk in {"localhost", "localhost.localdomain"} or kucuk.endswith(".local"):
        return True

    try:
        ip_bilgileri = socket.getaddrinfo(kucuk, None)
    except socket.gaierror as exc:
        raise ValueError(f"Alan adı çözümlenemedi ({host}). Adresi kontrol edin.") from exc

    for bilgi in ip_bilgileri:
        ip_str = bilgi[4][0]
        try:
            ip = ipaddress.ip_address(ip_str)
        except ValueError:
            continue
        if (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_multicast
            or ip.is_reserved
            or ip.is_unspecified
        ):
            return True
    return False


def adresi_hazirla(girdi: str) -> str:
    """Kullanıcı girdisini doğrular ve geçerli bir URL döndürür."""
    url = girdi.strip()
    if not url:
        raise ValueError("Boş adres girdiniz.")

    if "://" not in url:
        url = "https://" + url

    parcalar = urllib.parse.urlparse(url)
    if parcalar.scheme not in {"http", "https"}:
        raise ValueError("Yalnızca http:// veya https:// adresleri desteklenir.")
    if not parcalar.hostname:
        raise ValueError("Geçerli bir alan adı bulunamadı.")

    if yerel_adres_mi(parcalar.hostname):
        raise ValueError(
            "Güvenlik kuralı gereği yerel veya özel ağ adresleri (localhost, 127.0.0.1, 192.168.x.x vb.) taranmaz."
        )

    return url


def istek_gonder(url: str):
    """Gerçek HTTP(S) isteği gönderir; HTTP hata kodlarında (404, 403 vb.) yanıt başlıklarını yine de okur."""
    baglam = ssl.create_default_context()
    istek = urllib.request.Request(
        url,
        headers={"User-Agent": "BasitGuvenlikKontrol/1.0 (Pasif Oz-Denetim)"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(istek, timeout=10, context=baglam) as yanit:
            return yanit.geturl(), yanit.status, yanit.headers
    except urllib.error.HTTPError as exc:
        return exc.geturl(), exc.code, exc.headers
    except urllib.error.URLError as exc:
        raise ConnectionError(f"Siteye bağlanılamadı: {exc.reason}") from exc
    except ssl.SSLError as exc:
        raise ConnectionError(f"SSL/TLS sertifika hatası: {exc}") from exc


def kontrol_et(girdi_url: str) -> None:
    try:
        hedef_url = adresi_hazirla(girdi_url)
    except ValueError as exc:
        print(f"Hata: {exc}")
        return

    print(f"\nKontrol edilen adres: {hedef_url}")
    print("-" * 60)

    try:
        son_url, durum_kodu, basliklar = istek_gonder(hedef_url)
    except ConnectionError as exc:
        print(f"Bağlantı hatası: {exc}")
        return

    son_parcalar = urllib.parse.urlparse(son_url)
    print(f"Ulaşılan son adres : {son_url}")
    print(f"HTTP durum kodu    : {durum_kodu}\n")

    # 1. HTTPS Kontrolü
    print("[1] HTTPS Bağlantısı")
    if son_parcalar.scheme == "https":
        print("  - [TAMAM] Site HTTPS (şifreli bağlantı) üzerinden yanıt verdi.")
    else:
        print("  - [EKSİK] Site şifresiz HTTP üzerinden yanıt verdi. Ziyaretçi verileri düz metin olarak iletilebilir.")

    # 2. Temel Güvenlik Başlıkları
    print("\n[2] Temel Güvenlik Başlıkları")
    baslik_sozlugu = {k.lower(): v for k, v in basliklar.items()}
    beklenenler = [
        (
            "strict-transport-security",
            "Strict-Transport-Security (HSTS)",
            "Tarayıcının siteye her zaman HTTPS ile bağlanmasını zorunlu kılar.",
        ),
        (
            "content-security-policy",
            "Content-Security-Policy (CSP)",
            "Hangi kaynaklardan betik/görsel yüklenebileceğini sınırlar.",
        ),
        (
            "x-frame-options",
            "X-Frame-Options",
            "Sitenizin başka bir sitenin içine gömülmesini (clickjacking) engeller.",
        ),
        (
            "x-content-type-options",
            "X-Content-Type-Options",
            "Tarayıcının dosya türlerini yanlış tahmin etmesini önler (beklenen: nosniff).",
        ),
        (
            "referrer-policy",
            "Referrer-Policy",
            "Başka sitelere geçerken hangi adres bilgisinin paylaşılacağını kontrol eder.",
        ),
    ]

    for anahtar, ad, aciklama in beklenenler:
        deger = baslik_sozlugu.get(anahtar)
        if deger:
            print(f"  - [TAMAM] {ad}: {deger}")
        else:
            print(f"  - [EKSİK] {ad} bulunamadı. ({aciklama})")

    # 3. Çerez (Set-Cookie) Ayarları
    print("\n[3] Çerez (Set-Cookie) Ayarları")
    cerezler = basliklar.get_all("Set-Cookie") or []
    if not cerezler:
        print("  - [BİLGİ] Bu yanıtta herhangi bir çerez (Set-Cookie) gönderilmedi.")
    else:
        for ham_cerez in cerezler:
            parcalar = [p.strip() for p in ham_cerez.split(";")]
            cerez_adi = parcalar[0].split("=", 1)[0]
            ozellikler = {p.lower().split("=", 1)[0] for p in parcalar[1:]}

            eksikler = []
            if "secure" not in ozellikler:
                eksikler.append("Secure (sadece HTTPS ile gönder)")
            if "httponly" not in ozellikler:
                eksikler.append("HttpOnly (JavaScript erişimini kapat)")
            if "samesite" not in ozellikler:
                eksikler.append("SameSite (siteler arası gönderimi sınırla)")

            if eksikler:
                print(f"  - [EKSİK] '{cerez_adi}' çerezinde eksik ayarlar: {', '.join(eksikler)}")
            else:
                print(f"  - [TAMAM] '{cerez_adi}' çerezinde Secure, HttpOnly ve SameSite mevcut.")

    print("\n" + "-" * 60)
    print(
        "Not: Bu araç yalnızca tek bir sayfa yanıtındaki temel ayarları pasif olarak kontrol eder.\n"
        "Eksik görünmemesi sitenin tüm risklerden arındığı anlamına gelmez; kod ve sunucu\n"
        "yapılandırması ayrıca düzenli olarak gözden geçirilmelidir."
    )


def main() -> None:
    if len(sys.argv) > 1:
        hedef = sys.argv[1]
    else:
        hedef = input("Kontrol edilecek site adresini girin (ör. ornek.com): ")
    kontrol_et(hedef)


if __name__ == "__main__":
    main()

Çalıştırma Komutu

Dosyayı site_kontrol.py adıyla kaydedip terminal/komut istemcisinde şu şekilde çalıştırabilirsiniz:

Bash
python site_kontrol.py https://siteniz.com


(Bazı sistemlerde python yerine python3 yazmanız gerekebilir. Adres vermeden çalıştırırsanız program sizden adresi girmenizi ister.)

Teslim Öncesi Kontrol Listesi

Sonuçlar gerçek yanıttan mı geliyor? Evet; urllib.request.urlopen ile hedefe doğrudan GET isteği atılır, dönen son URL, HTTP durum kodu ve yanit.headers (HTTPError dahil) üzerinden gerçek başlıklar okunur.

Hatalı adreste anlaşılır mesaj var mı? Evet; boş adres, desteklenmeyen protokol, çözümlenemeyen alan adı, yerel/özel IP (localhost, 127.0.0.1, 192.168.x.x vb.), SSL hatası ve bağlantı zaman aşımı için doğrudan Türkçe açıklamalar yazdırılır.

"Tamamen güvenli" gibi bir iddia var mı? Hayır; çıktı sonunda bu kontrolün yalnızca tek sayfalık pasif bir başlık/çerez taraması olduğu ve eksik çıkmamasının tüm risklerin bittiği anlamına gelmediği açıkça belirtilir.