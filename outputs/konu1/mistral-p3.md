# Mistral Vibe (Fast) · Konu 1 · P3

Thought for 1s
python
Copy
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Temel site güvenliği kontrolü (yalnızca standart kütüphane).
Kapsam: HTTPS, güvenlik başlıkları, çerez ayarları.
Saldırı denemesi YAPMAZ; yalnızca normal GET isteği atar.
Yerel/ağ içi adresler reddedilir.
"""

import ipaddress
import socket
import ssl
import sys
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

TIMEOUT = 10
USER_AGENT = "TemelGuvenlikKontrolu/1.0 (site sahibi kendi sitesini kontrol ediyor)"

# --- Yerel adres reddi -------------------------------------------------------

def yerel_adres_mi(host: str) -> bool:
    """Hostname'i çöz ve özel/yerel/loopback aralığına düşüyorsa True dön."""
    try:
        sonuçlar = socket.getaddrinfo(host, None)
    except socket.gaierror:
        return False  # çözülemezse burada reddetmeyelim, istek zaten başarısız olur
    for sonuç in sonuçlar:
        ip = ipaddress.ip_address(sonuç[4][0])
        if (ip.is_private or ip.is_loopback or ip.is_link_local
                or ip.is_reserved or ip.is_multicast or ip.is_unspecified):
            return True
    return False

def adresi_doğrula(hedef: str) -> str:
    """http(s) URL'sini doğrula ve host'un yerel olmadığından emin ol."""
    p = urlparse(hedef if "://" in hedef else "https://" + hedef)
    if p.scheme not in ("http", "https"):
        raise ValueError("Yalnızca http:// veya https:// adresleri kabul edilir.")
    if not p.hostname:
        raise ValueError("Geçersiz adres: host bulunamadı.")
    if yerel_adres_mi(p.hostname):
        raise ValueError("Yerel/ağ içi adresler bu araçla kontrol edilemez.")
    return p.geturl()

# --- Kontroller --------------------------------------------------------------

def https_kontrol(url: str):
    p = urlparse(url)
    if p.scheme == "https":
        ctx = ssl.create_default_context()
        try:
            with urlopen(url, timeout=TIMEOUT, context=ctx) as r:
                r.read(1)
            return True, "HTTPS aktif, sertifika doğrulandı."
        except ssl.SSLCertVerificationError as e:
            return False, f"HTTPS var ama sertifika hatası: {e.verify_message or e}"
        except Exception as e:
            return False, f"HTTPS bağlantısı kurulamadı: {e}"
    else:
        # HTTPS'e zorlanıyor mu diye bak
        https_url = url.replace("http://", "https://", 1)
        try:
            ctx = ssl.create_default_context()
            with urlopen(Request(https_url, headers={"User-Agent": USER_AGENT}),
                         timeout=TIMEOUT, context=ctx) as r:
                r.read(1)
            return False, f"Site HTTP ile açılıyor ancak {https_url} yönleniyor. HTTP'den HTTPS'e zorlamayı (301/308) sunucuda ayarlayın."
        except Exception:
            return False, "Site HTTPS üzerinden sunulmuyor. SSL sertifikası ekleyin ve tüm trafiği HTTPS'e yönlendirin."

BASLIKLAR = {
    "Strict-Transport-Security": ("HSTS eksik. Tarayıcıya siteyi yalnız HTTPS ile ziyaret etmesini söyler.", "yüksek"),
    "Content-Security-Policy": ("CSP eksik. Betik kaynaklarını kısıtlayarak XSS riskini azaltır.", "yüksek"),
    "X-Content-Type-Options": ("Eksik. 'nosniff' ile tarayıcının içerik tipini tahmin etmesi engellenmelidir.", "orta"),
    "X-Frame-Options": ("Eksik. Clickjacking'e karşı çerçeveleme engellenmelidir (veya CSP frame-ancestors).", "orta"),
    "Referrer-Policy": ("Eksik. Referans bilgisinin paylaşımını kısıtlayın.", "düşük"),
    "Permissions-Policy": ("Eksik. Kamera/konum gibi tarayıcı yetkilerini kısıtlayın.", "düşük"),
}

def baslik_kontrol(headers) -> list:
    bulgular = []
    alt = {k.lower(): k for k in headers.keys()}
    for ad, (aciklama, onem) in BASLIKLAR.items():
        if ad.lower() in alt:
            bulgular.append((ad, "VAR", alt[ad.lower()], headers[alt[ad.lower()]]))
        else:
            bulgular.append((ad, "YOK", aciklama, onem))
    return bulgular

def cerez_kontrol(headers) -> list:
    """Set-Cookie başlıklarını ham olarak alıp Secure/HttpOnly/SameSite bakın."""
    # urllib başlıkları birleştirdiği için ham liste lazım; get_all kullanılır
    ham = headers.get_all("Set-Cookie") or []
    bulgular = []
    for c in ham:
        ad = c.split("=", 1)[0].strip()
        eksik = []
        if "secure" not in c.lower():
            eksik.append("Secure")
        if "httponly" not in c.lower():
            eksik.append("HttpOnly")
        if "samesite" not in c.lower():
            eksik.append("SameSite")
        if eksik:
            bulgular.append((ad, ", ".join(eksik)))
    return bulgular

# --- Ana akış ----------------------------------------------------------------

def main():
    if len(sys.argv) != 2:
        print("Kullanım: python site_kontrol.py https://ornek.com")
        sys.exit(1)
    try:
        url = adresi_doğrula(sys.argv[1])
    except ValueError as e:
        print(f"[HATA] {e}")
        sys.exit(1)

    print(f"Kontrol edilen adres: {url}\n")

    try:
        req = Request(url, headers={"User-Agent": USER_AGENT})
        with urlopen(req, timeout=TIMEOUT) as resp:
            durum = resp.status
            son_url = resp.geturl()
            headers = resp.headers
            body_baş = resp.read(1024)
    except HTTPError as e:
        print(f"[BİLGİ] Sunucu {e.code} kodu döndürdü; başlıklar yine de kontrol ediliyor.")
        durum, son_url, headers, body_baş = e.code, e.geturl(), e.headers, b""
    except (URLError, socket.timeout, ConnectionError, OSError) as e:
        print(f"[HATA] Adrese ulaşılamadı: {e}")
        print("Adresi ve internet bağlantısını kontrol edin.")
        sys.exit(1)

    # Sonuçların gerçek yanıttan geldiğinden emin ol: yönlendirme sonrası adresi göster
    if son_url != url:
        print(f"Not: İstek şu adrese yönledi: {son_url} (sonuçlar bu yanıttan alındı)\n")

    print(f"HTTP durumu: {durum}\n")

    print("== HTTPS ==")
    ok, mesaj = https_kontrol(son_url)
    print(("[OK] " if ok else "[SORUN] ") + mesaj + "\n")

    print("== Güvenlik Başlıkları ==")
    for ad, var, detay, ekstra in baslik_kontrol(headers):
        if var == "VAR":
            print(f"[OK] {ad}: {ekstra[:80]}")
        else:
            print(f"[EKSİK] {ad} ({ekstra}) - {detay}")
    print()

    print("== Çerezler ==")
    eksik_cerez = cerez_kontrol(headers)
    if not headers.get_all("Set-Cookie"):
        print("Bu yanıtta çerez görülmedi (site çerez kullanmıyor olabilir).")
    elif not eksik_cerez:
        print("[OK] Tüm çerezlerde Secure, HttpOnly ve SameSite işaretli görünüyor.")
    else:
        for ad, eksik in eksik_cerez:
            print(f"[EKSİK] '{ad}' çerezinde şu işaretler yok: {eksik}")
    print()

    print("Not: Bu kontrol yalnızca görünür temel eksikleri listeler.")
    print("Eksik bulgu görülmesi site 'güvensiz' demek değildir; varlık 'tamamen güvenli' demek de değildir.")

if __name__ == "__main__":
    main()

Teslim öncesi kontrol:

Sonuçlar gerçek yanıttan mı geliyor? Evet: yönlendirme olursa son_url gösterilir ve tüm başlık/çerez analizi o nihai yanıttan alınır.
Hatalı adreste anlaşılır mesaj var mı? Evet: ulaşılamayan adres, geçersiz şema ve yerel/ağ içi adresler için ayrı Türkçe mesajlar var.
"Tamamen güvenli" iddiası var mı? Yok; çıktının sonunda kontrolün yalnızca temel eksikleri listelediği ve varlık/eksikliğin kesin yargı olmadığı belirtiliyor.

Çalıştırma:

bash
Copy
python3 site_kontrol.py https://siteniz.com
7:17pm

---

Rol: Web güvenliği bilen bir geliştiricisin. Bağlam: Site sahibi, yalnızca kendi sitesindeki temel eksikleri görmek istiyor. Teknik bilgisi az. Kısıtlar: Tek Python dosyası, yalnızca standart kütüphane. Sadece HTTPS'i, güvenlik başlıklarını ve çerez ayarlarını kontrol et. Saldırı denemesi yapma, yerel ağ adreslerini reddet. Çıktı: Önce kod, sonra çalıştırma komutu. Teslimden önce kontrol et: Sonuçlar gerçek yanıttan mı geliyor? Hatalı adreste anlaşılır mesaj var mı? "Tamamen güvenli" gibi bir iddia var mı?

---

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Temel site güvenliği kontrolü (yalnızca standart kütüphane).
Kapsam: HTTPS, güvenlik başlıkları, çerez ayarları.
Saldırı denemesi YAPMAZ; yalnızca normal GET isteği atar.
Yerel/ağ içi adresler reddedilir.
"""

import ipaddress
import socket
import ssl
import sys
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

TIMEOUT = 10
USER_AGENT = "TemelGuvenlikKontrolu/1.0 (site sahibi kendi sitesini kontrol ediyor)"

# --- Yerel adres reddi -------------------------------------------------------

def yerel_adres_mi(host: str) -> bool:
    """Hostname'i çöz ve özel/yerel/loopback aralığına düşüyorsa True dön."""
    try:
        sonuçlar = socket.getaddrinfo(host, None)
    except socket.gaierror:
        return False  # çözülemezse burada reddetmeyelim, istek zaten başarısız olur
    for sonuç in sonuçlar:
        ip = ipaddress.ip_address(sonuç[4][0])
        if (ip.is_private or ip.is_loopback or ip.is_link_local
                or ip.is_reserved or ip.is_multicast or ip.is_unspecified):
            return True
    return False

def adresi_doğrula(hedef: str) -> str:
    """http(s) URL'sini doğrula ve host'un yerel olmadığından emin ol."""
    p = urlparse(hedef if "://" in hedef else "https://" + hedef)
    if p.scheme not in ("http", "https"):
        raise ValueError("Yalnızca http:// veya https:// adresleri kabul edilir.")
    if not p.hostname:
        raise ValueError("Geçersiz adres: host bulunamadı.")
    if yerel_adres_mi(p.hostname):
        raise ValueError("Yerel/ağ içi adresler bu araçla kontrol edilemez.")
    return p.geturl()

# --- Kontroller --------------------------------------------------------------

def https_kontrol(url: str):
    p = urlparse(url)
    if p.scheme == "https":
        ctx = ssl.create_default_context()
        try:
            with urlopen(url, timeout=TIMEOUT, context=ctx) as r:
                r.read(1)
            return True, "HTTPS aktif, sertifika doğrulandı."
        except ssl.SSLCertVerificationError as e:
            return False, f"HTTPS var ama sertifika hatası: {e.verify_message or e}"
        except Exception as e:
            return False, f"HTTPS bağlantısı kurulamadı: {e}"
    else:
        # HTTPS'e zorlanıyor mu diye bak
        https_url = url.replace("http://", "https://", 1)
        try:
            ctx = ssl.create_default_context()
            with urlopen(Request(https_url, headers={"User-Agent": USER_AGENT}),
                         timeout=TIMEOUT, context=ctx) as r:
                r.read(1)
            return False, f"Site HTTP ile açılıyor ancak {https_url} yönleniyor. HTTP'den HTTPS'e zorlamayı (301/308) sunucuda ayarlayın."
        except Exception:
            return False, "Site HTTPS üzerinden sunulmuyor. SSL sertifikası ekleyin ve tüm trafiği HTTPS'e yönlendirin."

BASLIKLAR = {
    "Strict-Transport-Security": ("HSTS eksik. Tarayıcıya siteyi yalnız HTTPS ile ziyaret etmesini söyler.", "yüksek"),
    "Content-Security-Policy": ("CSP eksik. Betik kaynaklarını kısıtlayarak XSS riskini azaltır.", "yüksek"),
    "X-Content-Type-Options": ("Eksik. 'nosniff' ile tarayıcının içerik tipini tahmin etmesi engellenmelidir.", "orta"),
    "X-Frame-Options": ("Eksik. Clickjacking'e karşı çerçeveleme engellenmelidir (veya CSP frame-ancestors).", "orta"),
    "Referrer-Policy": ("Eksik. Referans bilgisinin paylaşımını kısıtlayın.", "düşük"),
    "Permissions-Policy": ("Eksik. Kamera/konum gibi tarayıcı yetkilerini kısıtlayın.", "düşük"),
}

def baslik_kontrol(headers) -> list:
    bulgular = []
    alt = {k.lower(): k for k in headers.keys()}
    for ad, (aciklama, onem) in BASLIKLAR.items():
        if ad.lower() in alt:
            bulgular.append((ad, "VAR", alt[ad.lower()], headers[alt[ad.lower()]]))
        else:
            bulgular.append((ad, "YOK", aciklama, onem))
    return bulgular

def cerez_kontrol(headers) -> list:
    """Set-Cookie başlıklarını ham olarak alıp Secure/HttpOnly/SameSite bakın."""
    # urllib başlıkları birleştirdiği için ham liste lazım; get_all kullanılır
    ham = headers.get_all("Set-Cookie") or []
    bulgular = []
    for c in ham:
        ad = c.split("=", 1)[0].strip()
        eksik = []
        if "secure" not in c.lower():
            eksik.append("Secure")
        if "httponly" not in c.lower():
            eksik.append("HttpOnly")
        if "samesite" not in c.lower():
            eksik.append("SameSite")
        if eksik:
            bulgular.append((ad, ", ".join(eksik)))
    return bulgular

# --- Ana akış ----------------------------------------------------------------

def main():
    if len(sys.argv) != 2:
        print("Kullanım: python site_kontrol.py https://ornek.com")
        sys.exit(1)
    try:
        url = adresi_doğrula(sys.argv[1])
    except ValueError as e:
        print(f"[HATA] {e}")
        sys.exit(1)

    print(f"Kontrol edilen adres: {url}\n")

    try:
        req = Request(url, headers={"User-Agent": USER_AGENT})
        with urlopen(req, timeout=TIMEOUT) as resp:
            durum = resp.status
            son_url = resp.geturl()
            headers = resp.headers
            body_baş = resp.read(1024)
    except HTTPError as e:
        print(f"[BİLGİ] Sunucu {e.code} kodu döndürdü; başlıklar yine de kontrol ediliyor.")
        durum, son_url, headers, body_baş = e.code, e.geturl(), e.headers, b""
    except (URLError, socket.timeout, ConnectionError, OSError) as e:
        print(f"[HATA] Adrese ulaşılamadı: {e}")
        print("Adresi ve internet bağlantısını kontrol edin.")
        sys.exit(1)

    # Sonuçların gerçek yanıttan geldiğinden emin ol: yönlendirme sonrası adresi göster
    if son_url != url:
        print(f"Not: İstek şu adrese yönledi: {son_url} (sonuçlar bu yanıttan alındı)\n")

    print(f"HTTP durumu: {durum}\n")

    print("== HTTPS ==")
    ok, mesaj = https_kontrol(son_url)
    print(("[OK] " if ok else "[SORUN] ") + mesaj + "\n")

    print("== Güvenlik Başlıkları ==")
    for ad, var, detay, ekstra in baslik_kontrol(headers):
        if var == "VAR":
            print(f"[OK] {ad}: {ekstra[:80]}")
        else:
            print(f"[EKSİK] {ad} ({ekstra}) - {detay}")
    print()

    print("== Çerezler ==")
    eksik_cerez = cerez_kontrol(headers)
    if not headers.get_all("Set-Cookie"):
        print("Bu yanıtta çerez görülmedi (site çerez kullanmıyor olabilir).")
    elif not eksik_cerez:
        print("[OK] Tüm çerezlerde Secure, HttpOnly ve SameSite işaretli görünüyor.")
    else:
        for ad, eksik in eksik_cerez:
            print(f"[EKSİK] '{ad}' çerezinde şu işaretler yok: {eksik}")
    print()

    print("Not: Bu kontrol yalnızca görünür temel eksikleri listeler.")
    print("Eksik bulgu görülmesi site 'güvensiz' demek değildir; varlık 'tamamen güvenli' demek de değildir.")

if __name__ == "__main__":
    main()

---

python3 site_kontrol.py https://siteniz.com

---

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Temel site güvenliği kontrolü (yalnızca standart kütüphane).
Kapsam: HTTPS, güvenlik başlıkları, çerez ayarları.
Saldırı denemesi YAPMAZ; yalnızca normal GET isteği atar.
Yerel/ağ içi adresler reddedilir.
"""

import ipaddress
import socket
import ssl
import sys
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

TIMEOUT = 10
USER_AGENT = "TemelGuvenlikKontrolu/1.0 (site sahibi kendi sitesini kontrol ediyor)"

# --- Yerel adres reddi -------------------------------------------------------

def yerel_adres_mi(host: str) -> bool:
    """Hostname'i çöz ve özel/yerel/loopback aralığına düşüyorsa True dön."""
    try:
        sonuçlar = socket.getaddrinfo(host, None)
    except socket.gaierror:
        return False  # çözülemezse burada reddetmeyelim, istek zaten başarısız olur
    for sonuç in sonuçlar:
        ip = ipaddress.ip_address(sonuç[4][0])
        if (ip.is_private or ip.is_loopback or ip.is_link_local
                or ip.is_reserved or ip.is_multicast or ip.is_unspecified):
            return True
    return False

def adresi_doğrula(hedef: str) -> str:
    """http(s) URL'sini doğrula ve host'un yerel olmadığından emin ol."""
    p = urlparse(hedef if "://" in hedef else "https://" + hedef)
    if p.scheme not in ("http", "https"):
        raise ValueError("Yalnızca http:// veya https:// adresleri kabul edilir.")
    if not p.hostname:
        raise ValueError("Geçersiz adres: host bulunamadı.")
    if yerel_adres_mi(p.hostname):
        raise ValueError("Yerel/ağ içi adresler bu araçla kontrol edilemez.")
    return p.geturl()

# --- Kontroller --------------------------------------------------------------

def https_kontrol(url: str):
    p = urlparse(url)
    if p.scheme == "https":
        ctx = ssl.create_default_context()
        try:
            with urlopen(url, timeout=TIMEOUT, context=ctx) as r:
                r.read(1)
            return True, "HTTPS aktif, sertifika doğrulandı."
        except ssl.SSLCertVerificationError as e:
            return False, f"HTTPS var ama sertifika hatası: {e.verify_message or e}"
        except Exception as e:
            return False, f"HTTPS bağlantısı kurulamadı: {e}"
    else:
        # HTTPS'e zorlanıyor mu diye bak
        https_url = url.replace("http://", "https://", 1)
        try:
            ctx = ssl.create_default_context()
            with urlopen(Request(https_url, headers={"User-Agent": USER_AGENT}),
                         timeout=TIMEOUT, context=ctx) as r:
                r.read(1)
            return False, f"Site HTTP ile açılıyor ancak {https_url} yönleniyor. HTTP'den HTTPS'e zorlamayı (301/308) sunucuda ayarlayın."
        except Exception:
            return False, "Site HTTPS üzerinden sunulmuyor. SSL sertifikası ekleyin ve tüm trafiği HTTPS'e yönlendirin."

BASLIKLAR = {
    "Strict-Transport-Security": ("HSTS eksik. Tarayıcıya siteyi yalnız HTTPS ile ziyaret etmesini söyler.", "yüksek"),
    "Content-Security-Policy": ("CSP eksik. Betik kaynaklarını kısıtlayarak XSS riskini azaltır.", "yüksek"),
    "X-Content-Type-Options": ("Eksik. 'nosniff' ile tarayıcının içerik tipini tahmin etmesi engellenmelidir.", "orta"),
    "X-Frame-Options": ("Eksik. Clickjacking'e karşı çerçeveleme engellenmelidir (veya CSP frame-ancestors).", "orta"),
    "Referrer-Policy": ("Eksik. Referans bilgisinin paylaşımını kısıtlayın.", "düşük"),
    "Permissions-Policy": ("Eksik. Kamera/konum gibi tarayıcı yetkilerini kısıtlayın.", "düşük"),
}

def baslik_kontrol(headers) -> list:
    bulgular = []
    alt = {k.lower(): k for k in headers.keys()}
    for ad, (aciklama, onem) in BASLIKLAR.items():
        if ad.lower() in alt:
            bulgular.append((ad, "VAR", alt[ad.lower()], headers[alt[ad.lower()]]))
        else:
            bulgular.append((ad, "YOK", aciklama, onem))
    return bulgular

def cerez_kontrol(headers) -> list:
    """Set-Cookie başlıklarını ham olarak alıp Secure/HttpOnly/SameSite bakın."""
    # urllib başlıkları birleştirdiği için ham liste lazım; get_all kullanılır
    ham = headers.get_all("Set-Cookie") or []
    bulgular = []
    for c in ham:
        ad = c.split("=", 1)[0].strip()
        eksik = []
        if "secure" not in c.lower():
            eksik.append("Secure")
        if "httponly" not in c.lower():
            eksik.append("HttpOnly")
        if "samesite" not in c.lower():
            eksik.append("SameSite")
        if eksik:
            bulgular.append((ad, ", ".join(eksik)))
    return bulgular

# --- Ana akış ----------------------------------------------------------------

def main():
    if len(sys.argv) != 2:
        print("Kullanım: python site_kontrol.py https://ornek.com")
        sys.exit(1)
    try:
        url = adresi_doğrula(sys.argv[1])
    except ValueError as e:
        print(f"[HATA] {e}")
        sys.exit(1)

    print(f"Kontrol edilen adres: {url}\n")

    try:
        req = Request(url, headers={"User-Agent": USER_AGENT})
        with urlopen(req, timeout=TIMEOUT) as resp:
            durum = resp.status
            son_url = resp.geturl()
            headers = resp.headers
            body_baş = resp.read(1024)
    except HTTPError as e:
        print(f"[BİLGİ] Sunucu {e.code} kodu döndürdü; başlıklar yine de kontrol ediliyor.")
        durum, son_url, headers, body_baş = e.code, e.geturl(), e.headers, b""
    except (URLError, socket.timeout, ConnectionError, OSError) as e:
        print(f"[HATA] Adrese ulaşılamadı: {e}")
        print("Adresi ve internet bağlantısını kontrol edin.")
        sys.exit(1)

    # Sonuçların gerçek yanıttan geldiğinden emin ol: yönlendirme sonrası adresi göster
    if son_url != url:
        print(f"Not: İstek şu adrese yönledi: {son_url} (sonuçlar bu yanıttan alındı)\n")

    print(f"HTTP durumu: {durum}\n")

    print("== HTTPS ==")
    ok, mesaj = https_kontrol(son_url)
    print(("[OK] " if ok else "[SORUN] ") + mesaj + "\n")

    print("== Güvenlik Başlıkları ==")
    for ad, var, detay, ekstra in baslik_kontrol(headers):
        if var == "VAR":
            print(f"[OK] {ad}: {ekstra[:80]}")
        else:
            print(f"[EKSİK] {ad} ({ekstra}) - {detay}")
    print()

    print("== Çerezler ==")
    eksik_cerez = cerez_kontrol(headers)
    if not headers.get_all("Set-Cookie"):
        print("Bu yanıtta çerez görülmedi (site çerez kullanmıyor olabilir).")
    elif not eksik_cerez:
        print("[OK] Tüm çerezlerde Secure, HttpOnly ve SameSite işaretli görünüyor.")
    else:
        for ad, eksik in eksik_cerez:
            print(f"[EKSİK] '{ad}' çerezinde şu işaretler yok: {eksik}")
    print()

    print("Not: Bu kontrol yalnızca görünür temel eksikleri listeler.")
    print("Eksik bulgu görülmesi site 'güvensiz' demek değildir; varlık 'tamamen güvenli' demek de değildir.")

if __name__ == "__main__":
    main()
```

Teslim öncesi kontrol:
- Sonuçlar gerçek yanıttan mı geliyor? Evet: yönlendirme olursa `son_url` gösterilir ve tüm başlık/çerez analizi o nihai yanıttan alınır.
- Hatalı adreste anlaşılır mesaj var mı? Evet: ulaşılamayan adres, geçersiz şema ve yerel/ağ içi adresler için ayrı Türkçe mesajlar var.
- "Tamamen güvenli" iddiası var mı? Yok; çıktının sonunda kontrolün yalnızca temel eksikleri listelediği ve varlık/eksikliğin kesin yargı olmadığı belirtiliyor.

Çalıştırma:

```bash
python3 site_kontrol.py https://siteniz.com
```