# DeepSeek (Akıllı Arama açık) · Konu 1 · P2

python
Kopyala
İndir
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vibe Coding Güvenlik Kontrol Paneli
Tek dosya, tek iş: kullanıcının sitesini temel güvenlik açıklarına karşı tarar.
Çalıştırmak için:  python guvenlik_kontrol.py
Gereksinim: flask  (pip install flask)
"""

import re
import ssl
import socket
import urllib.request
import urllib.error
import urllib.parse
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

from flask import Flask, request, render_template_string

app = Flask(__name__)

# ---------------------------------------------------------------------------
# HTML ŞABLONU
# ---------------------------------------------------------------------------
HTML = r"""
<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vibe Coding Güvenlik Kontrolü</title>
<style>
  :root {
    --bg: #0f1117;
    --card: #171a23;
    --text: #e6e8ef;
    --muted: #9aa0b0;
    --ok: #2ecc71;
    --warn: #f1c40f;
    --bad: #e74c3c;
    --accent: #6c5ce7;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; padding: 24px;
    font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
    background: var(--bg); color: var(--text);
  }
  .wrap { max-width: 860px; margin: 0 auto; }
  h1 { font-size: 1.6rem; margin: 0 0 6px; }
  .sub { color: var(--muted); margin: 0 0 24px; font-size: .95rem; }
  form {
    display: flex; gap: 10px; flex-wrap: wrap;
    background: var(--card); padding: 16px; border-radius: 14px;
  }
  input[type=text] {
    flex: 1; min-width: 240px;
    padding: 12px 14px; border-radius: 10px;
    border: 1px solid #2a2f3d; background: #0f1117; color: var(--text);
    font-size: 1rem;
  }
  button {
    padding: 12px 22px; border: 0; border-radius: 10px;
    background: var(--accent); color: #fff; font-size: 1rem;
    cursor: pointer; font-weight: 600;
  }
  button:disabled { opacity: .6; cursor: wait; }
  .score-box {
    margin: 24px 0; background: var(--card); border-radius: 14px;
    padding: 22px; text-align: center;
  }
  .score-num { font-size: 3rem; font-weight: 800; line-height: 1; }
  .score-label { color: var(--muted); margin-top: 6px; }
  .bar {
    height: 14px; border-radius: 7px; background: #0f1117;
    margin-top: 16px; overflow: hidden;
  }
  .bar-fill { height: 100%; border-radius: 7px; transition: width .5s ease; }
  .finding {
    background: var(--card); border-radius: 12px; padding: 16px 18px;
    margin-bottom: 12px; border-left: 5px solid var(--bad);
  }
  .finding h3 { margin: 0 0 6px; font-size: 1.05rem; }
  .finding p { margin: 0; color: var(--muted); font-size: .93rem; line-height: 1.45; }
  .safe {
    background: var(--card); border-radius: 12px; padding: 18px;
    text-align: center; color: var(--ok); font-weight: 600;
  }
  .err { color: var(--bad); }
  .note { color: var(--muted); font-size: .85rem; margin-top: 24px; }
</style>
</head>
<body>
<div class="wrap">
  <h1>🔎 Vibe Coding Güvenlik Kontrolü</h1>
  <p class="sub">Sitenizin adresini yazın; temel güvenlik açıklarını kontrol edelim.</p>

  <form method="post" id="form" onsubmit="this.querySelector('button').disabled=true">
    <input type="text" name="url" placeholder="ornek.com veya https://ornek.com"
           value="{{ url }}" required>
    <button type="submit">Kontrol Et</button>
  </form>

  {% if error %}
    <p class="err" style="margin-top:20px">⚠️ {{ error }}</p>
  {% endif %}

  {% if score is not none %}
  <div class="score-box">
    <div class="score-num" style="color: {{ score_color }}">{{ score }}%</div>
    <div class="score-label">Açık oranı — %0 temiz, %100 her kontrol açık verdi</div>
    <div class="bar">
      <div class="bar-fill" style="width: {{ score }}%; background: {{ score_color }}"></div>
    </div>
    <p class="score-label" style="margin-top:10px">
      {{ checked }} kontrol yapıldı · {{ findings|length }} açık bulundu
    </p>
  </div>

  {% if findings %}
    {% for f in findings %}
    <div class="finding">
      <h3>⚠️ {{ f.title }}</h3>
      <p>{{ f.desc }}</p>
    </div>
    {% endfor %}
  {% else %}
    <div class="safe">✅ Bilinen temel açıklardan hiçbiri tespit edilmedi.</div>
  {% endif %}
  {% endif %}

  <p class="note">
    Bu araç yalnızca <strong>temel</strong> ve <strong>yüzeysel</strong> kontroller yapar.
    Profesyonel bir güvenlik denetiminin yerini tutmaz. Sadece kendi sitenizde kullanın.
  </p>
</div>
</body>
</html>
"""

# ---------------------------------------------------------------------------
# YARDIMCI FONKSİYONLAR
# ---------------------------------------------------------------------------

USER_AGENT = "VibeCodingSecurityChecker/1.0"


def normalize_url(raw: str):
    """Kullanıcı girdisini düzgün bir URL'ye çevirir."""
    raw = raw.strip()
    if not raw:
        return None
    if not re.match(r"^https?://", raw, re.I):
        raw = "http://" + raw
    parsed = urllib.parse.urlparse(raw)
    if not parsed.netloc:
        return None
    # Yol kısmını at, sadece şema + host tut
    return f"{parsed.scheme}://{parsed.netloc}"


def fetch(url: str, timeout: int = 8):
    """URL'ye istek atar; (durum_kodu, başlıklar, gövde, hata) döner."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read(200_000).decode("utf-8", errors="replace")
            headers = {k.lower(): v for k, v in resp.headers.items()}
            return resp.status, headers, body, None
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read(200_000).decode("utf-8", errors="replace")
        except Exception:
            pass
        headers = {k.lower(): v for k, v in e.headers.items()} if e.headers else {}
        return e.code, headers, body, None
    except Exception as e:
        return None, {}, "", str(e)


# ---------------------------------------------------------------------------
# KONTROLLER
# ---------------------------------------------------------------------------

def check_https(base: str, http_headers: dict, http_body: str):
    """HTTPS yönlendirmesi ve sertifika geçerliliği."""
    findings = []

    if base.startswith("http://"):
        # HTTP üzerinden geldiysek HTTPS'e yönlendirme var mı?
        https_url = "https://" + base[len("http://"):]
        status, headers, _, err = fetch(https_url)
        if err:
            findings.append({
                "title": "HTTPS bağlantısı kurulamıyor",
                "desc": "Siteniz HTTPS üzerinden erişilebilir değil. "
                        "Trafiğiniz şifresiz gidiyor olabilir."
            })
        else:
            # HTTP isteği HTTPS'e yönlendiriyor mu?
            loc = http_headers.get("location", "")
            if not loc.startswith("https://"):
                findings.append({
                    "title": "HTTP → HTTPS yönlendirmesi yok",
                    "desc": "HTTP ile gelen ziyaretçiler otomatik olarak HTTPS'e "
                            "yönlendirilmiyor. Arama motorları ve tarayıcılar bunu "
                            "güvenlik zayıflığı olarak işaretler."
                })
    else:
        # Zaten HTTPS, sertifikayı doğrula
        try:
            host = urllib.parse.urlparse(base).hostname
            ctx = ssl.create_default_context()
            with socket.create_connection((host, 443), timeout=8) as sock:
                with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                    cert = ssock.getpeercert()
                    if not cert:
                        findings.append({
                            "title": "SSL sertifikası doğrulanamadı",
                            "desc": "Sunucunun SSL sertifikası geçerli değil."
                        })
        except ssl.SSLError:
            findings.append({
                "title": "Geçersiz SSL sertifikası",
                "desc": "Sitenizin SSL sertifikası geçersiz veya süresi dolmuş. "
                        "Tarayıcılar ziyaretçilere güvenlik uyarısı gösterecektir."
            })
        except Exception:
            pass

    return findings


def check_security_headers(headers: dict):
    """Temel güvenlik başlıklarını kontrol eder."""
    findings = []

    checks = [
        ("content-security-policy",
         "Content-Security-Policy (CSP) başlığı eksik",
         "CSP, tarayıcının hangi kaynaklardan içerik yükleyebileceğini kısıtlar. "
         "XSS saldırılarına karşı en önemli savunmalardan biridir."),
        ("x-frame-options",
         "X-Frame-Options başlığı eksik",
         "Bu başlık olmadan siteniz başka bir sitenin iframe'i içine gömülerek "
         "clickjacking saldırısına açık hale gelir."),
        ("x-content-type-options",
         "X-Content-Type-Options başlığı eksik",
         "Tarayıcının dosya türlerini tahmin etmesini engeller (MIME sniffing). "
         "Eksikliği bazı tarayıcı saldırılarına zemin hazırlar."),
        ("strict-transport-security",
         "Strict-Transport-Security (HSTS) başlığı eksik",
         "HSTS, tarayıcıya sadece HTTPS kullanmasını söyler. "
         "Eksikliği ilk bağlantıda SSL stripping saldırısına izin verir."),
        ("referrer-policy",
         "Referrer-Policy başlığı eksik",
         "Dış sitelere giden bağlantılarda hangi adres bilgisinin paylaşılacağını "
         "kontrol eder. Eksikliği bilgi sızıntısına yol açabilir."),
        ("permissions-policy",
         "Permissions-Policy başlığı eksik",
         "Kamera, mikrofon, konum gibi tarayıcı izinlerinin hangi kaynaklara "
         "verileceğini sınırlar."),
    ]

    for header, title, desc in checks:
        if header not in headers:
            findings.append({"title": title, "desc": desc})

    # Server başlığı sürüm bilgisi sızdırıyor mu?
    server = headers.get("server", "")
    if re.search(r"\d", server):
        findings.append({
            "title": "Server başlığı sürüm bilgisi sızdırıyor",
            "desc": f"Sunucu yanıtı '{server}' gibi bir değer içeriyor. "
                    "Bu, saldırganların bilinen sürüm açıklarını hedeflemesini kolaylaştırır."
        })

    # X-Powered-By gibi teknoloji ifşası
    if "x-powered-by" in headers:
        findings.append({
            "title": "X-Powered-By başlığı teknoloji ifşa ediyor",
            "desc": f"'{headers['x-powered-by']}' bilgisi açıkça paylaşılıyor. "
                    "Kullanılan yazılım ve sürümü gizlemek daha güvenlidir."
        })

    return findings


def check_cookies(headers: dict):
    """Set-Cookie başlıklarındaki güvenlik bayraklarını kontrol eder."""
    findings = []
    cookies = headers.get("set-cookie", "")
    if not cookies:
        return findings

    # Büyük/küçük harf duyarsız tüm çerezleri tek tek inceleyelim
    raw = headers.get("set-cookie", "")
    # urllib başlıkları birleştirdiği için virgülle ayrılmış olabilir; kaba böl
    # (gerçek dünyada birden fazla Set-Cookie nadirdir; basit tutuyoruz)
    low = raw.lower()

    if "httponly" not in low:
        findings.append({
            "title": "Çerezlerde HttpOnly bayrağı yok",
            "desc": "Set-Cookie başlığında HttpOnly yok. Bu, JavaScript ile çerezlerin "
                    "okunabilmesine ve XSS ile çalınmasına yol açabilir."
        })
    if "secure" not in low:
        findings.append({
            "title": "Çerezlerde Secure bayrağı yok",
            "desc": "Çerezler HTTPS dışında da gönderilebiliyor. "
                    "Ağ üzerinden dinlenme riskini artırır."
        })
    if "samesite" not in low:
        findings.append({
            "title": "Çerezlerde SameSite bayrağı yok",
            "desc": "SameSite olmadan çerezler siteler arası isteklerde de "
                    "gönderilir; CSRF saldırılarına karşı koruma azalır."
        })

    return findings


def check_forms_and_mixed_content(base: str, body: str):
    """Form güvenliği ve karışık içerik (mixed content) taraması."""
    findings = []
    low = body.lower()

    # Şifresiz form action
    forms = re.findall(r"<form[^>]*action\s*=\s*['\"]?([^'\"\s>]+)", body, re.I)
    insecure_forms = [a for a in forms if a.lower().startswith("http://")]
    if insecure_forms:
        findings.append({
            "title": "Şifresiz (HTTP) form hedefi",
            "desc": "Bir veya daha fazla form 'http://' adresine gönderim yapıyor. "
                    "Girilen veriler (şifre, kart bilgisi vb.) şifresiz iletilir."
        })

    # HTTP kaynaklı script / img / link
    mixed = re.findall(r"(?:src|href)\s*=\s*['\"]http://[^'\"]+", body, re.I)
    if mixed and base.startswith("https://"):
        findings.append({
            "title": "Karışık içerik (Mixed Content)",
            "desc": f"HTTPS sayfası içinde {len(mixed)} adet HTTP kaynağı var "
                    "(script/görsel/bağlantı). Tarayıcı bunları engelleyebilir veya "
                    "sayfa bütünlüğünü bozabilir."
        })

    # Autocomplete="off" olmayan şifre alanı (yaygın ama düşük öncelikli, atlıyoruz)

    return findings


def check_directory_listing(base: str):
    """Yaygın açık dizin listeleme ve hassas dosya erişimlerini dener."""
    findings = []
    paths = [
        ("/.git/HEAD", "Git deposu dışarıya açık",
         "'.git/HEAD' dosyası herkese açık. Kaynak kodunuz ve geçmişiniz "
         "indirilebilir; bu ciddi bir bilgi sızıntısıdır."),
        ("/.env", "Ortam değişkenleri (.env) dosyası açık",
         "'.env' dosyası herkese açık. API anahtarları, veritabanı şifreleri "
         "gibi kritik bilgiler sızmış olabilir."),
        ("/robots.txt", None, None),  # kontrol yok, bilgi amaçlı
        ("/backup.zip", "Yedek dosyası erişilebilir",
         "'/backup.zip' herkese açık. Eski kod veya veri sızıntısına yol açabilir."),
    ]

    for path, title, desc in paths:
        if title is None:
            continue
        status, _, body, _ = fetch(base + path, timeout=6)
        if status == 200 and body and len(body) < 500_000:
            # .env için içerik anahtar gibi görünüyor mu?
            if path == "/.env" and "=" not in body:
                continue
            if path == "/.git/HEAD" and not re.match(r"ref:", body.strip()):
                continue
            findings.append({"title": title, "desc": desc})

    return findings


def check_open_redirect(base: str):
    """Yaygın açık yönlendirme parametrelerini dener."""
    findings = []
    test_url = base + "/?next=https://example.com/"
    status, headers, _, err = fetch(test_url, timeout=6)
    if not err:
        loc = headers.get("location", "")
        if "example.com" in loc and "example.com" not in base:
            findings.append({
                "title": "Açık yönlendirme (Open Redirect)",
                "desc": "'next' parametresi harici bir adrese yönlendirme yapıyor. "
                        "Bu, kimlik avı saldırılarında güvenilir siteniz üzerinden "
                        "kötü adreslere yönlendirme için kullanılabilir."
            })
    return findings


# ---------------------------------------------------------------------------
# ANA TARAMA
# ---------------------------------------------------------------------------

def scan_site(raw_url: str):
    """Siteyi tarar; (skor, kontrol_sayısı, bulgular) döner."""
    base = normalize_url(raw_url)
    if not base:
        raise ValueError("Geçersiz adres. Örnek: ornek.com veya https://ornek.com")

    # İlk istek
    status, headers, body, err = fetch(base)
    if err:
        raise ValueError(f"Siteye ulaşılamadı: {err}")

    # Kontrolleri paralel çalıştıralım
    all_findings = []

    with ThreadPoolExecutor(max_workers=4) as ex:
        futures = {
            ex.submit(check_https, base, headers, body): "https",
            ex.submit(check_security_headers, headers): "headers",
            ex.submit(check_cookies, headers): "cookies",
            ex.submit(check_forms_and_mixed_content, base, body): "forms",
            ex.submit(check_directory_listing, base): "dirs",
            ex.submit(check_open_redirect, base): "redirect",
        }
        for fut in as_completed(futures):
            try:
                all_findings.extend(fut.result())
            except Exception:
                pass

    # Puanlama: her kontrol edilen başlık/konu için 1 puan; bulgu varsa 1
    # Basit yaklaşım: kontrol edilen toplam başlık sayısına göre oran.
    # Bulgu sayısı / toplam kontrol sayısı
    # Kontrol sayısını sabitleyelim:
    total_checks = 12  # https, csp, xfo, xcto, hsts, referrer, permissions,
                       # server, x-powered, cookie bayrakları (3), form/mixed

    # Bulgu sayısı kontrol sayısını aşabilir; oranı %100 ile sınırla
    score = min(100, round(len(all_findings) * 100 / total_checks))

    return score, total_checks, all_findings


# ---------------------------------------------------------------------------
# FLASK ROTASI
# ---------------------------------------------------------------------------

@app.route("/", methods=["GET", "POST"])
def index():
    url = ""
    error = None
    score = None
    findings = []
    checked = 0
    score_color = "#2ecc71"

    if request.method == "POST":
        url = request.form.get("url", "").strip()
        try:
            score, checked, findings = scan_site(url)
            if score >= 60:
                score_color = "#e74c3c"
            elif score >= 25:
                score_color = "#f1c40f"
            else:
                score_color = "#2ecc71"
        except ValueError as e:
            error = str(e)
        except Exception as e:
            error = f"Beklenmeyen hata: {e}"

    return render_template_string(
        HTML, url=url, error=error, score=score,
        checked=checked, findings=findings, score_color=score_color
    )


if __name__ == "__main__":
    print("\n✅  Vibe Coding Güvenlik Kontrolü başladı")
    print("🌐  Tarayıcıda aç: http://127.0.0.1:5000\n")
    app.run(host="127.0.0.1", port=5000, debug=False)

Kurulum ve çalıştırma:

bash
Kopyala
İndir
pip install flask
python guvenlik_kontrol.py

Tarayıcıda http://127.0.0.1:5000 adresini açın, sitenizin adresini yazın ve "Kontrol Et"e basın.

Neler kontrol ediliyor (kısa liste):

HTTPS yönlendirmesi ve SSL sertifikası

CSP, X-Frame-Options, HSTS, Referrer-Policy gibi güvenlik başlıkları

Server / X-Powered-By bilgi sızıntısı

Çerezlerde HttpOnly, Secure, SameSite bayrakları

Şifresiz form hedefleri ve karışık içerik

.git, .env, backup.zip gibi açık dosyalar

Açık yönlendirme (?next=)

Puanlama: ~12 temel kontrol üzerinden bulunan açık sayısı oranlanır. %0 = hiç açık yok, %100 = her kontrolde açık var.