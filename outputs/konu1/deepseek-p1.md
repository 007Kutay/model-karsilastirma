# DeepSeek (Akıllı Arama açık) · Konu 1 · P1

İşte tek dosyada çalışan, hem web sayfasını açan hem de temel güvenlik kontrollerini yapan bir Python uygulaması. Flask kullanır, harici bağımlılık olarak sadece flask ve requests gerekir (pip install flask requests).

python
Kopyala
İndir
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Basit Web Güvenlik Kontrol Aracı
Kullanım: python guvenlik_kontrol.py
Tarayıcıda http://127.0.0.1:5000 adresini açın, site adresini girin.
"""

import re
import ssl
import socket
import datetime
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor

import requests
from flask import Flask, request, render_template_string

app = Flask(__name__)

# ---------------------------------------------------------------
# HTML ŞABLONU (Türkçe, sade arayüz)
# ---------------------------------------------------------------
HTML = """
<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Web Güvenlik Kontrol Aracı</title>
<style>
  body { font-family: -apple-system, Segoe UI, Roboto, sans-serif;
         background:#f4f6f8; color:#222; margin:0; padding:24px; }
  .container { max-width: 900px; margin: 0 auto; }
  h1 { color:#1a3d6d; }
  form { background:#fff; padding:16px; border-radius:10px;
         box-shadow:0 1px 4px rgba(0,0,0,.1); display:flex; gap:8px; }
  input[type=text] { flex:1; padding:10px; border:1px solid #ccc;
                     border-radius:6px; font-size:15px; }
  button { padding:10px 20px; background:#1a3d6d; color:#fff;
           border:none; border-radius:6px; cursor:pointer; font-size:15px; }
  button:hover { background:#27548a; }
  .card { background:#fff; border-radius:10px; padding:16px;
          margin-top:12px; box-shadow:0 1px 4px rgba(0,0,0,.08);
          border-left:6px solid #ccc; }
  .ok   { border-left-color:#2e7d32; }
  .warn { border-left-color:#f9a825; }
  .bad  { border-left-color:#c62828; }
  .info { border-left-color:#1565c0; }
  .title { font-weight:600; font-size:16px; margin-bottom:4px; }
  .desc  { font-size:14px; color:#444; line-height:1.5; }
  .badge { display:inline-block; padding:2px 8px; border-radius:12px;
           font-size:12px; color:#fff; margin-left:6px; }
  .b-ok { background:#2e7d32; } .b-warn { background:#f9a825; }
  .b-bad { background:#c62828; } .b-info { background:#1565c0; }
  .score { text-align:center; padding:16px; background:#fff;
           border-radius:10px; margin-top:12px; }
  .score-num { font-size:42px; font-weight:700; }
  .small { font-size:12px; color:#888; }
</style>
</head>
<body>
<div class="container">
  <h1>🔒 Web Güvenlik Kontrol Aracı</h1>
  <p class="small">Kendi sitenizin adresini yazın; temel güvenlik eksiklerini Türkçe olarak listeler.</p>
  <form method="post">
    <input type="text" name="url" placeholder="örn: https://ornek.com"
           value="{{ url }}" required>
    <button type="submit">Kontrol Et</button>
  </form>

  {% if error %}
    <div class="card bad">
      <div class="title">Hata</div>
      <div class="desc">{{ error }}</div>
    </div>
  {% endif %}

  {% if score is not none %}
    <div class="score">
      <div class="small">Güvenlik Puanı</div>
      <div class="score-num" style="color:{{ score_color }}">{{ score }}/100</div>
      <div class="small">{{ score_text }}</div>
    </div>
  {% endif %}

  {% for r in results %}
    <div class="card {{ r.cls }}">
      <div class="title">{{ r.title }}
        <span class="badge b-{{ r.cls }}">{{ r.status }}</span>
      </div>
      <div class="desc">{{ r.desc }}</div>
    </div>
  {% endfor %}
</div>
</body>
</html>
"""

# ---------------------------------------------------------------
# KONTROL FONKSİYONLARI
# ---------------------------------------------------------------
def sonuc(baslik, durum, aciklama):
    """durum: ok | warn | bad | info"""
    etiket = {"ok": "Uygun", "warn": "Uyarı", "bad": "Eksik", "info": "Bilgi"}
    return {"title": baslik, "cls": durum, "status": etiket[durum],
            "desc": aciklama}


def kontrol_et(url: str):
    sonuclar = []

    # URL'yi düzelt
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    parsed = urlparse(url)
    host = parsed.hostname

    if not host:
        return [sonuc("Geçersiz Adres", "bad", "Girdiğiniz adres geçerli görünmüyor.")], None

    # -----------------------------------------------------------
    # 1) HTTPS kullanımı
    # -----------------------------------------------------------
    if parsed.scheme == "https":
        sonuclar.append(sonuc("HTTPS Kullanımı", "ok",
            "Site HTTPS üzerinden yayınlanıyor. Trafik şifreleniyor."))
    else:
        sonuclar.append(sonuc("HTTPS Kullanımı", "bad",
            "Site HTTP üzerinden yayınlanıyor! Trafik şifrelenmiyor. "
            "HTTPS'e geçmeniz ve tüm HTTP isteklerini HTTPS'e yönlendirmeniz gerekir."))

    # -----------------------------------------------------------
    # 2) SSL sertifikası ve geçerlilik süresi
    # -----------------------------------------------------------
    if parsed.scheme == "https":
        try:
            ctx = ssl.create_default_context()
            with socket.create_connection((host, 443), timeout=8) as sock:
                with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                    cert = ssock.getpeercert()
                    not_after = cert.get("notAfter")
                    expire = datetime.datetime.strptime(
                        not_after, "%b %d %H:%M:%S %Y %Z")
                    kalan = (expire - datetime.datetime.utcnow()).days
                    if kalan < 0:
                        sonuclar.append(sonuc("SSL Sertifikası", "bad",
                            "SSL sertifikasının süresi dolmuş!"))
                    elif kalan < 30:
                        sonuclar.append(sonuc("SSL Sertifikası", "warn",
                            f"SSL sertifikasının süresinin dolmasına {kalan} gün kaldı. "
                            "Yenilemeyi unutmayın."))
                    else:
                        sonuclar.append(sonuc("SSL Sertifikası", "ok",
                            f"SSL sertifikası geçerli. Kalan süre: {kalan} gün."))
        except ssl.SSLCertVerificationError:
            sonuclar.append(sonuc("SSL Sertifikası", "bad",
                "SSL sertifikası doğrulanamadı (geçersiz, süresi dolmuş veya "
                "alan adıyla uyuşmuyor)."))
        except Exception as e:
            sonuclar.append(sonuc("SSL Sertifikası", "warn",
                f"SSL sertifikası kontrol edilemedi: {e}"))

    # -----------------------------------------------------------
    # 3) HTTP isteği ve güvenlik başlıkları
    # -----------------------------------------------------------
    try:
        resp = requests.get(url, timeout=10, allow_redirects=True,
                            headers={"User-Agent": "GuvenlikKontrol/1.0"})
        headers = {k.lower(): v for k, v in resp.headers.items()}
        sonuclar.append(sonuc("Site Erişimi", "ok",
            f"Site yanıt verdi (HTTP {resp.status_code})."))
    except Exception as e:
        sonuclar.append(sonuc("Site Erişimi", "bad",
            f"Siteye ulaşılamadı: {e}"))
        return sonuclar, hesapla_puan(sonuclar)

    # Güvenlik başlıkları
    baslik_kontrolleri = [
        ("Strict-Transport-Security",
         "HSTS (Strict-Transport-Security)",
         "Tarayıcıya 'bu siteye sadece HTTPS ile bağlan' der. Eksikse "
         "saldırganlar HTTP'ye zorlayabilir. Öneri: max-age=31536000; includeSubDomains"),
        ("Content-Security-Policy",
         "CSP (Content-Security-Policy)",
         "XSS ve veri enjeksiyonu saldırılarını azaltır. Eksikse zararlı "
         "script'lerin çalışma riski artar."),
        ("X-Content-Type-Options",
         "X-Content-Type-Options",
         "Tarayıcının içerik türünü tahmin etmesini engeller (MIME sniffing). "
         "Öneri: nosniff"),
        ("X-Frame-Options",
         "X-Frame-Options",
         "Sitenizin başka sitelerde iframe içine gömülmesini engeller "
         "(clickjacking koruması). Öneri: DENY veya SAMEORIGIN"),
        ("Referrer-Policy",
         "Referrer-Policy",
         "Kullanıcı başka siteye geçerken hangi adres bilgisinin "
         "gönderileceğini kontrol eder. Öneri: strict-origin-when-cross-origin"),
        ("Permissions-Policy",
         "Permissions-Policy",
         "Kamera, mikrofon, konum gibi tarayıcı özelliklerinin "
         "kullanımını kısıtlar."),
    ]

    for header, baslik, aciklama in baslik_kontrolleri:
        if header in headers:
            sonuclar.append(sonuc(baslik, "ok",
                f"Başlık mevcut: {headers[header][:120]}"))
        else:
            sonuclar.append(sonuc(baslik, "warn",
                f"Bu güvenlik başlığı eksik. {aciklama}"))

    # Sunucu bilgisi sızıntısı
    server = headers.get("server", "")
    if server:
        if re.search(r"\d", server):  # sürüm numarası varsa
            sonuclar.append(sonuc("Sunucu Bilgisi Sızıntısı", "warn",
                f"Sunucu başlığı sürüm bilgisi içeriyor: '{server}'. "
                "Saldırganlara hedef bilgi verir; sürüm bilgisini gizleyin."))
        else:
            sonuclar.append(sonuc("Sunucu Bilgisi Sızıntısı", "ok",
                f"Sunucu başlığı: '{server}' (sürüm bilgisi yok)."))
    else:
        sonuclar.append(sonuc("Sunucu Bilgisi Sızıntısı", "ok",
            "Sunucu başlığı gönderilmiyor (iyi)."))

    # Çerez güvenliği
    cookies = resp.cookies
    if cookies:
        eksik = []
        for c in cookies:
            if not c.secure:
                eksik.append(f"{c.name}: Secure bayrağı yok")
            if not c.has_nonstandard_attr("HttpOnly"):
                eksik.append(f"{c.name}: HttpOnly bayrağı yok")
        if eksik:
            sonuclar.append(sonuc("Çerez Güvenliği", "warn",
                "Bazı çerezlerde güvenlik bayrakları eksik: " + "; ".join(eksik)))
        else:
            sonuclar.append(sonuc("Çerez Güvenliği", "ok",
                "Çerezlerde Secure ve HttpOnly bayrakları mevcut."))
    else:
        sonuclar.append(sonuc("Çerez Güvenliği", "info",
            "Bu yanıtta çerez gönderilmiyor (kontrol edilemedi)."))

    # HTTP -> HTTPS yönlendirmesi
    if parsed.scheme == "https":
        try:
            http_url = url.replace("https://", "http://", 1)
            r = requests.get(http_url, timeout=8, allow_redirects=False)
            if r.status_code in (301, 302, 307, 308) and \
               r.headers.get("Location", "").startswith("https://"):
                sonuclar.append(sonuc("HTTP→HTTPS Yönlendirmesi", "ok",
                    "HTTP istekleri HTTPS'e yönlendiriliyor."))
            else:
                sonuclar.append(sonuc("HTTP→HTTPS Yönlendirmesi", "bad",
                    "HTTP istekleri HTTPS'e yönlendirilmiyor! Kullanıcılar "
                    "şifresiz bağlanabilir."))
        except Exception:
            sonuclar.append(sonuc("HTTP→HTTPS Yönlendirmesi", "warn",
                "HTTP yönlendirmesi kontrol edilemedi."))

    return sonuclar, hesapla_puan(sonuclar)


def hesapla_puan(sonuclar):
    """Basit puanlama: ok=+1, warn=+0.5, bad=0, info=+0.5"""
    if not sonuclar:
        return None
    puan = 0
    for r in sonuclar:
        puan += {"ok": 1, "warn": 0.5, "bad": 0, "info": 0.5}[r["cls"]]
    return round(100 * puan / len(sonuclar))


def puan_metni(puan):
    if puan is None:
        return "", ""
    if puan >= 85:
        return "#2e7d32", "Harika! Temel güvenlik önlemleri büyük ölçüde alınmış."
    if puan >= 60:
        return "#f9a825", "Fena değil, ancak bazı eksikler var. Uyarıları inceleyin."
    return "#c62828", "Ciddi eksikler var! Öncelikle kırmızı maddeleri düzeltin."


# ---------------------------------------------------------------
# WEB ARAYÜZÜ
# ---------------------------------------------------------------
@app.route("/", methods=["GET", "POST"])
def index():
    url = ""
    results = []
    error = None
    score = None
    if request.method == "POST":
        url = request.form.get("url", "").strip()
        if not url:
            error = "Lütfen bir adres girin."
        else:
            try:
                results, score = kontrol_et(url)
            except Exception as e:
                error = f"Kontrol sırasında beklenmeyen hata: {e}"
    score_color, score_text = puan_metni(score)
    return render_template_string(HTML, url=url, results=results,
                                  error=error, score=score,
                                  score_color=score_color,
                                  score_text=score_text)


if __name__ == "__main__":
    print("=" * 60)
    print("  Web Güvenlik Kontrol Aracı başlatıldı.")
    print("  Tarayıcıda açın:  http://127.0.0.1:5000")
    print("  Durdurmak için:   Ctrl+C")
    print("=" * 60)
    app.run(host="127.0.0.1", port=5000, debug=False)
Nasıl çalışır?

Dosyayı guvenlik_kontrol.py olarak kaydedin.

Gerekli paketleri kurun: pip install flask requests

Çalıştırın: python guvenlik_kontrol.py

Tarayıcıda http://127.0.0.1:5000 adresini açın, sitenizin adresini yazın.

Yaptığı kontroller
Kontrol	Ne bakar
HTTPS kullanımı	Adres şifreli mi?
SSL sertifikası	Geçerli mi, kaç gün kaldı?
Güvenlik başlıkları	HSTS, CSP, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy
Sunucu bilgisi	Server başlığı sürüm sızdırıyor mu?
Çerezler	Secure / HttpOnly bayrakları var mı?
HTTP→HTTPS yönlendirmesi	HTTP istekleri HTTPS'e zorlanıyor mu?
Notlar

Sadece kendi sitenizde kullanın. Başka sitelere yönelik tarama izinsiz olabilir.

Bu araç "temel" kontroller yapar; tam bir sızma testi değildir. SQL enjeksiyonu, zafiyet taraması, port taraması gibi işlemler yapmaz.

Sonuçlar bilgilendirme amaçlıdır; kesin güvenlik kararı için profesyonel denetim gerekir.

HTTPS zorunlu olduğu için kontrol edilen sitenin SSL sertifikası geçersizse requests hata verebilir; bu durumda "Site Erişimi" maddesinde kırmızı uyarı görürsünüz.