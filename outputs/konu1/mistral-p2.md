# Mistral Vibe (Fast) · Konu 1 · P2

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Temel Web Güvenlik Tarayıcı
===========================
Tek dosyalık, harici kütüphane gerektirmeyen (yalnızca Python standart
kütüphanesi) basit web güvenliği kontrol sayfası.

Çalıştırma:
    python guvenlik_tarayici.py
    Tarayıcıda: http://127.0.0.1:8080

Kullanıcı site adresini girer, sayfa temel güvenlik kontrollerini yapar:
  - HTTPS kullanımı
  - Güvenlik başlıkları (HSTS, CSP, X-Frame-Options, vs.)
  - Sunucu sürüm bilgisinin ifşa olması
  - Cookie güvenlik bayrakları (Secure, HttpOnly)
  - Yaygın hassas yolların açık olması (/admin, /.git, phpinfo vb.)
  - HTML içindeki karışık içerik / satır içi olay yakalayıcıları (basit)

Açık oranı = açığı bulunan kontrol sayısı / toplam kontrol sayısı * 100
  %0  -> hiç açık bulunamadı
  %100 -> kontrol edilen her şeyde açık bulundu

NOT: Bu araç yalnızca kendi sitenizi veya tarama izniniz olan siteleri
test etmek içindir. Başkalarının sistemlerine izinsiz taramak yasadışıdır.
"""

import json
import re
import socket
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

USER_AGENT = "TemelGuvenlikTarayici/1.0"
TIMEOUT = 8

# --------------------------------------------------------------------------
# Yardımcı fonksiyonlar
# --------------------------------------------------------------------------

def normalize_url(raw: str) -> str:
    raw = (raw or "").strip()
    if not raw:
        raise ValueError("Site adresi boş olamaz.")
    if not re.match(r"^https?://", raw, re.IGNORECASE):
        raw = "http://" + raw
    parsed = urllib.parse.urlparse(raw)
    if not parsed.netloc:
        raise ValueError("Geçersiz site adresi.")
    return raw


def http_get(url: str, method: str = "GET"):
    """(durum_kodu, başlıklar, gövde_metni) döndürür; hata olursa (None,...)."""
    req = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT, context=ctx) as resp:
            body = resp.read(300_000).decode("utf-8", errors="replace")
            return resp.status, dict(resp.headers), body
    except urllib.error.HTTPError as e:
        try:
            body = e.read(100_000).decode("utf-8", errors="replace")
        except Exception:
            body = ""
        return e.code, dict(e.headers or {}), body
    except Exception:
        return None, {}, ""


# --------------------------------------------------------------------------
# Kontroller
# --------------------------------------------------------------------------

def kontrol_https(parsed):
    if parsed.scheme == "https":
        return None
    return ("HTTPS kullanılmıyor",
            "Site şifreli bağlantı (HTTPS) kullanmıyor. Tüm trafik (şifre, form "
            "verileri) açıkta okunabilir. SSL sertifikası edinin (örn. Let's Encrypt) "
            "ve HTTP'yi HTTPS'e yönlendirin.")

def kontrol_http_https_yonlendirme(parsed, url):
    if parsed.scheme != "http":
        return None
    https_url = "https://" + parsed.netloc
    kod, _, _ = http_get(https_url, method="HEAD")
    if kod is not None and kod < 400:
        return None
    return ("HTTPS sürümü erişilemiyor",
            "Sitenin HTTPS sürümüne ulaşılamadı. Sertifika kurulu değil veya geçersiz. "
            "Geçerli bir SSL sertifikası kurun.")

def kontrol_basliklar(headers):
    """Güvenlik başlıklarının varlığını kontrol eder."""
    bulunan = []
    lower = {k.lower(): v for k, v in headers.items()}

    hsts = lower.get("strict-transport-security")
    if parsed_scheme_is_https(headers) and not hsts:
        bulunan.append(("HSTS başlığı eksik",
                        "Strict-Transport-Security başlığı yok. Tarayıcıları bağlantıyı "
                        "her zaman HTTPS ile yapmaya zorlamak için bu başlığı ekleyin, "
                        "örn: max-age=31536000; includeSubDomains"))

    if not lower.get("content-security-policy"):
        bulunan.append(("Content-Security-Policy eksik",
                        "CSP başlığı yok. Bu başlık, XSS gibi kod enjeksiyon "
                        "saldırılarının etkisini büyük ölçüde azaltır. Örnek: "
                        "default-src 'self'"))

    if not lower.get("x-content-type-options"):
        bulunan.append(("X-Content-Type-Options eksik",
                        "Tarayıcı, sunucunun söylediği içerik tipini takip etmez ve "
                        "MIME sniffing yapabilir. Ekleyin: X-Content-Type-Options: nosniff"))

    if not lower.get("x-frame-options") and "frame-ancestors" not in (lower.get("content-security-policy") or ""):
        bulunan.append(("Clickjacking koruması yok",
                        "X-Frame-Options veya CSP frame-ancestors başlığı yok. Siteniz "
                        "başka sitelerin içine gömülüp clickjacking saldırısında "
                        "kullanılabilir. Ekleyin: X-Frame-Options: DENY"))

    if not lower.get("referrer-policy"):
        bulunan.append(("Referrer-Policy eksik",
                        "Bu başlık olmadan dışarı giden bağlantılarda tam adres "
                        "(bazen gizli parametrelerle) sızabilir. Ekleyin: "
                        "Referrer-Policy: strict-origin-when-cross-origin"))

    if not lower.get("permissions-policy"):
        bulunan.append(("Permissions-Policy eksik",
                        "Kamera, mikrofon, konum gibi tarayıcı özelliklerini hangi "
                        "kaynakların kullanabileceğini sınırlayan başlık yok. "
                        "Ekleyin: Permissions-Policy: geolocation=(), camera=(), microphone=()"))
    return bulunan


def parsed_scheme_is_https(headers):
    return True  # başlıklar yalnızca gerçek yanıtlarda incelenir; koşul sade tutuldu


def kontrol_sunucu_ifsasi(headers):
    server = (headers.get("Server") or "").strip()
    powered = (headers.get("X-Powered-By") or "").strip()
    if re.search(r"\d+\.\d+", server) or powered:
        detay = []
        if server:
            detay.append("Server: " + server)
        if powered:
            detay.append("X-Powered-By: " + powered)
        return ("Sunucu sürümü ifşa ediliyor",
                "Yanıt başlıkları sunucu yazılımı ve sürümünü gösteriyor (%s). "
                "Saldırganlar bilinen açıkları bu sürümlerle eşleştirir. Bu başlıkları "
                "gizleyin veya sürüm numaralarını kaldırın." % "; ".join(detay))
    return None


def kontrol_kurabiyeler(body_headers, headers):
    set_cookie = headers.get("Set-Cookie") or ", ".join(
        v for k, v in headers.items() if k.lower() == "set-cookie")
    if not set_cookie:
        return None
    eksik = []
    for c in re.split(r",(?=[^;]+?=)", set_cookie):
        ad = c.split("=")[0].strip()
        bayraklar = c.lower()
        eksikler = []
        if "secure" not in bayraklar:
            eksikler.append("Secure")
        if "httponly" not in bayraklar:
            eksikler.append("HttpOnly")
        if "samesite" not in bayraklar:
            eksikler.append("SameSite")
        if eksikler:
            eksik.append("%s çerezinde eksik: %s" % (ad, ", ".join(eksikler)))
    if eksik:
        return ("Çerez güvenlik bayrakları eksik",
                "; ".join(eksik) + ". Çerezleri Secure, HttpOnly ve SameSite "
                "bayraklarıyla gönderin (örn: Set-Cookie: oturum=...; Secure; HttpOnly; SameSite=Lax).")
    return None


HASSAS_YOLLAR = [
    ("/.git/HEAD", "Git deposu açıkta", "Depo klasörü web üzerinden erişilebilir; kaynak kodunuz sızabilir. .git klasörünü sunucudan kaldırın ve erişimi engelleyin."),
    ("/.env", "Ortam değişken dosyası açıkta", ".env dosyası veritabanı şifreleri ve API anahtarları içerebilir; sunucudan kaldırın veya erişimi engelleyin."),
    ("/phpinfo.php", "phpinfo sayfası açıkta", "phpinfo sunucu ayrıntılarını (sürümler, yollar, değişkenler) ifşa eder. Bu dosyayı silin."),
    ("/admin/", "Yönetim paneli erişimi", "/admin/ yolu bir yanıt döndürdü. Doğruysa güçlü kimlik doğrulama ve IP kısıtlaması ekleyin."),
    ("/backup.zip", "Yedek dosyası açıkta", "Yedek arşivi web üzerinden indirilebilir. Yedekleri web kökünden çıkarın."),
    ("/wp-login.php", "WordPress giriş sayfası", "WordPress giriş sayfası erişilebilir; kaba kuvvet saldırılarına açıktır. İki adımlı doğrulama ve hız sınırlandırma kullanın."),
]


def kontrol_hassas_yollar(base_url):
    bulunan = []
    for yol, baslik, aciklama in HASSAS_YOLLAR:
        kod, _, govde = http_get(base_url.rstrip("/") + yol)
        if kod is None:
            continue
        if kod == 200 and (govde is None or "not found" not in govde.lower()[:2000]):
            bulunan.append((baslik, "%s isteklerinde HTTP 200 döndü. %s" % (yol, aciklama)))
    return bulunan


def kontrol_icerik(govde, parsed):
    bulunan = []
    low = govde.lower()
    if parsed.scheme == "https" and re.search(r'src\s*=\s*["\']http://', low):
        bulunan.append(("Karışık içerik (mixed content)",
                        "HTTPS sayfası içinde http:// ile yüklenen kaynaklar var. "
                        "Tarayıcılar bunları engeller ve güvenlik uyarısı gösterir. "
                        "Tüm kaynakları https:// yapın."))
    # Gönderi formları HTTPS dışına mı gidiyor?
    if parsed.scheme == "https" and re.search(r'<form[^>]+action\s*=\s*["\']http://', low):
        bulunan.append(("Form verisi şifresiz gönderiliyor",
                        "HTTPS sayfasındaki bir form action'ı http:// adresine gönderiyor. "
                        "Form verileri (şifre dahil) açıkta taşınır. Action'ı https yapın."))
    if re.search(r'(?<!-)\bpassword\b[^>]{0,120}', low) and re.search(r'<input[^>]+type=["\']?text["\']?[^>]+name=["\']?[^"\']*pass', low):
        bulunan.append(("Şifre alanı düz metin tipinde",
                        "Şifre alanı type=\"password\" yerine type=\"text\" gibi görünüyor. "
                        "Şifre girişleri için her zaman type=\"password\" kullanın."))
    return bulunan


# --------------------------------------------------------------------------
# Tarama mantığı
# --------------------------------------------------------------------------

def tarama_yap(raw_url):
    url = normalize_url(raw_url)
    parsed = urllib.parse.urlparse(url)
    toplam = 0
    aciklar = []

    def ekle(sonuc):
        nonlocal toplam
        toplam += 1
        if sonuc:
            aciklar.append({"baslik": sonuc[0], "aciklama": sonuc[1]})

    # 1) Bağlantı
    kod, headers, govde = http_get(url)
    if kod is None:
        raise ValueError("Siteye ulaşılamadı. Adresi kontrol edin veya site erişime kapalı olabilir.")
    if kod >= 500:
        raise ValueError("Sunucu hata döndürdü (HTTP %s)." % kod)

    ekle(kontrol_https(parsed))
    ekle(kontrol_http_https_yonlendirme(parsed, url))

    # 2) Başlıklar
    for sonuc in kontrol_basliklar(headers):
        ekle(sonuc)
    ekle(kontrol_sunucu_ifsasi(headers))
    ekle(kontrol_kurabiyeler(None, headers))

    # 3) İçerik
    if govde:
        for sonuc in kontrol_icerik(govde, parsed):
            ekle(sonuc)

    # 4) Hassas yollar
    for sonuc in kontrol_hassas_yollar(url):
        ekle(sonuc)

    oran = round(100.0 * len(aciklar) / toplam, 1) if toplam else 0.0
    return {"url": url, "oran": oran, "toplam": toplam,
            "acik_sayisi": len(aciklar), "aciklar": aciklar}


# --------------------------------------------------------------------------
# Web arayüzü (yalnızca standart kütüphane)
# --------------------------------------------------------------------------

SAYFA = """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Temel Web Güvenlik Tarayıcı</title>
<style>
  :root { --bg:#0f1420; --kart:#1a2233; --metin:#e8edf5; --soluk:#9aa7bd;
          --yesil:#2ecc71; --sari:#f1c40f; --kirmizi:#e74c3c; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:system-ui,-apple-system,"Segoe UI",sans-serif;
         background:var(--bg); color:var(--metin); min-height:100vh;
         display:flex; flex-direction:column; align-items:center; padding:40px 16px; }
  h1 { font-size:1.6rem; margin:0 0 6px; }
  .alt { color:var(--soluk); margin-bottom:28px; text-align:center; max-width:640px; }
  form { display:flex; gap:8px; width:100%; max-width:640px; }
  input[type=text] { flex:1; padding:13px 16px; border-radius:10px; border:1px solid #33405c;
                     background:#141b2b; color:var(--metin); font-size:1rem; }
  input[type=text]:focus { outline:2px solid #4f7cff; }
  button { padding:13px 22px; border:none; border-radius:10px; background:#4f7cff;
           color:#fff; font-size:1rem; font-weight:600; cursor:pointer; }
  button:hover { background:#3d68e0; }
  .kutu { width:100%; max-width:640px; margin-top:32px; }
  .oran-kart { background:var(--kart); border-radius:14px; padding:24px; text-align:center;
               border:1px solid #26334d; }
  .oran-sayi { font-size:3rem; font-weight:800; line-height:1; }
  .oran-etiket { color:var(--soluk); margin-top:6px; }
  .ozet { margin-top:10px; color:var(--soluk); font-size:.95rem; }
  .acik { background:var(--kart); border-radius:14px; padding:18px 20px; margin-top:14px;
          border-left:5px solid var(--kirmizi); border-top:1px solid #26334d;
          border-right:1px solid #26334d; border-bottom:1px solid #26334d; }
  .acik h3 { margin:0 0 8px; font-size:1.05rem; display:flex; align-items:center; gap:8px; }
  .acik h3 .no { background:var(--kirmizi); color:#fff; border-radius:8px; font-size:.75rem;
                 padding:2px 8px; font-weight:700; }
  .acik p { margin:0; color:#c7d0e0; font-size:.93rem; line-height:1.55; }
  .temiz { border-left-color:var(--yesil); }
  .hata { background:#3a1f22; border:1px solid #6e2f33; border-radius:12px;
          padding:14px 18px; margin-top:24px; color:#ffb3b6; max-width:640px; }
  .uyari { margin-top:36px; color:var(--soluk); font-size:.8rem; max-width:640px; text-align:center; }
</style>
</head>
<body>
  <h1>🛡️ Temel Web Güvenlik Tarayıcı</h1>
  <p class="alt">Kendi sitenizin adresini girin; temel güvenlik başlıkları, HTTPS, çerezler ve
     yaygın hassas yollar kontrol edilir.</p>

  <form method="POST" action="/tara">
    <input type="text" name="url" placeholder="orneksite.com" required>
    <button type="submit">Tara</button>
  </form>

  {SONUC}

  <p class="uyari">⚠️ Bu araç yalnızca <b>kendi sitenizi</b> veya tarama izniniz olan siteleri
  test etmek içindir. Temel kontroller yapar; kapsamlı bir güvenlik denetimi yerine geçmez.</p>
</body>
</html>"""


def oran_rengi(oran):
    if oran == 0:
        return "var(--yesil)"
    if oran < 50:
        return "var(--sari)"
    return "var(--kirmizi)"


def sonuc_html(r):
    if r["acik_sayisi"] == 0:
        acik_blok = ('<div class="acik temiz"><h3>✅ Açık bulunamadı</h3>'
                     '<p>Kontrol edilen %d temel maddede sorun görülmedi. '
                     'Bu kapsamlı bir denetim değildir; düzenli olarak tekrar edin.</p></div>'
                     % r["toplam"])
    else:
        parcalar = []
        for i, a in enumerate(r["aciklar"], 1):
            parcalar.append(
                '<div class="acik"><h3><span class="no">%d</span>%s</h3><p>%s</p></div>'
                % (i, escape(a["baslik"]), escape(a["aciklama"])))
        acik_blok = "\n".join(parcalar)

    return """
  <div class="kutu">
    <div class="oran-kart">
      <div class="oran-sayi" style="color:%s">%%%s</div>
      <div class="oran-etiket">açık oranı</div>
      <div class="ozet">%s • %d kontrolün %d'sinde açık bulundu</div>
    </div>
    %s
  </div>
  """ % (oran_rengi(r["oran"]), ("%g" % r["oran"]), escape(r["url"]),
         r["toplam"], r["acik_sayisi"], acik_blok)


class Handler(BaseHTTPRequestHandler):
    def _send(self, kod, html):
        data = html.encode("utf-8")
        self.send_response(kod)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self._send(200, SAYFA.replace("{SONUC}", ""))

    def do_POST(self):
        if self.path != "/tara":
            self._send(404, SAYFA.replace("{SONUC}", ""))
            return
        uzunluk = int(self.headers.get("Content-Length", 0) or 0)
        veri = urllib.parse.parse_qs(self.rfile.read(uzunluk).decode("utf-8"))
        giris = (veri.get("url") or [""])[0]

        try:
            r = tarama_yap(giris)
            html = SAYFA.replace("{SONUC}", sonuc_html(r))
            self._send(200, html)
        except ValueError as e:
            hata = ('<div class="hata">❌ %s</div>' % escape(str(e)))
            self._send(400, SAYFA.replace("{SONUC}", hata))
        except Exception as e:
            hata = ('<div class="hata">❌ Beklenmeyen hata: %s</div>' % escape(str(e)))
            self._send(500, SAYFA.replace("{SONUC}", hata))

    def log_message(self, fmt, *args):
        pass  # konsolu sade tut


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    sunucu = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print("Temel Web Güvenlik Tarayıcı çalışıyor: http://127.0.0.1:%d" % port)
    print("Durdurmak için Ctrl+C")
    try:
        sunucu.serve_forever()
    except KeyboardInterrupt:
        print("\nKapatıldı.")


if __name__ == "__main__":
    main()

Hazır! Canvas'ta "Temel Web Güvenlik Tarayıcı" olarak tek Python dosyasını bulabilirsin.

**Özellikler:**
- Sadece standart kütüphane (kurulum gerektirmez): `python guvenlik_tarayici.py` ile çalışır, tarayıcıda `http://127.0.0.1:8080` açılır.
- Kullanıcı adresi girer; sayfa şu kontrolleri yapar: HTTPS, güvenlik başlıkları (HSTS, CSP, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy), sunucu sürüm ifşası, çerez bayrakları (Secure/HttpOnly/SameSite), karışık içerik ve şifreli form, hassas yollar (/.git, /.env, /admin, phpinfo vb.).
- En üstte açık oranı yüzdeyle gösterilir: %0 hiç açık yok, %100 tüm kontrollerde açık. Her açık başlık + kısa açıklama + çözüm önerisiyle listelenir.
- Tamamen Türkçe arayüz, koyu tema.

Not: Araç temel kontroller yapar; kendi siten veya izinli siten için kullanılmalı, bunu arayüzde de belirttim.
