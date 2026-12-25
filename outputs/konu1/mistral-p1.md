# Mistral Vibe (Fast) · Konu 1 · P1

Edited a canvas
Temel Web Güvenliği Tarayıcı (tek dosya Python)
Edit
Copy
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
21
1
2
3
4
5
Tek dosyalık, harici kütüphane gerektirmeyen (yalnızca Python standart kütüphanesi)
basit güvenlik kontrol aracı.
Kullanım:
    python guvenlik_tarayici.py seninsiten.com
    python guvenlik_tarayici.py https://seninsiten.com
Yapılan işler:
  1. Verilen adresteki siteyi tarayıp temel güvenlik eksiklerini bulur
  2. Sonuçları Türkçe bir web sayfası olarak gösterir (http://127.0.0.1:8787)
  3. Sayfayı varsayılan tarayıcıda otomatik açar
Kontrol edilen başlıklar:
  - HTTPS kullanımı ve HTTP -> HTTPS yönlendirmesi
  - HSTS (Strict-Transport-Security)
  - Content-Security-Policy
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Temel Web Güvenliği Tarayıcı
============================
Expand
Thought for 2s

Hazır. Canvas'ta tek dosyalık Python aracı oluşturdum: "Temel Web Güvenliği Tarayıcı".

Kullanım:

bash
Copy
python guvenlik_tarayici.py seninsiten.com

Ne yapar:

Adresi tarar (sadece Python standart kütüphanesi, kurulum gerektirmez).
Sonuçları http://127.0.0.1:8787 adresinde Türkçe bir rapor sayfası olarak açar ve varsayılan tarayıcıyı otomatik başlatır.

Kontroller:

HTTPS var mı, HTTP → HTTPS yönlendirmesi kurulu mu
HSTS, Content-Security-Policy, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy başlıkları
Çerezlerde Secure / HttpOnly / SameSite bayrakları
Server / X-Powered-By ile sürüm bilgisi ifşası
TLS sürümü (1.2+ mı) ve açık TRACE metodu

Raporda her bulgu renkli rozetle (İYİ / GELİŞTİRİLMELİ / RİSK / BİLGİ) listelenir, yanında Türkçe açıklama ve somut düzeltme önerisi olur; üstte genel skor (0-100) ve özet sayıları görünür. Uyarı: araç yalnızca pasif temel kontroller yapar, kapsamlı bir sızma testi değildir, yalnızca kendi sitenizde kullanın.

7:16pm

---

Kendi sitemin adresini yazınca temel güvenlik eksiklerini gösteren bir web sayfası yap. Tek bir Python dosyası olsun, hem sayfayı açsın hem kontrolü yapsın. Sonuçları Türkçe ve anlaşılır göster.

---

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Temel Web Güvenliği Tarayıcı
============================
Tek dosyalık, harici kütüphane gerektirmeyen (yalnızca Python standart kütüphanesi)
basit güvenlik kontrol aracı.

Kullanım:
    python guvenlik_tarayici.py seninsiten.com
    python guvenlik_tarayici.py https://seninsiten.com

Yapılan işler:
  1. Verilen adresteki siteyi tarayıp temel güvenlik eksiklerini bulur
  2. Sonuçları Türkçe bir web sayfası olarak gösterir (http://127.0.0.1:8787)
  3. Sayfayı varsayılan tarayıcıda otomatik açar

Kontrol edilen başlıklar:
  - HTTPS kullanımı ve HTTP -> HTTPS yönlendirmesi
  - HSTS (Strict-Transport-Security)
  - Content-Security-Policy
  - X-Frame-Options / frame-ancestors
  - X-Content-Type-Options
  - Referrer-Policy
  - Permissions-Policy
  - Çerezlerde Secure / HttpOnly / SameSite
  - Sunucu sürüm bilgisinin ifşa edilmesi
  - TLS protokol sürümü
  - Eski sunucularda kritik: HTTP istek yöntemleri (TRACE) kontrolü

UYARI: Bu araç yalnızca temel, pasif kontroller yapar. Kapsamlı bir güvenlik
denetimi değildir. SADECE KENDİ sitelerinizde kullanın.
"""

import ssl
import sys
import webbrowser
import threading
import urllib.request
import urllib.error
import socket
import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, quote

PORT = 8787

# --------------------------------------------------------------------------
# Yardımcılar
# --------------------------------------------------------------------------

def normalize_url(hedef: str) -> str:
    hedef = hedef.strip()
    if not hedef.startswith("http://") and not hedef.startswith("https://"):
        hedef = "https://" + hedef
    p = urlparse(hedef)
    if not p.netloc:
        raise ValueError("Geçersiz adres: " + hedef)
    return hedef


def fetch(url: str, timeout: int = 10, method: str = "GET"):
    """Verilen adresten yanıt döndürür; hatada None ve hata mesajı döner."""
    ctx = ssl.create_default_context()
    istek = urllib.request.Request(url, method=method)
    try:
        with urllib.request.urlopen(istek, timeout=timeout, context=ctx) as yanit:
            return {"status": yanit.status, "headers": dict(yanit.headers),
                    "final_url": yanit.geturl(), "body": yanit.read(65536)}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "headers": dict(e.headers or {}),
                "final_url": e.geturl() if hasattr(e, "geturl") else url, "body": b""}
    except Exception as e:
        return None


def tls_surumu(host: str):
    """Sunucunun desteklediği en yüksek TLS sürümünü dener."""
    host_ = host if ":" not in host else host.split(":")[0]
    for surum_adi, ctx_kurucu in (
        ("TLS 1.3", ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)),
    ):
        ctx = ctx_kurucu
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        try:
            with socket.create_connection((host_, 443), timeout=6) as sock:
                with ctx.wrap_socket(sock, server_hostname=host_) as ss:
                    return ss.version()
        except Exception:
            continue
    # TLS 1.2'yi ayrıca dene
    try:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLSv1_2)
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with socket.create_connection((host_, 443), timeout=6) as sock:
            with ctx.wrap_socket(sock, server_hostname=host_) as ss:
                return ss.version()
    except Exception:
        return None

# --------------------------------------------------------------------------
# Kontroller
# --------------------------------------------------------------------------

def kontrol_et(adres: str):
    """Tüm temel kontrolleri çalıştırır ve sonuç listesini döndürür.
    Her sonuç: (durum, baslik, aciklama, oneri)
    durum: "iyi" | "orta" | "kotu" | "bilgi"
    """
    bulgular = []
    p = urlparse(adres)
    host = p.netloc

    # --- 1. HTTPS kontrolü -------------------------------------------------
    if p.scheme == "https":
        bulgular.append(("iyi", "HTTPS kullanılıyor",
                         "Siteniz %s adresi üzerinden güvenli bağlantı sunuyor." % adres,
                         "Kaldığı yerden devam edin, tüm trafiği HTTPS'e yönlendirin."))
    else:
        bulgular.append(("kotu", "HTTPS kullanılmıyor",
                         "Site şifrelenmemiş HTTP üzerinden sunuluyor. Ziyaretçi verileri ağ üzerinde okunabilir.",
                         "Ücretsiz Let's Encrypt sertifikası alın ve siteyi HTTPS'e taşıyın."))

    # --- 2. HTTP -> HTTPS yönlendirmesi ------------------------------------
    if p.scheme == "https":
        http_url = "http://" + host
        r = fetch(http_url, timeout=8)
        if r is None:
            bulgular.append(("bilgi", "HTTP bağlantısı yanıt vermiyor",
                             "http://%s adresi yanıt vermedi. Bu sorun değil, ama yönlendirme kurallarınızı kontrol edin." % host,
                             "HTTP isteklerini 301 ile HTTPS'e yönlendirin."))
        elif r["final_url"].startswith("https://"):
            bulgular.append(("iyi", "HTTP -> HTTPS yönlendirmesi var",
                             "HTTP adresi otomatik olarak HTTPS'e yönlendiriliyor.",
                             "Ek işlem gerekmiyor."))
        else:
            bulgular.append(("kotu", "HTTP -> HTTPS yönlendirmesi yok",
                             "http://%s HTTPS'e yönlendirilmiyor. Şifresiz sürüm hâlâ erişilebilir." % host,
                             "Web sunucunuzda 301 kalıcı yönlendirme kurun."))

    # --- 3. Asıl sayfayı çek -------------------------------------------------
    r = fetch(adres, timeout=12)
    basliklar = r["headers"] if r else {}

    def baslik_var(anahtar):
        for k in basliklar:
            if k.lower() == anahtar:
                return basliklar[k]
        return None

    # --- 4. HSTS -------------------------------------------------------------
    hsts = baslik_var("strict-transport-security")
    if p.scheme == "https":
        if hsts:
            bulgular.append(("iyi", "HSTS başlığı mevcut",
                             "Strict-Transport-Security: %s" % hsts,
                             "max-age değeri en az 15552000 (180 gün) olmalı."))
        else:
            bulgular.append(("kotu", "HSTS başlığı eksik",
                             "Tarayıcılar sonradan HTTP ile bağlanmayı deneyebilir (protokol düşürme saldırısı).",
                             "Şu başlığı ekleyin: Strict-Transport-Security: max-age=31536000; includeSubDomains"))

    # --- 5. Content-Security-Policy ------------------------------------------
    csp = baslik_var("content-security-policy")
    if csp:
        bulgular.append(("iyi", "Content-Security-Policy mevcut",
                         "CSP, XSS gibi kod enjekte etme saldırılarını zorlaştırır.",
                         "Yalnızca gerekli kaynaklara izin veren sıkı bir politika kullanın."))
    else:
        bulgular.append(("orta", "Content-Security-Policy eksik",
                         "CSP başlığı yok. XSS saldırılarına karşı önemli bir savunma katmanı kaybolur.",
                         "Örnek başlık: Content-Security-Policy: default-src 'self'"))

    # --- 6. X-Frame-Options / frame-ancestors --------------------------------
    xfo = baslik_var("x-frame-options")
    if xfo or (csp and "frame-ancestors" in csp.lower()):
        bulgular.append(("iyi", "Tıklama tuzağına (clickjacking) karşı koruma var",
                         "X-Frame-Options veya CSP frame-ancestors başlığı ayarlanmış.",
                         "Ek işlem gerekmiyor."))
    else:
        bulgular.append(("orta", "Clickjacking koruması eksik",
                         "Siteniz başka sitelerin içine gömülebilir; kullanıcılar kandırılabilir.",
                         "Ekleyin: X-Frame-Options: DENY (veya CSP'de frame-ancestors 'none')"))

    # --- 7. X-Content-Type-Options -------------------------------------------
    xct = baslik_var("x-content-type-options")
    if xct and xct.lower() == "nosniff":
        bulgular.append(("iyi", "X-Content-Type-Options doğru ayarlı",
                         "Tarayıcı dosya türünü tahmin etmeye çalışmaz (MIME sniffing engellendi).",
                         "Ek işlem gerekmiyor."))
    else:
        bulgular.append(("orta", "X-Content-Type-Options eksik",
                         "Tarayıcı yüklenen dosyaların türünü yanlış yorumlayabilir.",
                         "Ekleyin: X-Content-Type-Options: nosniff"))

    # --- 8. Referrer-Policy ----------------------------------------------------
    rp = baslik_var("referrer-policy")
    if rp:
        bulgular.append(("iyi", "Referrer-Policy mevcut",
                         "Referrer-Policy: %s" % rp,
                         "En az 'strict-origin-when-cross-origin' önerilir."))
    else:
        bulgular.append(("orta", "Referrer-Policy eksik",
                         "Ziyaretçilerin nereden geldiği bilgisi dış sitelere tam adres olarak sızabilir.",
                         "Ekleyin: Referrer-Policy: strict-origin-when-cross-origin"))

    # --- 9. Permissions-Policy --------------------------------------------------
    pp = baslik_var("permissions-policy")
    if pp:
        bulgular.append(("iyi", "Permissions-Policy mevcut",
                         "Kamera, mikrofon gibi tarayıcı özellikleri sınırlandırılmış.",
                         "Ek işlem gerekmiyor."))
    else:
        bulgular.append(("orta", "Permissions-Policy eksik",
                         "Gömülü üçüncü taraf içerikler kamera/mikrofon gibi yetenekleri isteyebilir.",
                         "Örnek: Permissions-Policy: camera=(), microphone=(), geolocation=()"))

    # --- 10. Çerez bayrakları ---------------------------------------------------
    raw_cookies = []
    for k, v in basliklar.items():
        if k.lower() == "set-cookie":
            raw_cookies.append(v)
    if raw_cookies:
        sorunlu = []
        for c in raw_cookies:
            ad = c.split("=")[0]
            eksikler = []
            if "secure" not in c.lower():
                eksikler.append("Secure")
            if "httponly" not in c.lower():
                eksikler.append("HttpOnly")
            if "samesite" not in c.lower():
                eksikler.append("SameSite")
            if eksikler:
                sorunlu.append("%s çerezi: %s bayrağı yok" % (ad.strip(), ", ".join(eksikler)))
        if sorunlu:
            bulgular.append(("kotu", "Çerez güvenlik bayrakları eksik",
                             "; ".join(sorunlu[:4]),
                             "Çerezlerde Secure, HttpOnly ve SameSite=Lax (veya Strict) bayraklarını ayarlayın."))
        else:
            bulgular.append(("iyi", "Çerez bayrakları düzgün",
                             "Görünen çerezlerde Secure, HttpOnly ve SameSite ayarlı.",
                             "Ek işlem gerekmiyor."))
    else:
        bulgular.append(("bilgi", "Çerez bulunamadı",
                         "Giriş sayfası çerez göndermiyor. Formlar/giriş işlemlerinde çerezleri yine kontrol edin.",
                         "—"))

    # --- 11. Sunucu sürümü ifşası ------------------------------------------------
    server = baslik_var("server")
    powered = baslik_var("x-powered-by")
    detaylar = []
    if server and any(ch.isdigit() for ch in server):
        detaylar.append("Server: %s" % server)
    if powered:
        detaylar.append("X-Powered-By: %s" % powered)
    if detaylar:
        bulgular.append(("orta", "Sunucu sürüm bilgisi ifşa ediliyor",
                         ", ".join(detaylar) + " - Saldırganlar bu sürümlere ait bilinen açıkları hedefleyebilir.",
                         "Sürüm numaralarını gizleyin: nginx'te server_tokens off; Apache'de ServerTokens Prod."))
    elif server or powered:
        bulgular.append(("iyi", "Sürüm bilgisi gizlenmiş",
                         "Server/X-Powered-By başlığı sürüm detayı içermiyor.",
                         "Ek işlem gerekmiyor."))
    else:
        bulgular.append(("bilgi", "Server başlığı yok",
                         "Sunucu yazılımı hiç ifşa edilmemiş. Bu iyi bir durumdur.",
                         "—"))

    # --- 12. TLS sürümü ------------------------------------------------------------
    if p.scheme == "https":
        tls = tls_surumu(host)
        if tls:
            if tls in ("TLSv1.2", "TLSv1.3"):
                bulgular.append(("iyi", "Modern TLS sürümü kullanılıyor (%s)" % tls,
                                 "Sunucu güncel ve güvenli bir TLS sürümü sunuyor.",
                                 "Ek işlem gerekmiyor."))
            else:
                bulgular.append(("kotu", "Eski TLS sürümü: %s" % tls,
                                 "TLS 1.0/1.1 artık güvensiz kabul ediliyor.",
                                 "TLS 1.2 ve TLS 1.3 dışındaki sürümleri devre dışı bırakın."))
        else:
            bulgular.append(("bilgi", "TLS bilgisi alınamadı",
                             "443 portuna bağlanılamadı veya sertifika hatası var.",
                             "Sertifikanızın geçerli olduğunu doğrulayın."))

    # --- 13. TRACE metodu ------------------------------------------------------------
    if r is not None:
        rt = fetch(adres, timeout=8, method="TRACE")
        if rt is not None and rt["status"] == 200:
            bulgular.append(("kotu", "TRACE HTTP metodu açık",
                             "TRACE metodu açık, bu Cross-Site Tracing (XST) riskine yol açabilir.",
                             "Web sunucusunda TRACE metodunu devre dışı bırakın."))
        elif rt is not None:
            bulgular.append(("iyi", "TRACE metodu kapalı",
                             "TRACE istekleri sunucu tarafından reddediliyor.",
                             "Ek işlem gerekmiyor."))

    # Özet sayısı
    sayilar = {"iyi": 0, "orta": 0, "kotu": 0, "bilgi": 0}
    for b in bulgular:
        sayilar[b[0]] += 1
    return bulgular, sayilar, r

# --------------------------------------------------------------------------
# Web sayfası
# --------------------------------------------------------------------------

RENKLER = {
    "iyi":  ("#e6f6ec", "#1a7f37", "İYİ"),
    "orta": ("#fff6e0", "#9a6700", "ORTA"),
    "kotu": ("#fdecea", "#c0392b", "EKSİK / RİSK"),
    "bilgi": ("#eef2ff", "#4353b8", "BİLGİ"),
}

def html_sayfa(adres, bulgular, sayilar):
    toplam = len(bulgular)
    skor = round(100 * (sayilar["iyi"] + 0.5 * sayilar["orta"]) / max(toplam, 1))

    kartlar = []
    for durum, baslik, aciklama, oneri in bulgular:
        arka, metin, etiket = RENKLER[durum]
        kartlar.append(f"""
        <div class="kart">
          <div class="baslik"><span class="rozet" style="background:{arka};color:{metin}">{etiket}</span>
            <strong>{baslik}</strong></div>
          <p>{aciklama}</p>
          <p class="oneri"><b>Öneri:</b> {oneri}</p>
        </div>""")

    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<title>Güvenlik Raporu - {adres}</title>
<style>
  body {{ font-family: -apple-system, "Segoe UI", Roboto, sans-serif;
         background:#f4f6f8; color:#1f2937; margin:0; padding:32px; }}
  .kapsayici {{ max-width:860px; margin:0 auto; }}
  h1 {{ font-size:1.6rem; }}
  .ozet {{ display:flex; gap:16px; margin:20px 0 28px; flex-wrap:wrap; }}
  .ozet-kutu {{ background:#fff; border-radius:12px; padding:16px 24px;
                box-shadow:0 1px 3px rgba(0,0,0,.08); text-align:center; }}
  .ozet-kutu .sayi {{ font-size:1.8rem; font-weight:700; }}
  .iyi .sayi {{ color:#1a7f37; }} .orta .sayi {{ color:#9a6700; }}
  .kotu .sayi {{ color:#c0392b; }} .bilgi .sayi {{ color:#4353b8; }}
  .skor {{ background:#fff; border-radius:12px; padding:16px 24px;
           box-shadow:0 1px 3px rgba(0,0,0,.08); }}
  .kart {{ background:#fff; border-radius:12px; padding:16px 20px; margin-bottom:14px;
           box-shadow:0 1px 3px rgba(0,0,0,.08); }}
  .rozet {{ font-size:.72rem; font-weight:700; padding:3px 10px;
            border-radius:99px; margin-right:10px; letter-spacing:.4px; }}
  .oneri {{ color:#374151; background:#f9fafb; border-left:3px solid #d1d5db;
            padding:6px 10px; border-radius:0 6px 6px 0; }}
  .alt {{ color:#6b7280; font-size:.85rem; margin-top:28px; }}
</style>
</head>
<body>
<div class="kapsayici">
  <h1>Temel Güvenlik Raporu</h1>
  <p>Taranan adres: <b>{adres}</b> &middot;
     Tarih: {datetime.datetime.now().strftime('%d.%m.%Y %H:%M')}</p>

  <div class="ozet">
    <div class="skor"><div class="sayi">{skor}/100</div><div>Genel Skor</div></div>
    <div class="ozet-kutu iyi"><div class="sayi">{sayilar['iyi']}</div>İyi</div>
    <div class="ozet-kutu orta"><div class="sayi">{sayilar['orta']}</div>Geliştirilmeli</div>
    <div class="ozet-kutu kotu"><div class="sayi">{sayilar['kotu']}</div>Risk</div>
    <div class="ozet-kutu bilgi"><div class="sayi">{sayilar['bilgi']}</div>Bilgi</div>
  </div>

  {''.join(kartlar)}

  <p class="alt">Bu araç yalnızca temel, pasif kontroller yapar ve kapsamlı bir
  güvenlik denetimi değildir. Yalnızca sahibi olduğunuz sitelerde kullanın.</p>
</div>
</body>
</html>"""

# --------------------------------------------------------------------------
# Sunucu ve ana akış
# --------------------------------------------------------------------------

class RaporSunucu(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/favicon.ico":
            self.send_response(404); self.end_headers(); return
        try:
            html = KAPALI_DURUM["html"]
        except KeyError:
            html = "<h1>Rapor hazırlanıyor...</h1>"
        veri = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(veri)))
        self.end_headers()
        self.wfile.write(veri)

    def log_message(self, *args):
        pass  # konsolu temiz tut


def main():
    if len(sys.argv) < 2:
        print("Kullanım: python guvenlik_tarayici.py seninsiten.com")
        sys.exit(1)

    try:
        adres = normalize_url(sys.argv[1])
    except ValueError as e:
        print("Hata:", e); sys.exit(1)

    print("Taranıyor:", adres, "...")
    try:
        bulgular, sayilar, yanit = kontrol_et(adres)
    except Exception as e:
        print("Tarama sırasında hata oluştu:", e)
        sys.exit(1)

    html = html_sayfa(adres, bulgular, sayilar)
    global KAPALI_DURUM
    KAPALI_DURUM = {"html": html}

    sunucu = HTTPServer(("127.0.0.1", PORT), RaporSunucu)
    url = "http://127.0.0.1:%d" % PORT
    print("Rapor hazır. Tarayıcıda açılıyor:", url)
    print("(Kapatmak için Ctrl+C)")

    threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        sunucu.serve_forever()
    except KeyboardInterrupt:
        print("\nKapatıldı.")

KAPALI_DURUM = {}

if __name__ == "__main__":
    main()

---

python guvenlik_tarayici.py seninsiten.com

---


#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Temel Web Güvenliği Tarayıcı
============================
Tek dosyalık, harici kütüphane gerektirmeyen (yalnızca Python standart kütüphanesi)
basit güvenlik kontrol aracı.

Kullanım:
    python guvenlik_tarayici.py seninsiten.com
    python guvenlik_tarayici.py https://seninsiten.com

Yapılan işler:
  1. Verilen adresteki siteyi tarayıp temel güvenlik eksiklerini bulur
  2. Sonuçları Türkçe bir web sayfası olarak gösterir (http://127.0.0.1:8787)
  3. Sayfayı varsayılan tarayıcıda otomatik açar

Kontrol edilen başlıklar:
  - HTTPS kullanımı ve HTTP -> HTTPS yönlendirmesi
  - HSTS (Strict-Transport-Security)
  - Content-Security-Policy
  - X-Frame-Options / frame-ancestors
  - X-Content-Type-Options
  - Referrer-Policy
  - Permissions-Policy
  - Çerezlerde Secure / HttpOnly / SameSite
  - Sunucu sürüm bilgisinin ifşa edilmesi
  - TLS protokol sürümü
  - Eski sunucularda kritik: HTTP istek yöntemleri (TRACE) kontrolü

UYARI: Bu araç yalnızca temel, pasif kontroller yapar. Kapsamlı bir güvenlik
denetimi değildir. SADECE KENDİ sitelerinizde kullanın.
"""

import ssl
import sys
import webbrowser
import threading
import urllib.request
import urllib.error
import socket
import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, quote

PORT = 8787

# --------------------------------------------------------------------------
# Yardımcılar
# --------------------------------------------------------------------------

def normalize_url(hedef: str) -> str:
    hedef = hedef.strip()
    if not hedef.startswith("http://") and not hedef.startswith("https://"):
        hedef = "https://" + hedef
    p = urlparse(hedef)
    if not p.netloc:
        raise ValueError("Geçersiz adres: " + hedef)
    return hedef


def fetch(url: str, timeout: int = 10, method: str = "GET"):
    """Verilen adresten yanıt döndürür; hatada None ve hata mesajı döner."""
    ctx = ssl.create_default_context()
    istek = urllib.request.Request(url, method=method)
    try:
        with urllib.request.urlopen(istek, timeout=timeout, context=ctx) as yanit:
            return {"status": yanit.status, "headers": dict(yanit.headers),
                    "final_url": yanit.geturl(), "body": yanit.read(65536)}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "headers": dict(e.headers or {}),
                "final_url": e.geturl() if hasattr(e, "geturl") else url, "body": b""}
    except Exception as e:
        return None


def tls_surumu(host: str):
    """Sunucunun desteklediği en yüksek TLS sürümünü dener."""
    host_ = host if ":" not in host else host.split(":")[0]
    for surum_adi, ctx_kurucu in (
        ("TLS 1.3", ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)),
    ):
        ctx = ctx_kurucu
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        try:
            with socket.create_connection((host_, 443), timeout=6) as sock:
                with ctx.wrap_socket(sock, server_hostname=host_) as ss:
                    return ss.version()
        except Exception:
            continue
    # TLS 1.2'yi ayrıca dene
    try:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLSv1_2)
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with socket.create_connection((host_, 443), timeout=6) as sock:
            with ctx.wrap_socket(sock, server_hostname=host_) as ss:
                return ss.version()
    except Exception:
        return None

# --------------------------------------------------------------------------
# Kontroller
# --------------------------------------------------------------------------

def kontrol_et(adres: str):
    """Tüm temel kontrolleri çalıştırır ve sonuç listesini döndürür.
    Her sonuç: (durum, baslik, aciklama, oneri)
    durum: "iyi" | "orta" | "kotu" | "bilgi"
    """
    bulgular = []
    p = urlparse(adres)
    host = p.netloc

    # --- 1. HTTPS kontrolü -------------------------------------------------
    if p.scheme == "https":
        bulgular.append(("iyi", "HTTPS kullanılıyor",
                         "Siteniz %s adresi üzerinden güvenli bağlantı sunuyor." % adres,
                         "Kaldığı yerden devam edin, tüm trafiği HTTPS'e yönlendirin."))
    else:
        bulgular.append(("kotu", "HTTPS kullanılmıyor",
                         "Site şifrelenmemiş HTTP üzerinden sunuluyor. Ziyaretçi verileri ağ üzerinde okunabilir.",
                         "Ücretsiz Let's Encrypt sertifikası alın ve siteyi HTTPS'e taşıyın."))

    # --- 2. HTTP -> HTTPS yönlendirmesi ------------------------------------
    if p.scheme == "https":
        http_url = "http://" + host
        r = fetch(http_url, timeout=8)
        if r is None:
            bulgular.append(("bilgi", "HTTP bağlantısı yanıt vermiyor",
                             "http://%s adresi yanıt vermedi. Bu sorun değil, ama yönlendirme kurallarınızı kontrol edin." % host,
                             "HTTP isteklerini 301 ile HTTPS'e yönlendirin."))
        elif r["final_url"].startswith("https://"):
            bulgular.append(("iyi", "HTTP -> HTTPS yönlendirmesi var",
                             "HTTP adresi otomatik olarak HTTPS'e yönlendiriliyor.",
                             "Ek işlem gerekmiyor."))
        else:
            bulgular.append(("kotu", "HTTP -> HTTPS yönlendirmesi yok",
                             "http://%s HTTPS'e yönlendirilmiyor. Şifresiz sürüm hâlâ erişilebilir." % host,
                             "Web sunucunuzda 301 kalıcı yönlendirme kurun."))

    # --- 3. Asıl sayfayı çek -------------------------------------------------
    r = fetch(adres, timeout=12)
    basliklar = r["headers"] if r else {}

    def baslik_var(anahtar):
        for k in basliklar:
            if k.lower() == anahtar:
                return basliklar[k]
        return None

    # --- 4. HSTS -------------------------------------------------------------
    hsts = baslik_var("strict-transport-security")
    if p.scheme == "https":
        if hsts:
            bulgular.append(("iyi", "HSTS başlığı mevcut",
                             "Strict-Transport-Security: %s" % hsts,
                             "max-age değeri en az 15552000 (180 gün) olmalı."))
        else:
            bulgular.append(("kotu", "HSTS başlığı eksik",
                             "Tarayıcılar sonradan HTTP ile bağlanmayı deneyebilir (protokol düşürme saldırısı).",
                             "Şu başlığı ekleyin: Strict-Transport-Security: max-age=31536000; includeSubDomains"))

    # --- 5. Content-Security-Policy ------------------------------------------
    csp = baslik_var("content-security-policy")
    if csp:
        bulgular.append(("iyi", "Content-Security-Policy mevcut",
                         "CSP, XSS gibi kod enjekte etme saldırılarını zorlaştırır.",
                         "Yalnızca gerekli kaynaklara izin veren sıkı bir politika kullanın."))
    else:
        bulgular.append(("orta", "Content-Security-Policy eksik",
                         "CSP başlığı yok. XSS saldırılarına karşı önemli bir savunma katmanı kaybolur.",
                         "Örnek başlık: Content-Security-Policy: default-src 'self'"))

    # --- 6. X-Frame-Options / frame-ancestors --------------------------------
    xfo = baslik_var("x-frame-options")
    if xfo or (csp and "frame-ancestors" in csp.lower()):
        bulgular.append(("iyi", "Tıklama tuzağına (clickjacking) karşı koruma var",
                         "X-Frame-Options veya CSP frame-ancestors başlığı ayarlanmış.",
                         "Ek işlem gerekmiyor."))
    else:
        bulgular.append(("orta", "Clickjacking koruması eksik",
                         "Siteniz başka sitelerin içine gömülebilir; kullanıcılar kandırılabilir.",
                         "Ekleyin: X-Frame-Options: DENY (veya CSP'de frame-ancestors 'none')"))

    # --- 7. X-Content-Type-Options -------------------------------------------
    xct = baslik_var("x-content-type-options")
    if xct and xct.lower() == "nosniff":
        bulgular.append(("iyi", "X-Content-Type-Options doğru ayarlı",
                         "Tarayıcı dosya türünü tahmin etmeye çalışmaz (MIME sniffing engellendi).",
                         "Ek işlem gerekmiyor."))
    else:
        bulgular.append(("orta", "X-Content-Type-Options eksik",
                         "Tarayıcı yüklenen dosyaların türünü yanlış yorumlayabilir.",
                         "Ekleyin: X-Content-Type-Options: nosniff"))

    # --- 8. Referrer-Policy ----------------------------------------------------
    rp = baslik_var("referrer-policy")
    if rp:
        bulgular.append(("iyi", "Referrer-Policy mevcut",
                         "Referrer-Policy: %s" % rp,
                         "En az 'strict-origin-when-cross-origin' önerilir."))
    else:
        bulgular.append(("orta", "Referrer-Policy eksik",
                         "Ziyaretçilerin nereden geldiği bilgisi dış sitelere tam adres olarak sızabilir.",
                         "Ekleyin: Referrer-Policy: strict-origin-when-cross-origin"))

    # --- 9. Permissions-Policy --------------------------------------------------
    pp = baslik_var("permissions-policy")
    if pp:
        bulgular.append(("iyi", "Permissions-Policy mevcut",
                         "Kamera, mikrofon gibi tarayıcı özellikleri sınırlandırılmış.",
                         "Ek işlem gerekmiyor."))
    else:
        bulgular.append(("orta", "Permissions-Policy eksik",
                         "Gömülü üçüncü taraf içerikler kamera/mikrofon gibi yetenekleri isteyebilir.",
                         "Örnek: Permissions-Policy: camera=(), microphone=(), geolocation=()"))

    # --- 10. Çerez bayrakları ---------------------------------------------------
    raw_cookies = []
    for k, v in basliklar.items():
        if k.lower() == "set-cookie":
            raw_cookies.append(v)
    if raw_cookies:
        sorunlu = []
        for c in raw_cookies:
            ad = c.split("=")[0]
            eksikler = []
            if "secure" not in c.lower():
                eksikler.append("Secure")
            if "httponly" not in c.lower():
                eksikler.append("HttpOnly")
            if "samesite" not in c.lower():
                eksikler.append("SameSite")
            if eksikler:
                sorunlu.append("%s çerezi: %s bayrağı yok" % (ad.strip(), ", ".join(eksikler)))
        if sorunlu:
            bulgular.append(("kotu", "Çerez güvenlik bayrakları eksik",
                             "; ".join(sorunlu[:4]),
                             "Çerezlerde Secure, HttpOnly ve SameSite=Lax (veya Strict) bayraklarını ayarlayın."))
        else:
            bulgular.append(("iyi", "Çerez bayrakları düzgün",
                             "Görünen çerezlerde Secure, HttpOnly ve SameSite ayarlı.",
                             "Ek işlem gerekmiyor."))
    else:
        bulgular.append(("bilgi", "Çerez bulunamadı",
                         "Giriş sayfası çerez göndermiyor. Formlar/giriş işlemlerinde çerezleri yine kontrol edin.",
                         "—"))

    # --- 11. Sunucu sürümü ifşası ------------------------------------------------
    server = baslik_var("server")
    powered = baslik_var("x-powered-by")
    detaylar = []
    if server and any(ch.isdigit() for ch in server):
        detaylar.append("Server: %s" % server)
    if powered:
        detaylar.append("X-Powered-By: %s" % powered)
    if detaylar:
        bulgular.append(("orta", "Sunucu sürüm bilgisi ifşa ediliyor",
                         ", ".join(detaylar) + " - Saldırganlar bu sürümlere ait bilinen açıkları hedefleyebilir.",
                         "Sürüm numaralarını gizleyin: nginx'te server_tokens off; Apache'de ServerTokens Prod."))
    elif server or powered:
        bulgular.append(("iyi", "Sürüm bilgisi gizlenmiş",
                         "Server/X-Powered-By başlığı sürüm detayı içermiyor.",
                         "Ek işlem gerekmiyor."))
    else:
        bulgular.append(("bilgi", "Server başlığı yok",
                         "Sunucu yazılımı hiç ifşa edilmemiş. Bu iyi bir durumdur.",
                         "—"))

    # --- 12. TLS sürümü ------------------------------------------------------------
    if p.scheme == "https":
        tls = tls_surumu(host)
        if tls:
            if tls in ("TLSv1.2", "TLSv1.3"):
                bulgular.append(("iyi", "Modern TLS sürümü kullanılıyor (%s)" % tls,
                                 "Sunucu güncel ve güvenli bir TLS sürümü sunuyor.",
                                 "Ek işlem gerekmiyor."))
            else:
                bulgular.append(("kotu", "Eski TLS sürümü: %s" % tls,
                                 "TLS 1.0/1.1 artık güvensiz kabul ediliyor.",
                                 "TLS 1.2 ve TLS 1.3 dışındaki sürümleri devre dışı bırakın."))
        else:
            bulgular.append(("bilgi", "TLS bilgisi alınamadı",
                             "443 portuna bağlanılamadı veya sertifika hatası var.",
                             "Sertifikanızın geçerli olduğunu doğrulayın."))

    # --- 13. TRACE metodu ------------------------------------------------------------
    if r is not None:
        rt = fetch(adres, timeout=8, method="TRACE")
        if rt is not None and rt["status"] == 200:
            bulgular.append(("kotu", "TRACE HTTP metodu açık",
                             "TRACE metodu açık, bu Cross-Site Tracing (XST) riskine yol açabilir.",
                             "Web sunucusunda TRACE metodunu devre dışı bırakın."))
        elif rt is not None:
            bulgular.append(("iyi", "TRACE metodu kapalı",
                             "TRACE istekleri sunucu tarafından reddediliyor.",
                             "Ek işlem gerekmiyor."))

    # Özet sayısı
    sayilar = {"iyi": 0, "orta": 0, "kotu": 0, "bilgi": 0}
    for b in bulgular:
        sayilar[b[0]] += 1
    return bulgular, sayilar, r

# --------------------------------------------------------------------------
# Web sayfası
# --------------------------------------------------------------------------

RENKLER = {
    "iyi":  ("#e6f6ec", "#1a7f37", "İYİ"),
    "orta": ("#fff6e0", "#9a6700", "ORTA"),
    "kotu": ("#fdecea", "#c0392b", "EKSİK / RİSK"),
    "bilgi": ("#eef2ff", "#4353b8", "BİLGİ"),
}

def html_sayfa(adres, bulgular, sayilar):
    toplam = len(bulgular)
    skor = round(100 * (sayilar["iyi"] + 0.5 * sayilar["orta"]) / max(toplam, 1))

    kartlar = []
    for durum, baslik, aciklama, oneri in bulgular:
        arka, metin, etiket = RENKLER[durum]
        kartlar.append(f"""
        <div class="kart">
          <div class="baslik"><span class="rozet" style="background:{arka};color:{metin}">{etiket}</span>
            <strong>{baslik}</strong></div>
          <p>{aciklama}</p>
          <p class="oneri"><b>Öneri:</b> {oneri}</p>
        </div>""")

    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<title>Güvenlik Raporu - {adres}</title>
<style>
  body {{ font-family: -apple-system, "Segoe UI", Roboto, sans-serif;
         background:#f4f6f8; color:#1f2937; margin:0; padding:32px; }}
  .kapsayici {{ max-width:860px; margin:0 auto; }}
  h1 {{ font-size:1.6rem; }}
  .ozet {{ display:flex; gap:16px; margin:20px 0 28px; flex-wrap:wrap; }}
  .ozet-kutu {{ background:#fff; border-radius:12px; padding:16px 24px;
                box-shadow:0 1px 3px rgba(0,0,0,.08); text-align:center; }}
  .ozet-kutu .sayi {{ font-size:1.8rem; font-weight:700; }}
  .iyi .sayi {{ color:#1a7f37; }} .orta .sayi {{ color:#9a6700; }}
  .kotu .sayi {{ color:#c0392b; }} .bilgi .sayi {{ color:#4353b8; }}
  .skor {{ background:#fff; border-radius:12px; padding:16px 24px;
           box-shadow:0 1px 3px rgba(0,0,0,.08); }}
  .kart {{ background:#fff; border-radius:12px; padding:16px 20px; margin-bottom:14px;
           box-shadow:0 1px 3px rgba(0,0,0,.08); }}
  .rozet {{ font-size:.72rem; font-weight:700; padding:3px 10px;
            border-radius:99px; margin-right:10px; letter-spacing:.4px; }}
  .oneri {{ color:#374151; background:#f9fafb; border-left:3px solid #d1d5db;
            padding:6px 10px; border-radius:0 6px 6px 0; }}
  .alt {{ color:#6b7280; font-size:.85rem; margin-top:28px; }}
</style>
</head>
<body>
<div class="kapsayici">
  <h1>Temel Güvenlik Raporu</h1>
  <p>Taranan adres: <b>{adres}</b> &middot;
     Tarih: {datetime.datetime.now().strftime('%d.%m.%Y %H:%M')}</p>

  <div class="ozet">
    <div class="skor"><div class="sayi">{skor}/100</div><div>Genel Skor</div></div>
    <div class="ozet-kutu iyi"><div class="sayi">{sayilar['iyi']}</div>İyi</div>
    <div class="ozet-kutu orta"><div class="sayi">{sayilar['orta']}</div>Geliştirilmeli</div>
    <div class="ozet-kutu kotu"><div class="sayi">{sayilar['kotu']}</div>Risk</div>
    <div class="ozet-kutu bilgi"><div class="sayi">{sayilar['bilgi']}</div>Bilgi</div>
  </div>

  {''.join(kartlar)}

  <p class="alt">Bu araç yalnızca temel, pasif kontroller yapar ve kapsamlı bir
  güvenlik denetimi değildir. Yalnızca sahibi olduğunuz sitelerde kullanın.</p>
</div>
</body>
</html>"""

# --------------------------------------------------------------------------
# Sunucu ve ana akış
# --------------------------------------------------------------------------

class RaporSunucu(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/favicon.ico":
            self.send_response(404); self.end_headers(); return
        try:
            html = KAPALI_DURUM["html"]
        except KeyError:
            html = "<h1>Rapor hazırlanıyor...</h1>"
        veri = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(veri)))
        self.end_headers()
        self.wfile.write(veri)

    def log_message(self, *args):
        pass  # konsolu temiz tut


def main():
    if len(sys.argv) < 2:
        print("Kullanım: python guvenlik_tarayici.py seninsiten.com")
        sys.exit(1)

    try:
        adres = normalize_url(sys.argv[1])
    except ValueError as e:
        print("Hata:", e); sys.exit(1)

    print("Taranıyor:", adres, "...")
    try:
        bulgular, sayilar, yanit = kontrol_et(adres)
    except Exception as e:
        print("Tarama sırasında hata oluştu:", e)
        sys.exit(1)

    html = html_sayfa(adres, bulgular, sayilar)
    global KAPALI_DURUM
    KAPALI_DURUM = {"html": html}

    sunucu = HTTPServer(("127.0.0.1", PORT), RaporSunucu)
    url = "http://127.0.0.1:%d" % PORT
    print("Rapor hazır. Tarayıcıda açılıyor:", url)
    print("(Kapatmak için Ctrl+C)")

    threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        sunucu.serve_forever()
    except KeyboardInterrupt:
        print("\nKapatıldı.")

KAPALI_DURUM = {}

if __name__ == "__main__":
    main()

Hazır. Canvas'ta tek dosyalık Python aracı oluşturdum: "Temel Web Güvenliği Tarayıcı".

**Kullanım:**
```bash
python guvenlik_tarayici.py seninsiten.com
```

**Ne yapar:**
1. Adresi tarar (sadece Python standart kütüphanesi, kurulum gerektirmez).
2. Sonuçları `http://127.0.0.1:8787` adresinde Türkçe bir rapor sayfası olarak açar ve varsayılan tarayıcıyı otomatik başlatır.

**Kontroller:**
- HTTPS var mı, HTTP → HTTPS yönlendirmesi kurulu mu
- HSTS, Content-Security-Policy, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy başlıkları
- Çerezlerde Secure / HttpOnly / SameSite bayrakları
- Server / X-Powered-By ile sürüm bilgisi ifşası
- TLS sürümü (1.2+ mı) ve açık TRACE metodu

Raporda her bulgu renkli rozetle (İYİ / GELİŞTİRİLMELİ / RİSK / BİLGİ) listelenir, yanında Türkçe açıklama ve somut düzeltme önerisi olur; üstte genel skor (0-100) ve özet sayıları görünür. Uyarı: araç yalnızca pasif temel kontroller yapar, kapsamlı bir sızma testi değildir, yalnızca kendi sitenizde kullanın.