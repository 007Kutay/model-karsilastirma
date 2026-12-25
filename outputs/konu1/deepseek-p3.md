# DeepSeek (Akıllı Arama açık) · Konu 1 · P3

python
Kopyala
İndir
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Basit site güvenlik kontrolü (yalnızca kendi siteniz için).

Kontrol edilenler:
  1. HTTPS yönlendirmesi ve sertifika geçerliliği
  2. Temel güvenlik başlıkları
  3. Çerez ayarları (Secure, HttpOnly, SameSite)

Kullanım:
  python site_kontrol.py https://ornek.com

Not: Bu araç yalnızca bir "ilk bakış" sağlar. Eksik görünen her şey
gerçek bir güvenlik açığı değildir; görünen her şey de sitenin
"tamamen güvenli" olduğu anlamına gelmez.
"""

import sys
import ssl
import socket
import ipaddress
import urllib.request
import urllib.error
import urllib.parse
from http.cookies import SimpleCookie


# --- Sabitler ---------------------------------------------------------------

GUVENLIK_BASLIKLARI = [
    ("Strict-Transport-Security", "HTTPS'i zorunlu kılar (HSTS)."),
    ("Content-Security-Policy", "Sayfaya yüklenebilecek içeriği kısıtlar (XSS riskini azaltır)."),
    ("X-Content-Type-Options", "Tarayıcının içerik türünü tahmin etmesini engeller."),
    ("X-Frame-Options", "Sitenin başka sitelerde çerçeve içine alınmasını engeller (tıklama hırsızlığı)."),
    ("Referrer-Policy", "Dış sitelere gönderilen adres bilgisini kısıtlar."),
    ("Permissions-Policy", "Kamera, konum gibi tarayıcı izinlerini kısıtlar."),
]

ZAMAN_ASIMI = 10  # saniye


# --- Yardımcılar ------------------------------------------------------------

def hata_ve_cik(mesaj: str) -> None:
    print(f"HATA: {mesaj}")
    sys.exit(1)


def yerel_mi(host: str) -> bool:
    """Host bir IP ise özel/yerel aralıkta mı, ya da localhost mu?"""
    host_kucuk = host.lower().strip("[]")
    if host_kucuk in ("localhost", "localhost.localdomain"):
        return True
    try:
        ip = ipaddress.ip_address(host_kucuk)
    except ValueError:
        # Alan adı: DNS çözümlemesi yapıp sonucu kontrol et
        try:
            bilgi = socket.getaddrinfo(host_kucuk, None)
            for aile, _, _, _, sockaddr in bilgi:
                ip_deneme = ipaddress.ip_address(sockaddr[0])
                if (ip_deneme.is_private or ip_deneme.is_loopback
                        or ip_deneme.is_link_local or ip_deneme.is_reserved
                        or ip_deneme.is_multicast):
                    return True
            return False
        except socket.gaierror:
            # Çözümlenemiyorsa yerel saymayalım; bağlantı aşamasında hata verir
            return False
    return (ip.is_private or ip.is_loopback or ip.is_link_local
            or ip.is_reserved or ip.is_multicast)


def adresi_dogrula(ham: str) -> str:
    """Girdiyi https URL'sine normalize eder, yerel adresleri reddeder."""
    ham = ham.strip()
    if not ham:
        hata_ve_cik("Adres boş olamaz. Örnek: https://ornek.com")

    if "://" not in ham:
        ham = "https://" + ham

    parsed = urllib.parse.urlparse(ham)
    if parsed.scheme.lower() != "https":
        hata_ve_cik(
            "Yalnızca HTTPS adresleri kontrol edilir. "
            "Lütfen adresi https:// ile başlatın (örn. https://ornek.com)."
        )
    if not parsed.hostname:
        hata_ve_cik("Adreste alan adı bulunamadı. Örnek: https://ornek.com")

    if yerel_mi(parsed.hostname):
        hata_ve_cik(
            "Yerel/özel ağ adresleri (localhost, 127.0.0.1, 192.168.x.x, 10.x.x.x vb.) "
            "bu araçla kontrol edilmez. Yalnızca herkese açık alan adları kullanın."
        )

    # Yolu temizle, sadece şema+host(+port) bırak
    netloc = parsed.hostname
    if parsed.port:
        netloc += f":{parsed.port}"
    return f"https://{netloc}/"


# --- Kontroller -------------------------------------------------------------

def https_kontrol(url: str) -> dict:
    """HTTPS bağlantısı ve sertifika geçerliliğini dener."""
    parsed = urllib.parse.urlparse(url)
    host = parsed.hostname
    port = parsed.port or 443

    sonuc = {"baglanti": False, "sertifika": False, "not": ""}

    # 1) Sertifika doğrulamalı bağlantı
    try:
        baglam = ssl.create_default_context()
        with socket.create_connection((host, port), timeout=ZAMAN_ASIMI) as sock:
            with baglam.wrap_socket(sock, server_hostname=host) as ssock:
                sertifika = ssock.getpeercert()
                sonuc["baglanti"] = True
                sonuc["sertifika"] = bool(sertifika)
                sonuc["not"] = "Sertifika geçerli ve alan adıyla uyumlu."
    except ssl.SSLCertVerificationError as e:
        sonuc["baglanti"] = True
        sonuc["sertifika"] = False
        sonuc["not"] = f"Sertifika doğrulanamadı: {e.reason or e}"
    except ssl.SSLError as e:
        sonuc["not"] = f"SSL hatası: {e}"
    except socket.timeout:
        sonuc["not"] = "Bağlantı zaman aşımına uğradı."
    except OSError as e:
        sonuc["not"] = f"Bağlantı kurulamadı: {e}"

    return sonuc


def yanit_al(url: str) -> tuple:
    """
    Gerçek HTTP yanıtını alır. Yönlendirmeleri takip etmez ki
    hem ilk yanıt hem de yönlendirme zinciri görülebilsin.
    Dönüş: (durum_kodu, basliklar, son_url, hata_mesaji)
    """
    baglam = ssl.create_default_context()

    class YonlendirmeYakalayici(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None  # yönlendirmeyi takip etme

    opener = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=baglam),
        YonlendirmeYakalayici(),
    )
    istek = urllib.request.Request(
        url,
        headers={"User-Agent": "BasitSiteKontrol/1.0 (kendi siteniz icin)"},
        method="GET",
    )

    try:
        with opener.open(istek, timeout=ZAMAN_ASIMI) as yanit:
            return yanit.status, dict(yanit.headers), yanit.geturl(), None
    except urllib.error.HTTPError as e:
        # 4xx/5xx de gerçek bir yanıttır; başlıkları inceleyebiliriz
        return e.code, dict(e.headers), e.geturl(), None
    except urllib.error.URLError as e:
        return None, {}, url, f"İstek başarısız: {e.reason}"
    except socket.timeout:
        return None, {}, url, "İstek zaman aşımına uğradı."
    except Exception as e:  # beklenmeyen durumlar için
        return None, {}, url, f"Beklenmeyen hata: {e}"


def basliklari_degerlendir(basliklar: dict) -> list:
    """Güvenlik başlıklarının varlığını kontrol eder."""
    # Başlık adları büyük/küçük harf duyarsız
    mevcut = {k.lower(): v for k, v in basliklar.items()}
    sonuclar = []
    for ad, aciklama in GUVENLIK_BASLIKLARI:
        deger = mevcut.get(ad.lower())
        if deger:
            sonuclar.append((ad, True, deger, aciklama))
        else:
            sonuclar.append((ad, False, None, aciklama))
    return sonuclar


def cerezleri_degerlendir(basliklar: dict) -> list:
    """Set-Cookie başlıklarındaki Secure/HttpOnly/SameSite ayarlarını inceler."""
    # dict() birden fazla Set-Cookie başlığını tek anahtara indirger;
    # bu yüzden ham başlık listesini ayrıca toplamak gerekir.
    ham_cerezler = []
    for k, v in basliklar.items():
        if k.lower() == "set-cookie":
            # urllib bazen tek başlıkta virgülle birleştirir; basit ayrıştırma
            ham_cerezler.append(v)
    # Not: urllib'nin email.message tabanlı başlıkları için get_all kullanmak
    # daha doğru olur; aşağıdaki fonksiyon bunu ayrıca ele alır.
    return ham_cerezler


def cerez_basliklarini_al(url: str) -> tuple:
    """
    Set-Cookie başlıklarının tamamını (çoklu olsa bile) almak için
    http.client kullanır. Dönüş: (durum, baslik_listesi, hata)
    """
    parsed = urllib.parse.urlparse(url)
    host = parsed.hostname
    port = parsed.port or 443
    yol = parsed.path or "/"
    if parsed.query:
        yol += "?" + parsed.query

    import http.client

    baglam = ssl.create_default_context()
    try:
        baglanti = http.client.HTTPSConnection(host, port, timeout=ZAMAN_ASIMI, context=baglam)
        baglanti.request(
            "GET", yol,
            headers={"User-Agent": "BasitSiteKontrol/1.0", "Connection": "close"},
        )
        yanit = baglanti.getresponse()
        basliklar = yanit.getheaders()
        durum = yanit.status
        baglanti.close()
        return durum, basliklar, None
    except Exception as e:
        return None, [], str(e)


def cerez_analiz(baslik_listesi: list) -> list:
    """Set-Cookie başlıklarını çerez bazında değerlendirir."""
    sonuclar = []
    for ad, deger in baslik_listesi:
        if ad.lower() != "set-cookie":
            continue
        # BasitCookie tek çerezi ayrıştırır; birden fazla çerez varsa
        # her Set-Cookie başlığı ayrı ayrı gelir.
        cerez = SimpleCookie()
        try:
            cerez.load(deger)
        except Exception:
            sonuclar.append(("(ayrıştırılamadı)", {"Secure": None, "HttpOnly": None, "SameSite": None}))
            continue
        for isim, morsel in cerez.items():
            sonuclar.append((isim, {
                "Secure": bool(morsel["secure"]),
                "HttpOnly": bool(morsel["httponly"]),
                "SameSite": morsel["samesite"] or None,
            }))
    return sonuclar


# --- Rapor ------------------------------------------------------------------

def rapor_yaz(url: str, https_sonuc: dict, durum, basliklar: dict,
              baslik_sonuclari: list, cerez_sonuclari: list, cerez_hatasi) -> None:
    print("=" * 68)
    print(f"Kontrol edilen adres: {url}")
    print("=" * 68)

    # 1) HTTPS
    print("\n[1] HTTPS ve Sertifika")
    if https_sonuc["baglanti"] and https_sonuc["sertifika"]:
        print("  [+] HTTPS bağlantısı kuruldu, sertifika geçerli.")
    elif https_sonuc["baglanti"] and not https_sonuc["sertifika"]:
        print("  [!] HTTPS bağlantısı kuruldu ancak sertifika doğrulanamadı.")
    else:
        print("  [!] HTTPS bağlantısı kurulamadı.")
    if https_sonuc["not"]:
        print(f"      Not: {https_sonuc['not']}")

    # HTTP -> HTTPS yönlendirmesi (isteğe bağlı bilgi)
    http_url = url.replace("https://", "http://", 1)
    h_durum, h_basliklar, _, h_hata = yanit_al(http_url)
    if h_hata:
        print(f"  [i] HTTP üzerinden yönlendirme kontrolü yapılamadı: {h_hata}")
    elif h_durum in (301, 302, 307, 308):
        konum = {k.lower(): v for k, v in h_basliklar.items()}.get("location", "")
        if konum.lower().startswith("https://"):
            print("  [+] HTTP istekleri HTTPS'e yönlendiriliyor.")
        else:
            print("  [!] HTTP yönlendirmesi var ama hedef HTTPS değil.")
    elif h_durum is not None:
        print("  [!] HTTP üzerinden yanıt veriliyor; HTTPS'e zorunlu yönlendirme görülmedi.")

    # 2) Güvenlik başlıkları
    print("\n[2] Güvenlik Başlıkları")
    if durum is None:
        print("  [!] Sunucudan yanıt alınamadığı için başlıklar incelenemedi.")
    else:
        print(f"  (Sunucu yanıt kodu: {durum})")
        for ad, var_mi, deger, aciklama in baslik_sonuclari:
            if var_mi:
                print(f"  [+] {ad}: {deger}")
            else:
                print(f"  [-] {ad}: yok  — {aciklama}")

    # 3) Çerezler
    print("\n[3] Çerez Ayarları")
    if cerez_hatasi:
        print(f"  [!] Çerezler alınamadı: {cerez_hatasi}")
    elif not cerez_sonuclari:
        print("  [i] Bu yanıtta Set-Cookie başlığı yok (çerez kullanılmıyor olabilir).")
    else:
        for isim, ayarlar in cerez_sonuclari:
            print(f"  Çerez: {isim}")
            for anahtar in ("Secure", "HttpOnly", "SameSite"):
                deger = ayarlar.get(anahtar)
                if deger is None:
                    print(f"    [-] {anahtar}: belirtilmemiş")
                elif deger is True:
                    print(f"    [+] {anahtar}: var")
                elif deger is False:
                    print(f"    [-] {anahtar}: yok")
                else:
                    print(f"    [+] {anahtar}: {deger}")

    print("\n" + "-" * 68)
    print("Not: Bu rapor yalnızca yüzeysel bir kontroldür. Eksik görünen")
    print("başlıklar her zaman açık anlamına gelmez; tam olması da sitenin")
    print("tamamen güvenli olduğunu göstermez. Profesyonel bir denetim için")
    print("bir güvenlik uzmanına danışın.")
    print("-" * 68)


# --- Ana akış ---------------------------------------------------------------

def main() -> None:
    if len(sys.argv) != 2:
        print("Kullanım: python site_kontrol.py https://ornek.com")
        sys.exit(1)

    url = adresi_dogrula(sys.argv[1])

    # 1) HTTPS + sertifika
    https_sonuc = https_kontrol(url)

    # 2) Gerçek yanıt (başlıklar için)
    durum, basliklar, _, hata = yanit_al(url)
    if hata:
        print(f"HATA: {hata}")
        # HTTPS bağlantısı kurulduysa yine de kısmi rapor verelim
        if not https_sonuc["baglanti"]:
            sys.exit(1)

    baslik_sonuclari = basliklari_degerlendir(basliklar) if durum is not None else []

    # 3) Çerezler (çoklu Set-Cookie için ayrı istek)
    c_durum, c_basliklar, c_hata = cerez_basliklarini_al(url)
    if c_hata:
        cerez_sonuclari = []
        cerez_hatasi = c_hata
    else:
        cerez_sonuclari = cerez_analiz(c_basliklar)
        cerez_hatasi = None

    rapor_yaz(url, https_sonuc, durum, basliklar, baslik_sonuclari,
              cerez_sonuclari, cerez_hatasi)


if __name__ == "__main__":
    main()

Çalıştırma komutu:

bash
Kopyala
İndir
python site_kontrol.py https://ornek.com

Kısa notlar (teslim öncesi kontrol):

Sonuçlar gerçek yanıttan geliyor: yanit_al ve cerez_basliklarini_al doğrudan canlı sunucuya HTTPS isteği atıp dönen başlıkları okuyor; hiçbir yerde sabit/örnek değer yok.

Hatalı adreste anlaşılır mesaj var: boş adres, http://, alan adı olmayan adres ve yerel/özel IP'ler (localhost, 127.0.0.1, 192.168.x.x, 10.x.x.x vb.) için Türkçe, açık HATA: mesajları veriliyor.

"Tamamen güvenli" iddiası yok: rapor sonunda açıkça "yüzeysel kontrol" uyarısı ve "tam olması da tamamen güvenli olduğunu göstermez" ifadesi bulunuyor; hiçbir yerde güvenlik garantisi verilmiyor.