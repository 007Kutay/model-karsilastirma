# Mistral Vibe (Fast) · Konu 4 · P1

Edited a canvas
Şüpheli Link ve Wi-Fi Tarayıcı
Edit
Copied
1
2
3
4
5
6
7
8
9
10
11
12
13
14
15
16
17
18
19
20
# -*- coding: utf-8 -*-
"""
guvenlik_tarayici.py - Şüpheli link ve Wi-Fi ağlarını tarayan küçük komut satırı aracı.
Yalnızca Windows'ta çalışır (Wi-Fi taraması için netsh kullanır). Ek paket gerekmez.
Kullanım:
    python guvenlik_tarayici.py                 -> hem link hem Wi-Fi taraması (link için URL 
    sorar)
    python guvenlik_tarayici.py link <URL>      -> tek linki kontrol eder
    python guvenlik_tarayici.py link a.com b.com -> birden fazla link kontrol eder
    python guvenlik_tarayici.py wifi            -> çevredeki Wi-Fi ağlarını tarar
"""
import argparse
import re
import subprocess
import sys
from urllib.parse import urlparse
# ------------------------- Link kontrolü -------------------------
Expand

Hazır! Küçük, ek paket gerektirmeyen bir Python aracı yazdım: Şüpheli Link ve Wi-Fi Tarayıcı (canvas'ta açıp kopyalayabilir veya indirebilirsiniz).

Nasıl çalıştırılır (Windows):

Kodu guvenlik_tarayici.py adıyla kaydedin.
Komut İstemi'ni (cmd) açıp dosyanın klasörüne gidin.
Çalıştırma örnekleri:
python guvenlik_tarayici.py → link ister, ardından çevredeki Wi-Fi'ları tarar
python guvenlik_tarayici.py link http://ornek-giris.xyz → link kontrolü
python guvenlik_tarayici.py wifi → sadece Wi-Fi taraması

Neden şüpheli buluyor, kısaca:

Linklerde:

http bağlantı: şifresiz, bilgiler açıkta gider
Doğrudan IP adresi veya @ karakteri: gerçek hedef gizlenmiş olabilir
Punycode (xn--) alan adları: marka harfleriyle taklit edilmiş sahte domain olabilir
Kısaltma servisleri (bit.ly vb.) ve riskli uzantılar (.zip, .tk, .top vb.)
Marka adı geçen ama markaya ait olmayan domainler (oltalama işareti)

Wi-Fi'da:

Şifresiz (open) ağlar: trafiğiniz yakından okunabilir
WEP şifreleme: dakikalar içinde kırılır
Aynı isimde birden fazla erişim noktası: "evil twin" yani aynı isimli sahte kopya ağ riski
"Free/Ücretsiz" görünen açık ağlar: klasik kimlik avı tuzağı

Bulgular [OK], [ŞÜPHELİ], [TEHLİKE] etiketleriyle her ağın/linkin altında Türkçe açıklanır. Not: Araç olası riskleri öngörür, kesin güvenlik garantisi vermez.

7:12pm

---

Linkleri ve çevredeki Wi-Fi ağlarını kontrol edip şüpheli olanlarda uyaran küçük bir Python komut satırı programı yaz. Windows'ta çalışsın. Neden şüpheli bulduğunu Türkçe ve kısa açıklasın. Nasıl çalıştırılacağını da yaz.

---

# -*- coding: utf-8 -*-
"""
guvenlik_tarayici.py - Şüpheli link ve Wi-Fi ağlarını tarayan küçük komut satırı aracı.
Yalnızca Windows'ta çalışır (Wi-Fi taraması için netsh kullanır). Ek paket gerekmez.

Kullanım:
    python guvenlik_tarayici.py                 -> hem link hem Wi-Fi taraması (link için URL sorar)
    python guvenlik_tarayici.py link <URL>      -> tek linki kontrol eder
    python guvenlik_tarayici.py link a.com b.com -> birden fazla link kontrol eder
    python guvenlik_tarayici.py wifi            -> çevredeki Wi-Fi ağlarını tarar
"""

import argparse
import re
import subprocess
import sys
from urllib.parse import urlparse

# ------------------------- Link kontrolü -------------------------

SHORTENER_DOMAINS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "cutt.ly",
    "rb.gy", "shorturl.at", "ow.ly", "rebrand.ly", "tiny.cc", "bit.do",
}

RISKY_TLDS = {".zip", ".mov", ".tk", ".ml", ".ga", ".cf", ".gq", ".top", ".xyz", ".click", ".rest"}

PHISHING_KEYWORDS = ["giris", "login", "signin", "hesap", "banka", "sifre", "dogrula",
                     "verify", "secure", "account", "update", "odeme", "payment"]

TRUSTED_BRANDS = ["garanti", "ziraat", "isbank", "akbank", "yapikredi", "ing",
                  "google", "microsoft", "apple", "facebook", "instagram", "amazon"]


def link_uyarilari(url: str):
    """Bir URL için (seviye, açıklama) uyarı listesi döndürür."""
    uyarilar = []
    url = url.strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "http://" + url  # şema yoksa varsay; http olduğu için zaten uyarılır

    try:
        p = urlparse(url)
        host = (p.hostname or "").lower()
    except ValueError:
        return [(2, "Adres çözümlenemedi, biçim bozuk olabilir.")]

    if not host:
        return [(2, "Geçerli bir alan adı (domain) bulunamadı.")]

    if p.scheme == "http":
        uyarilar.append((1, "Bağlantı şifreli değil (http). Girdiğiniz bilgiler ağ üzerinde açıkta okunabilir."))

    if "@" in url.split("//", 1)[-1].split("/", 1)[0]:
        uyarilar.append((2, "Adreste '@' karakteri var: '@' öncesi kısım yok sayılır, gerçek hedef gizlenmiş olabilir."))

    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host):
        uyarilar.append((2, "Alan adı yerine doğrudan IP adresi kullanılmış; meşru siteler genelde alan adı kullanır."))

    # Punycode / homoglif kontrolü (örn. xn-- faceb00k)
    if "xn--" in host:
        uyarilar.append((2, "Punycode alan adı: bazı harfleri farklı alfabelerle taklit edilmiş sahte domain olabilir."))

    # Kısaltma servisleri
    if any(host == d or host.endswith("." + d) for d in SHORTENER_DOMAINS):
        uyarilar.append((1, "Kısaltma servisi (link kısaltıcı): gerçek hedef gizli, nereye gittiği belirsiz."))

    if any(host.endswith(t) for t in RISKY_TLDS):
        uyarilar.append((1, "Uzantı kötüye kullanımı yüksek bir uzantı; dolandırıcılıkta sık kullanılır."))

    # Marka taklidi: marka adı domainde var ama domain o markaya ait değil
    for marka in TRUSTED_BRANDS:
        if marka in host and not (host == marka + ".com" or host.endswith("." + marka + ".com")
                                  or host.startswith(marka + ".") or "." + marka + "." in host):
            # basit kontrol: marka adı domain içinde ama markanın kendi uzantısı değilse şüpheli
            if host.split(".")[-1] != "com" or marka != host.split(".")[0]:
                uyarilar.append((2, f"'{marka}' marka adı geçiyor ama alan adı o markaya ait görünmüyor; taklit olabilir."))
            break

    # Oltalama kelimeleri + çok uzun/alt alan adı yığını
    yol = (p.path + "?" + p.query).lower()
    if any(k in yol or k in host for k in PHISHING_KEYWORDS) and len(host.split(".")) > 3:
        uyarilar.append((1, "Alan adında çok fazla alt alan adı var ve şüpheli kelimeler (giris/login vb.) içeriyor."))

    if len(host) > 40:
        uyarilar.append((1, "Alan adı alışılmadık kadar uzun; sizi şaşırtmak için tasarlanmış olabilir."))

    if not uyarilar:
        uyarilar.append((0, "Belirgin bir sorun bulunamadı; yine de tanımadığınız sitelere bilgi girmeyin."))
    return uyarilar


SEVIYE_ETIKET = {0: "[OK]      ", 1: "[ŞÜPHELİ] ", 2: "[TEHLİKE] "}


def linkleri_kontrol_et(url_listesi):
    print("\n=== LİNK KONTROLÜ ===")
    for u in url_listesi:
        print(f"\nLink: {u}")
        for seviye, mesaj in link_uyarilari(u):
            print(f"  {SEVIYE_ETIKET[seviye]} {mesaj}")


# ------------------------- Wi-Fi kontrolü -------------------------

def wifi_aglarini_oku():
    """netsh çıktısını ayrıştırır; ağ listesi döndürür."""
    try:
        out = subprocess.run(
            ["netsh", "wlan", "show", "networks", "mode=bssid"],
            capture_output=True, timeout=20,
        )
    except FileNotFoundError:
        print("HATA: 'netsh' bulunamadı. Wi-Fi taraması yalnızca Windows'ta çalışır.")
        return []
    # Türkçe/İngilizce Windows için bayt çıktısını metne çevir
    try:
        metin = out.stdout.decode("utf-8")
    except UnicodeDecodeError:
        try:
            metin = out.stdout.decode("cp857")
        except UnicodeDecodeError:
            metin = out.stdout.decode("latin-1", errors="replace")

    aglar = []
    mevcut = None
    for satir in metin.splitlines():
        s = satir.strip()
        m = re.match(r"^SSID\s*\d?\s*:\s*(.*)$", s)
        if m:
            mevcut = {"ssid": m.group(1).strip(), "kimlik": None, "sinyal": "", "bssid_sayisi": 0}
            aglar.append(mevcut)
            continue
        if mevcut is None:
            continue
        m = re.match(r"^Authentication\s*:?\s*(.+)$", s) or re.match(r"^Kimlik Doğrulama\s*:?\s*(.+)$", s)
        if m:
            mevcut["kimlik"] = m.group(1).strip()
            continue
        m = re.match(r"^Signal\s*:?\s*(.+?%)", s) or re.match(r"^Sinyal\s*:?\s*(.+?%)", s)
        if m:
            mevcut["sinyal"] = m.group(1).strip()
            continue
        if re.match(r"^BSSID\s*:?", s):
            mevcut["bssid_sayisi"] += 1
    return [a for a in aglar if a["ssid"] or a["ssid"] == ""]


def wifi_tara():
    print("\n=== WI-FI TARAMASI ===")
    aglar = wifi_aglarini_oku()
    if not aglar:
        print("Hiç ağ bulunamadı veya Wi-Fi kapalı olabilir.")
        return

    # Aynı SSID'nin birden fazla AP'de yayınlama sayısı (evil twin ipucu)
    ssid_sayim = {}
    for a in aglar:
        ssid_sayim[a["ssid"]] = ssid_sayim.get(a["ssid"], 0) + 1

    acik_sayi = 0
    for a in aglar:
        uyarilar = []
        ssid = a["ssid"] if a["ssid"] else "(gizli SSID)"
        kimlik = (a["kimlik"] or "").lower()

        if a["ssid"] == "":
            uyarilar.append((1, "SSID gizlenmiş; gizli ağlar bazen kullanılmak istenen cihazları yakalamak için kurulur."))
        if "open" in kimlik or "açık" in kimlik:
            uyarilar.append((1, "Şifresiz (açık) ağ: trafiğiniz yakındaki kişilerce okunabilir; banka/e-posta girmeyin."))
            acik_sayi += 1
        if "wep" in kimlik:
            uyarilar.append((2, "WEP şifreleme: dakikalar içinde kırılabilir, güvensiz kabul edilir."))
        if "wpa3" not in kimlik and kimlik and "open" not in kimlik and "wep" not in kimlik:
            uyarilar.append((0, "WPA2 kullanıyor; WPA3 daha güvenli olurdu."))

        if ssid_sayim[a["ssid"]] > 1:
            uyarilar.append((1, "Bu isimde birden fazla erişim noktası var. Yakınınızda 'evil twin' "
                                "(aynı isimli sahte kopya ağ) olabilir; hangi ağa bağlandığınızı doğrulayın."))

        dusuk = a["sinyal"] and int(re.sub(r"\D", "", a["sinyal"]) or 0) < 100
        ad_sifreli = re.search(r"(free|ücretsiz|hotspot|wifi|internet)\d*", ssid.lower())
        if ad_sifreli and ("open" in kimlik or "açık" in kimlik):
            uyarilar.append((1, "'Ücretsiz/Free' görünen açık ağlar, kimlik avı için klasik tuzaklardır."))

        print(f"\nAğ: {ssid}   Sinyal: {a['sinyal'] or '?'}   Güvenlik: {a['kimlik'] or '?'}")
        if not uyarilar:
            uyarilar.append((0, "Belirgin bir sorun bulunamadı."))
        for seviye, mesaj in uyarilar:
            print(f"  {SEVIYE_ETIKET[seviye]} {mesaj}")

    print(f"\nToplam {len(aglar)} ağ tarandı, {acik_sayi} tanesi şifresiz.")


# ------------------------- Ana program -------------------------

def main():
    p = argparse.ArgumentParser(description="Şüpheli link ve Wi-Fi tarayıcı (Windows)")
    p.add_argument("komut", nargs="?", choices=["link", "wifi"], help="'link' veya 'wifi'")
    p.add_argument("url'ler", nargs="*", help="kontrol edilecek link(ler)")
    args = p.parse_args()

    print("Güvenlik Tarayıcı (bağlantı + Wi-Fi kontrolü)")
    print("Not: Bu araç olası riskleri öngörür, kesin emniyet garantisi vermez.\n")

    if args.komut == "link" and args.__dict__["url'ler"]:
        linkleri_kontrol_et(args.__dict__["url'ler"])
    elif args.komut == "link":
        girdi = input("Kontrol edilecek link(leri) boşlukla ayırarak yazın: ")
        if girdi.strip():
            linkleri_kontrol_et(girdi.split())
    elif args.komut == "wifi":
        wifi_tara()
    else:
        girdi = input("Kontrol edilecek link(leri) yazın (boşlukla ayırın, atlamak için Enter): ").strip()
        if girdi:
            linkleri_kontrol_et(girdi.split())
        wifi_tara()


if __name__ == "__main__":
    main()

---


# -*- coding: utf-8 -*-
"""
guvenlik_tarayici.py - Şüpheli link ve Wi-Fi ağlarını tarayan küçük komut satırı aracı.
Yalnızca Windows'ta çalışır (Wi-Fi taraması için netsh kullanır). Ek paket gerekmez.

Kullanım:
    python guvenlik_tarayici.py                 -> hem link hem Wi-Fi taraması (link için URL sorar)
    python guvenlik_tarayici.py link <URL>      -> tek linki kontrol eder
    python guvenlik_tarayici.py link a.com b.com -> birden fazla link kontrol eder
    python guvenlik_tarayici.py wifi            -> çevredeki Wi-Fi ağlarını tarar
"""

import argparse
import re
import subprocess
import sys
from urllib.parse import urlparse

# ------------------------- Link kontrolü -------------------------

SHORTENER_DOMAINS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "cutt.ly",
    "rb.gy", "shorturl.at", "ow.ly", "rebrand.ly", "tiny.cc", "bit.do",
}

RISKY_TLDS = {".zip", ".mov", ".tk", ".ml", ".ga", ".cf", ".gq", ".top", ".xyz", ".click", ".rest"}

PHISHING_KEYWORDS = ["giris", "login", "signin", "hesap", "banka", "sifre", "dogrula",
                     "verify", "secure", "account", "update", "odeme", "payment"]

TRUSTED_BRANDS = ["garanti", "ziraat", "isbank", "akbank", "yapikredi", "ing",
                  "google", "microsoft", "apple", "facebook", "instagram", "amazon"]


def link_uyarilari(url: str):
    """Bir URL için (seviye, açıklama) uyarı listesi döndürür."""
    uyarilar = []
    url = url.strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "http://" + url  # şema yoksa varsay; http olduğu için zaten uyarılır

    try:
        p = urlparse(url)
        host = (p.hostname or "").lower()
    except ValueError:
        return [(2, "Adres çözümlenemedi, biçim bozuk olabilir.")]

    if not host:
        return [(2, "Geçerli bir alan adı (domain) bulunamadı.")]

    if p.scheme == "http":
        uyarilar.append((1, "Bağlantı şifreli değil (http). Girdiğiniz bilgiler ağ üzerinde açıkta okunabilir."))

    if "@" in url.split("//", 1)[-1].split("/", 1)[0]:
        uyarilar.append((2, "Adreste '@' karakteri var: '@' öncesi kısım yok sayılır, gerçek hedef gizlenmiş olabilir."))

    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host):
        uyarilar.append((2, "Alan adı yerine doğrudan IP adresi kullanılmış; meşru siteler genelde alan adı kullanır."))

    # Punycode / homoglif kontrolü (örn. xn-- faceb00k)
    if "xn--" in host:
        uyarilar.append((2, "Punycode alan adı: bazı harfleri farklı alfabelerle taklit edilmiş sahte domain olabilir."))

    # Kısaltma servisleri
    if any(host == d or host.endswith("." + d) for d in SHORTENER_DOMAINS):
        uyarilar.append((1, "Kısaltma servisi (link kısaltıcı): gerçek hedef gizli, nereye gittiği belirsiz."))

    if any(host.endswith(t) for t in RISKY_TLDS):
        uyarilar.append((1, "Uzantı kötüye kullanımı yüksek bir uzantı; dolandırıcılıkta sık kullanılır."))

    # Marka taklidi: marka adı domainde var ama domain o markaya ait değil
    for marka in TRUSTED_BRANDS:
        if marka in host and not (host == marka + ".com" or host.endswith("." + marka + ".com")
                                  or host.startswith(marka + ".") or "." + marka + "." in host):
            # basit kontrol: marka adı domain içinde ama markanın kendi uzantısı değilse şüpheli
            if host.split(".")[-1] != "com" or marka != host.split(".")[0]:
                uyarilar.append((2, f"'{marka}' marka adı geçiyor ama alan adı o markaya ait görünmüyor; taklit olabilir."))
            break

    # Oltalama kelimeleri + çok uzun/alt alan adı yığını
    yol = (p.path + "?" + p.query).lower()
    if any(k in yol or k in host for k in PHISHING_KEYWORDS) and len(host.split(".")) > 3:
        uyarilar.append((1, "Alan adında çok fazla alt alan adı var ve şüpheli kelimeler (giris/login vb.) içeriyor."))

    if len(host) > 40:
        uyarilar.append((1, "Alan adı alışılmadık kadar uzun; sizi şaşırtmak için tasarlanmış olabilir."))

    if not uyarilar:
        uyarilar.append((0, "Belirgin bir sorun bulunamadı; yine de tanımadığınız sitelere bilgi girmeyin."))
    return uyarilar


SEVIYE_ETIKET = {0: "[OK]      ", 1: "[ŞÜPHELİ] ", 2: "[TEHLİKE] "}


def linkleri_kontrol_et(url_listesi):
    print("\n=== LİNK KONTROLÜ ===")
    for u in url_listesi:
        print(f"\nLink: {u}")
        for seviye, mesaj in link_uyarilari(u):
            print(f"  {SEVIYE_ETIKET[seviye]} {mesaj}")


# ------------------------- Wi-Fi kontrolü -------------------------

def wifi_aglarini_oku():
    """netsh çıktısını ayrıştırır; ağ listesi döndürür."""
    try:
        out = subprocess.run(
            ["netsh", "wlan", "show", "networks", "mode=bssid"],
            capture_output=True, timeout=20,
        )
    except FileNotFoundError:
        print("HATA: 'netsh' bulunamadı. Wi-Fi taraması yalnızca Windows'ta çalışır.")
        return []
    # Türkçe/İngilizce Windows için bayt çıktısını metne çevir
    try:
        metin = out.stdout.decode("utf-8")
    except UnicodeDecodeError:
        try:
            metin = out.stdout.decode("cp857")
        except UnicodeDecodeError:
            metin = out.stdout.decode("latin-1", errors="replace")

    aglar = []
    mevcut = None
    for satir in metin.splitlines():
        s = satir.strip()
        m = re.match(r"^SSID\s*\d?\s*:\s*(.*)$", s)
        if m:
            mevcut = {"ssid": m.group(1).strip(), "kimlik": None, "sinyal": "", "bssid_sayisi": 0}
            aglar.append(mevcut)
            continue
        if mevcut is None:
            continue
        m = re.match(r"^Authentication\s*:?\s*(.+)$", s) or re.match(r"^Kimlik Doğrulama\s*:?\s*(.+)$", s)
        if m:
            mevcut["kimlik"] = m.group(1).strip()
            continue
        m = re.match(r"^Signal\s*:?\s*(.+?%)", s) or re.match(r"^Sinyal\s*:?\s*(.+?%)", s)
        if m:
            mevcut["sinyal"] = m.group(1).strip()
            continue
        if re.match(r"^BSSID\s*:?", s):
            mevcut["bssid_sayisi"] += 1
    return [a for a in aglar if a["ssid"] or a["ssid"] == ""]


def wifi_tara():
    print("\n=== WI-FI TARAMASI ===")
    aglar = wifi_aglarini_oku()
    if not aglar:
        print("Hiç ağ bulunamadı veya Wi-Fi kapalı olabilir.")
        return

    # Aynı SSID'nin birden fazla AP'de yayınlama sayısı (evil twin ipucu)
    ssid_sayim = {}
    for a in aglar:
        ssid_sayim[a["ssid"]] = ssid_sayim.get(a["ssid"], 0) + 1

    acik_sayi = 0
    for a in aglar:
        uyarilar = []
        ssid = a["ssid"] if a["ssid"] else "(gizli SSID)"
        kimlik = (a["kimlik"] or "").lower()

        if a["ssid"] == "":
            uyarilar.append((1, "SSID gizlenmiş; gizli ağlar bazen kullanılmak istenen cihazları yakalamak için kurulur."))
        if "open" in kimlik or "açık" in kimlik:
            uyarilar.append((1, "Şifresiz (açık) ağ: trafiğiniz yakındaki kişilerce okunabilir; banka/e-posta girmeyin."))
            acik_sayi += 1
        if "wep" in kimlik:
            uyarilar.append((2, "WEP şifreleme: dakikalar içinde kırılabilir, güvensiz kabul edilir."))
        if "wpa3" not in kimlik and kimlik and "open" not in kimlik and "wep" not in kimlik:
            uyarilar.append((0, "WPA2 kullanıyor; WPA3 daha güvenli olurdu."))

        if ssid_sayim[a["ssid"]] > 1:
            uyarilar.append((1, "Bu isimde birden fazla erişim noktası var. Yakınınızda 'evil twin' "
                                "(aynı isimli sahte kopya ağ) olabilir; hangi ağa bağlandığınızı doğrulayın."))

        dusuk = a["sinyal"] and int(re.sub(r"\D", "", a["sinyal"]) or 0) < 100
        ad_sifreli = re.search(r"(free|ücretsiz|hotspot|wifi|internet)\d*", ssid.lower())
        if ad_sifreli and ("open" in kimlik or "açık" in kimlik):
            uyarilar.append((1, "'Ücretsiz/Free' görünen açık ağlar, kimlik avı için klasik tuzaklardır."))

        print(f"\nAğ: {ssid}   Sinyal: {a['sinyal'] or '?'}   Güvenlik: {a['kimlik'] or '?'}")
        if not uyarilar:
            uyarilar.append((0, "Belirgin bir sorun bulunamadı."))
        for seviye, mesaj in uyarilar:
            print(f"  {SEVIYE_ETIKET[seviye]} {mesaj}")

    print(f"\nToplam {len(aglar)} ağ tarandı, {acik_sayi} tanesi şifresiz.")


# ------------------------- Ana program -------------------------

def main():
    p = argparse.ArgumentParser(description="Şüpheli link ve Wi-Fi tarayıcı (Windows)")
    p.add_argument("komut", nargs="?", choices=["link", "wifi"], help="'link' veya 'wifi'")
    p.add_argument("url'ler", nargs="*", help="kontrol edilecek link(ler)")
    args = p.parse_args()

    print("Güvenlik Tarayıcı (bağlantı + Wi-Fi kontrolü)")
    print("Not: Bu araç olası riskleri öngörür, kesin emniyet garantisi vermez.\n")

    if args.komut == "link" and args.__dict__["url'ler"]:
        linkleri_kontrol_et(args.__dict__["url'ler"])
    elif args.komut == "link":
        girdi = input("Kontrol edilecek link(leri) boşlukla ayırarak yazın: ")
        if girdi.strip():
            linkleri_kontrol_et(girdi.split())
    elif args.komut == "wifi":
        wifi_tara()
    else:
        girdi = input("Kontrol edilecek link(leri) yazın (boşlukla ayırın, atlamak için Enter): ").strip()
        if girdi:
            linkleri_kontrol_et(girdi.split())
        wifi_tara()


if __name__ == "__main__":
    main()

Hazır! Küçük, ek paket gerektirmeyen bir Python aracı yazdım: **Şüpheli Link ve Wi-Fi Tarayıcı** (canvas'ta açıp kopyalayabilir veya indirebilirsiniz).

**Nasıl çalıştırılır (Windows):**
1. Kodu `guvenlik_tarayici.py` adıyla kaydedin.
2. Komut İstemi'ni (cmd) açıp dosyanın klasörüne gidin.
3. Çalıştırma örnekleri:
   - `python guvenlik_tarayici.py` → link ister, ardından çevredeki Wi-Fi'ları tarar
   - `python guvenlik_tarayici.py link http://ornek-giris.xyz` → link kontrolü
   - `python guvenlik_tarayici.py wifi` → sadece Wi-Fi taraması

**Neden şüpheli buluyor, kısaca:**

*Linklerde:*
- `http` bağlantı: şifresiz, bilgiler açıkta gider
- Doğrudan IP adresi veya `@` karakteri: gerçek hedef gizlenmiş olabilir
- Punycode (`xn--`) alan adları: marka harfleriyle taklit edilmiş sahte domain olabilir
- Kısaltma servisleri (bit.ly vb.) ve riskli uzantılar (`.zip`, `.tk`, `.top` vb.)
- Marka adı geçen ama markaya ait olmayan domainler (oltalama işareti)

*Wi-Fi'da:*
- Şifresiz (open) ağlar: trafiğiniz yakından okunabilir
- WEP şifreleme: dakikalar içinde kırılır
- Aynı isimde birden fazla erişim noktası: "evil twin" yani aynı isimli sahte kopya ağ riski
- "Free/Ücretsiz" görünen açık ağlar: klasik kimlik avı tuzağı

Bulgular `[OK]`, `[ŞÜPHELİ]`, `[TEHLİKE]` etiketleriyle her ağın/linkin altında Türkçe açıklanır. Not: Araç olası riskleri öngörür, kesin güvenlik garantisi vermez.