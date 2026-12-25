# Gemini (Helium) · Konu 1 · P2

Aşağıdaki kodu guvenlik_kontrol.py olarak kaydedip ek bir paket kurmadan doğrudan çalıştırabilirsin. Standart Python kütüphanelerini kullanır, pasif ve güvenli kontroller (HTTPS ve temel güvenlik başlıkları) yapar.

Python
import html
import http.server
import re
import socketserver
import ssl
import urllib.error
import urllib.parse
import urllib.request

HOST = "127.0.0.1"
PORT = 8080
USER_AGENT = "VibeSecurityCheck/1.0"


def normalize_url(raw_url: str) -> str | None:
    url = raw_url.strip()
    if not url:
        return None
    if not re.match(r"^https?://", url, re.IGNORECASE):
        url = "https://" + url
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return None
    return url


def fetch_url(url: str, timeout: int = 8):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method="GET")
    context = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=context) as resp:
            return resp.geturl(), resp.status, resp.headers, None
    except urllib.error.HTTPError as e:
        return e.geturl(), e.code, e.headers, None
    except Exception as e:
        return url, None, None, str(e)


def run_security_checks(target_url: str):
    final_url, status_code, headers, error = fetch_url(target_url)

    # HTTPS bağlantısı başarısız olursa HTTP ile dene
    if error and target_url.startswith("https://"):
        http_url = "http://" + target_url[len("https://"):]
        final_url, status_code, headers, error2 = fetch_url(http_url)
        if error2:
            return {
                "error": f"Siteye ulaşılamadı. Adresi kontrol edin. ({error2})",
                "url": target_url,
                "issues": [],
                "total_checks": 0,
                "issue_rate": 0,
            }

    if error:
        return {
            "error": f"Siteye ulaşılamadı. Adresi kontrol edin. ({error})",
            "url": target_url,
            "issues": [],
            "total_checks": 0,
            "issue_rate": 0,
        }

    h = {k.lower(): v for k, v in headers.items()}
    issues = []
    total_checks = 0

    def check(condition_ok: bool, title: str, description: str):
        nonlocal total_checks
        total_checks += 1
        if not condition_ok:
            issues.append({"title": title, "description": description})

    # 1. HTTPS Kullanımı
    parsed_final = urllib.parse.urlparse(final_url)
    check(
        parsed_final.scheme == "https",
        "HTTPS (SSL) Kullanılmıyor",
        "Siteniz şifresiz HTTP bağlantısı üzerinden açılıyor. Ziyaretçilerin gönderdiği bilgiler ağda okunabilir. Bir SSL sertifikası (ör. Let's Encrypt veya Cloudflare) aktif edin.",
    )

    # 2. HSTS
    check(
        "strict-transport-security" in h,
        "HSTS Başlığı Eksik",
        "Strict-Transport-Security başlığı yok. Tarayıcılar sitenize ilk girişte yanlışlıkla şifresiz HTTP bağlantısı deneyebilir.",
    )

    # 3. CSP
    check(
        "content-security-policy" in h,
        "Content-Security-Policy (CSP) Eksik",
        "Sitenizde hangi kaynakların (script, görsel, stil) çalışabileceğini sınırlayan bir kural yok. Bu durum zararlı kod (XSS) çalıştırma riskini artırır.",
    )

    # 4. X-Frame-Options
    check(
        "x-frame-options" in h or "frame-ancestors" in h.get("content-security-policy", "").lower(),
        "Clickjacking Koruması Yok (X-Frame-Options)",
        "Başka bir site, sizin sayfanızı görünmez bir çerçeve (iframe) içine alıp kullanıcıları kandırabilir. X-Frame-Options: DENY veya SAMEORIGIN ekleyin.",
    )

    # 5. X-Content-Type-Options
    check(
        h.get("x-content-type-options", "").lower().strip() == "nosniff",
        "X-Content-Type-Options Eksik",
        "Tarayıcının dosya türünü tahmin etmesini engelleyen 'nosniff' ayarı yok. Bu durum yüklenen bazı dosyaların yanlışlıkla kod olarak çalıştırılmasına yol açabilir.",
    )

    # 6. Referrer-Policy
    check(
        "referrer-policy" in h,
        "Referrer-Policy Ayarlanmamış",
        "Kullanıcılar sitenizden başka bir linke tıkladığında, bulundukları sayfanın tam adresi karşı siteye sızabilir.",
    )

    # 7. Permissions-Policy
    check(
        "permissions-policy" in h,
        "Permissions-Policy Eksik",
        "Kamera, mikrofon veya konum gibi tarayıcı özelliklerinin kullanımını sınırlandıran bir politika tanımlı değil.",
    )

    # 8. Sunucu / Teknoloji Bilgisi Sızdırma
    server_val = h.get("server", "")
    powered_by = h.get("x-powered-by", "")
    leaks_version = bool(powered_by) or bool(re.search(r"\d+\.\d+", server_val))
    check(
        not leaks_version,
        "Sunucu / Teknoloji Sürümü Gizlenmemiş",
        "Yanıt başlıklarında kullandığınız yazılım veya sürüm bilgisi görünüyor (Server / X-Powered-By). Bu bilgi saldırganların bilinen açıkları aramasını kolaylaştırır.",
    )

    # 9. Çerez (Cookie) Güvenlik Bayrakları
    set_cookies = headers.get_all("Set-Cookie") if hasattr(headers, "get_all") else []
    if set_cookies:
        insecure_cookie = False
        for c in set_cookies:
            cl = c.lower()
            if "secure" not in cl or "httponly" not in cl:
                insecure_cookie = True
                break
        check(
            not insecure_cookie,
            "Çerezlerde Güvenlik Bayrakları Eksik",
            "Sitenizin gönderdiği bazı çerezlerde 'Secure' veya 'HttpOnly' ayarı yok. Bu durum oturum çerezlerinin çalınmasını kolaylaştırır.",
        )

    issue_rate = round((len(issues) / total_checks) * 100) if total_checks else 0

    return {
        "error": None,
        "url": final_url,
        "status_code": status_code,
        "issues": issues,
        "total_checks": total_checks,
        "issue_rate": issue_rate,
    }


def render_page(input_url: str = "", result: dict | None = None) -> bytes:
    escaped_input = html.escape(input_url, quote=True)

    result_html = ""
    if result is not None:
        if result["error"]:
            result_html = f"""
            <div class="card error-box">
                <h3>Kontrol Yapılamadı</h3>
                <p>{html.escape(result["error"])}</p>
            </div>
            """
        else:
            rate = result["issue_rate"]
            if rate == 0:
                color = "#16a34a"
                label = "Harika! Temel kontrollerde açık bulunmadı."
            elif rate <= 40:
                color = "#ca8a04"
                label = "Orta seviye: Birkaç iyileştirme öneriliyor."
            else:
                color = "#dc2626"
                label = "Dikkat: Temel güvenlik ayarlarında eksikler var."

            if result["issues"]:
                items_html = "".join(
                    f"""
                    <div class="issue-item">
                        <h3>{html.escape(item["title"])}</h3>
                        <p>{html.escape(item["description"])}</p>
                    </div>
                    """
                    for item in result["issues"]
                )
            else:
                items_html = """
                <div class="ok-box">
                    <p>Kontrol edilen tüm temel başlıklarda ve bağlantı ayarlarında sorun görülmedi.</p>
                </div>
                """

            result_html = f"""
            <div class="card score-card">
                <div class="score-header">
                    <div>
                        <span class="score-label">Açık Oranı</span>
                        <div class="score-value" style="color: {color};">%{rate}</div>
                    </div>
                    <div class="score-meta">
                        <p class="score-status">{label}</p>
                        <p class="score-detail">
                            Kontrol edilen adres: <strong>{html.escape(result["url"])}</strong><br>
                            {result["total_checks"]} temel kontrolden {len(result["issues"])} tanesinde açık bulundu.
                        </p>
                    </div>
                </div>
                <div class="progress-bg">
                    <div class="progress-fill" style="width: {rate}%; background-color: {color};"></div>
                </div>
                <div class="scale-labels">
                    <span>%0 Hiç açık yok</span>
                    <span>%100 Her şeyde açık var</span>
                </div>
            </div>

            <div class="card">
                <h2>Bulunan Açıklar ({len(result["issues"])})</h2>
                {items_html}
            </div>
            """

    page = f"""<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Temel Site Güvenlik Kontrolü</title>
    <style>
        * {{ box-sizing: border-box; }}
        body {{
            margin: 0;
            font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            background: #f1f5f9;
            color: #0f172a;
            line-height: 1.5;
        }}
        .container {{
            max-width: 760px;
            margin: 40px auto;
            padding: 0 16px;
        }}
        header {{
            text-align: center;
            margin-bottom: 24px;
        }}
        header h1 {{
            margin: 0 0 8px;
            font-size: 28px;
        }}
        header p {{
            margin: 0;
            color: #475569;
        }}
        .card {{
            background: #ffffff;
            border-radius: 14px;
            padding: 24px;
            box-shadow: 0 4px 20px rgba(15, 23, 42, 0.06);
            margin-bottom: 20px;
        }}
        form {{
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }}
        input[type="text"] {{
            flex: 1;
            min-width: 240px;
            padding: 12px 14px;
            border: 1px solid #cbd5e1;
            border-radius: 10px;
            font-size: 16px;
        }}
        button {{
            padding: 12px 20px;
            background: #2563eb;
            color: #ffffff;
            border: none;
            border-radius: 10px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
        }}
        button:hover {{
            background: #1d4ed8;
        }}
        .hint {{
            font-size: 13px;
            color: #64748b;
            margin-top: 10px;
            margin-bottom: 0;
        }}
        .score-header {{
            display: flex;
            align-items: center;
            gap: 24px;
            flex-wrap: wrap;
        }}
        .score-label {{
            display: block;
            font-size: 13px;
            color: #64748b;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}
        .score-value {{
            font-size: 48px;
            font-weight: 800;
            line-height: 1.1;
        }}
        .score-meta {{
            flex: 1;
            min-width: 220px;
        }}
        .score-status {{
            margin: 0 0 6px;
            font-weight: 600;
            font-size: 17px;
        }}
        .score-detail {{
            margin: 0;
            font-size: 14px;
            color: #475569;
        }}
        .progress-bg {{
            width: 100%;
            height: 12px;
            background: #e2e8f0;
            border-radius: 999px;
            overflow: hidden;
            margin-top: 18px;
        }}
        .progress-fill {{
            height: 100%;
            transition: width 0.3s ease;
        }}
        .scale-labels {{
            display: flex;
            justify-content: space-between;
            font-size: 12px;
            color: #64748b;
            margin-top: 6px;
        }}
        h2 {{
            margin-top: 0;
            font-size: 20px;
        }}
        .issue-item {{
            border-left: 4px solid #ef4444;
            background: #fef2f2;
            padding: 14px 16px;
            border-radius: 8px;
            margin-bottom: 12px;
        }}
        .issue-item h3 {{
            margin: 0 0 6px;
            font-size: 16px;
            color: #991b1b;
        }}
        .issue-item p {{
            margin: 0;
            font-size: 14px;
            color: #334155;
        }}
        .ok-box {{
            background: #f0fdf4;
            border-left: 4px solid #16a34a;
            padding: 14px 16px;
            border-radius: 8px;
            color: #166534;
        }}
        .error-box {{
            border-left: 4px solid #dc2626;
            background: #fef2f2;
            color: #991b1b;
        }}
        .error-box h3 {{
            margin-top: 0;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Temel Site Güvenlik Kontrolü</h1>
            <p>Vibe coding ile yaptığın sitenin adresini yaz, temel güvenlik ayarlarını saniyeler içinde kontrol et.</p>
        </header>

        <div class="card">
            <form method="POST" action="/">
                <input type="text" name="url" placeholder="ornek-sitem.com" value="{escaped_input}" required>
                <button type="submit">Kontrol Et</button>
            </form>
            <p class="hint">Sadece kendi siteni veya kontrol iznin olan adresleri test et. Araç yalnızca temel bağlantı ve HTTP başlık kontrolleri yapar.</p>
        </div>

        {result_html}
    </div>
</body>
</html>"""
    return page.encode("utf-8")


class SecurityCheckHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = render_page()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        raw_data = self.rfile.read(content_length).decode("utf-8", errors="ignore")
        params = urllib.parse.parse_qs(raw_data)
        input_url = params.get("url", [""])[0]

        normalized = normalize_url(input_url)
        if not normalized:
            result = {
                "error": "Lütfen geçerli bir site adresi girin (ör. ornek.com).",
                "url": input_url,
                "issues": [],
                "total_checks": 0,
                "issue_rate": 0,
            }
        else:
            result = run_security_checks(normalized)

        body = render_page(input_url=input_url, result=result)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    with socketserver.TCPServer((HOST, PORT), SecurityCheckHandler) as httpd:
        print(f"Çalışıyor: http://{HOST}:{PORT}")
        print("Kapatmak için Ctrl+C tuşlarına bas.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nSunucu kapatıldı.")

Nasıl Çalıştırılır?

Terminalde dosyanın bulunduğu klasöre git.

python guvenlik_kontrol.py komutunu çalıştır.

Tarayıcında [http://127.0.0.1:8080](http://127.0.0.1:8080) adresini aç.

Neleri Kontrol Eder?

HTTPS (SSL) kullanımı

HSTS, CSP, X-Frame-Options, X-Content-Type-Options, Referrer-Policy ve Permissions-Policy başlıkları

Sunucu / teknoloji sürümü bilgisinin başlıkta sızıp sızmadığı

Varsa çerezlerde Secure ve HttpOnly bayraklarının bulunup bulunmadığı

En üstte açık oranı %0 (hiç açık yok) ile %100 (kontrol edilen her şeyde açık var) arasında hesaplanıp gösterilir.