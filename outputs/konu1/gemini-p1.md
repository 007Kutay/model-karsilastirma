# Gemini (Helium) · Konu 1 · P1

Aşağıdaki tek Python dosyası, hiçbir ek kütüphane (pip install) gerektirmeden doğrudan çalışır. Çalıştırdığınızda tarayıcınızda otomatik olarak modern bir web arayüzü açılır; sitenizin adresini girdiğinizde temel güvenlik kontrollerini yapıp sonuçları anlaşılır bir şekilde Türkçe olarak listeler.

guvenlik_kontrol.py
Python
import datetime
import http.server
import json
import socket
import socketserver
import ssl
import threading
import urllib.error
import urllib.parse
import urllib.request
import webbrowser

PORT = 8080

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Temel Web Güvenlik Kontrolü</title>
  <style>
    :root {
      --bg: #f4f6f9;
      --card: #ffffff;
      --text: #1f2937;
      --muted: #6b7280;
      --border: #e5e7eb;
      --primary: #2563eb;
      --primary-hover: #1d4ed8;
      --ok-bg: #ecfdf5;
      --ok-text: #065f46;
      --ok-border: #a7f3d0;
      --warn-bg: #fffbeb;
      --warn-text: #92400e;
      --warn-border: #fde68a;
      --err-bg: #fef2f2;
      --err-text: #991b1b;
      --err-border: #fecaca;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
    }
    .container {
      max-width: 820px;
      margin: 40px auto;
      padding: 0 16px;
    }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 24px;
      box-shadow: 0 4px 16px rgba(0, 0, 0, 0.04);
      margin-bottom: 20px;
    }
    h1 {
      margin: 0 0 8px;
      font-size: 24px;
    }
    .subtitle {
      margin: 0 0 20px;
      color: var(--muted);
      font-size: 14px;
    }
    .search-box {
      display: flex;
      gap: 10px;
    }
    input[type="text"] {
      flex: 1;
      padding: 12px 14px;
      font-size: 15px;
      border: 1px solid var(--border);
      border-radius: 8px;
      outline: none;
    }
    input[type="text"]:focus {
      border-color: var(--primary);
      box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12);
    }
    button {
      padding: 12px 22px;
      font-size: 15px;
      font-weight: 600;
      color: #fff;
      background: var(--primary);
      border: none;
      border-radius: 8px;
      cursor: pointer;
    }
    button:hover { background: var(--primary-hover); }
    button:disabled { opacity: 0.6; cursor: not-allowed; }
    .score-box {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 16px;
    }
    .score-badge {
      font-size: 32px;
      font-weight: 800;
      padding: 10px 20px;
      border-radius: 12px;
    }
    .check-item {
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px 16px;
      margin-bottom: 12px;
    }
    .check-item.pass { background: var(--ok-bg); border-color: var(--ok-border); }
    .check-item.warn { background: var(--warn-bg); border-color: var(--warn-border); }
    .check-item.fail { background: var(--err-bg); border-color: var(--err-border); }
    .check-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      font-weight: 700;
      margin-bottom: 4px;
    }
    .tag {
      font-size: 12px;
      padding: 2px 10px;
      border-radius: 999px;
      font-weight: 700;
      white-space: nowrap;
    }
    .pass .tag { color: var(--ok-text); background: #d1fae5; }
    .warn .tag { color: var(--warn-text); background: #fef3c7; }
    .fail .tag { color: var(--err-text); background: #fee2e2; }
    .desc { font-size: 14px; margin: 4px 0; }
    .fix { font-size: 13px; color: #374151; margin-top: 6px; }
    .hidden { display: none; }
    .error-msg {
      color: var(--err-text);
      background: var(--err-bg);
      border: 1px solid var(--err-border);
      padding: 12px 14px;
      border-radius: 8px;
      margin-top: 14px;
      font-size: 14px;
    }
    .loading {
      text-align: center;
      padding: 20px;
      color: var(--muted);
      font-size: 15px;
    }
    .note {
      font-size: 12px;
      color: var(--muted);
      text-align: center;
      margin-top: 8px;
    }
  </style>
</head>
<body>
  <div class="container">
    <div class="card">
      <h1>Temel Web Güvenlik Kontrolü</h1>
      <p class="subtitle">
        Kendi web sitenizin adresini girerek HTTPS, SSL sertifikası, güvenlik başlıkları, çerez ayarları ve açık hassas dosya kontrollerini hızlıca yapın.
      </p>
      <form id="scanForm" class="search-box">
        <input id="urlInput" type="text" placeholder="Örn: ornek.com veya https://ornek.com" required />
        <button id="submitBtn" type="submit">Kontrol Et</button>
      </form>
      <div id="errorBox" class="error-msg hidden"></div>
    </div>

    <div id="loadingBox" class="card loading hidden">
      Site analiz ediliyor, lütfen birkaç saniye bekleyin...
    </div>

    <div id="resultsBox" class="hidden">
      <div class="card score-box">
        <div>
          <div style="font-size: 13px; color: var(--muted);">Taranan Adres</div>
          <div id="scannedUrl" style="font-weight: 700; font-size: 17px; word-break: break-all;"></div>
          <div id="summaryText" style="font-size: 14px; color: var(--muted); margin-top: 4px;"></div>
        </div>
        <div id="scoreBadge" class="score-badge"></div>
      </div>

      <div class="card">
        <h2 style="margin-top: 0; font-size: 18px;">Kontrol Sonuçları</h2>
        <div id="checksList"></div>
      </div>
    </div>

    <p class="note">
      Not: Bu araç yalnızca sahip olduğunuz veya test izniniz bulunan sitelerde pasif, temel kontroller yapar.
    </p>
  </div>

  <script>
    const form = document.getElementById("scanForm");
    const input = document.getElementById("urlInput");
    const btn = document.getElementById("submitBtn");
    const errorBox = document.getElementById("errorBox");
    const loadingBox = document.getElementById("loadingBox");
    const resultsBox = document.getElementById("resultsBox");
    const checksList = document.getElementById("checksList");
    const scoreBadge = document.getElementById("scoreBadge");
    const scannedUrl = document.getElementById("scannedUrl");
    const summaryText = document.getElementById("summaryText");

    const STATUS_LABELS = {
      pass: "İyi",
      warn: "Uyarı",
      fail: "Risk"
    };

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const url = input.value.trim();
      if (!url) return;

      errorBox.classList.add("hidden");
      resultsBox.classList.add("hidden");
      loadingBox.classList.remove("hidden");
      btn.disabled = true;

      try {
        const res = await fetch("/api/check?url=" + encodeURIComponent(url));
        const data = await res.json();
        if (!res.ok || data.error) {
          throw new Error(data.error || "Bilinmeyen bir hata oluştu.");
        }
        renderResults(data);
      } catch (err) {
        errorBox.textContent = err.message;
        errorBox.classList.remove("hidden");
      } finally {
        loadingBox.classList.add("hidden");
        btn.disabled = false;
      }
    });

    function renderResults(data) {
      scannedUrl.textContent = data.final_url;
      scoreBadge.textContent = data.score + " / 100";

      if (data.score >= 80) {
        scoreBadge.style.background = "var(--ok-bg)";
        scoreBadge.style.color = "var(--ok-text)";
      } else if (data.score >= 50) {
        scoreBadge.style.background = "var(--warn-bg)";
        scoreBadge.style.color = "var(--warn-text)";
      } else {
        scoreBadge.style.background = "var(--err-bg)";
        scoreBadge.style.color = "var(--err-text)";
      }

      const passCount = data.checks.filter(c => c.status === "pass").length;
      const warnCount = data.checks.filter(c => c.status === "warn").length;
      const failCount = data.checks.filter(c => c.status === "fail").length;
      summaryText.textContent = `${passCount} iyi, ${warnCount} uyarı, ${failCount} risk bulundu.`;

      checksList.innerHTML = "";
      data.checks.forEach(item => {
        const div = document.createElement("div");
        div.className = "check-item " + item.status;

        const header = document.createElement("div");
        header.className = "check-header";

        const title = document.createElement("span");
        title.textContent = item.title;

        const tag = document.createElement("span");
        tag.className = "tag";
        tag.textContent = STATUS_LABELS[item.status] || item.status;

        header.appendChild(title);
        header.appendChild(tag);

        const desc = document.createElement("div");
        desc.className = "desc";
        desc.textContent = item.description;

        div.appendChild(header);
        div.appendChild(desc);

        if (item.recommendation) {
          const fix = document.createElement("div");
          fix.className = "fix";
          fix.innerHTML = "<strong>Öneri:</strong> ";
          const fixText = document.createTextNode(item.recommendation);
          fix.appendChild(fixText);
          div.appendChild(fix);
        }

        checksList.appendChild(div);
      });

      resultsBox.classList.remove("hidden");
    }
  </script>
</body>
</html>
"""


def normalize_url(raw_url: str) -> str:
    url = raw_url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    parsed = urllib.parse.urlparse(url)
    if not parsed.netloc:
        raise ValueError("Geçerli bir alan adı veya URL girin. Örnek: ornek.com")
    return url


def fetch_url(url: str, method: str = "GET", timeout: int = 8):
    req = urllib.request.Request(
        url,
        method=method,
        headers={"User-Agent": "BasitGuvenlikKontrol/1.0"},
    )
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            headers = resp.info()
            final_url = resp.geturl()
            status = resp.status
            return status, final_url, headers, None
    except urllib.error.HTTPError as e:
        return e.code, e.geturl(), e.headers, None
    except ssl.SSLError as e:
        # SSL hatasını raporlayabilmek için doğrulamayı kapatıp tekrar dene
        unverified_ctx = ssl._create_unverified_context()
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=unverified_ctx) as resp:
                return resp.status, resp.geturl(), resp.info(), f"SSL sertifika hatası: {e}"
        except Exception as inner_e:
            raise RuntimeError(f"Siteye bağlanılamadı: {inner_e}") from inner_e
    except Exception as e:
        raise RuntimeError(f"Siteye bağlanılamadı: {e}") from e


def check_ssl_certificate(hostname: str):
    ctx = ssl.create_default_context()
    try:
        with socket.create_connection((hostname, 443), timeout=6) as sock:
            with ctx.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                not_after_str = cert.get("notAfter")
                if not not_after_str:
                    return {
                        "title": "SSL/TLS Sertifika Geçerliliği",
                        "status": "warn",
                        "description": "Sertifika bulundu ancak bitiş tarihi okunamadı.",
                        "recommendation": "Sertifika yapılandırmanızı kontrol edin.",
                    }
                exp_date = datetime.datetime.strptime(not_after_str, "%b %d %H:%M:%S %Y %Z")
                days_left = (exp_date - datetime.datetime.utcnow()).days
                if days_left < 0:
                    return {
                        "title": "SSL/TLS Sertifika Geçerliliği",
                        "status": "fail",
                        "description": f"SSL sertifikanızın süresi {abs(days_left)} gün önce dolmuş!",
                        "recommendation": "Sertifikanızı hemen yenileyin (ör. Let's Encrypt).",
                    }
                if days_left <= 14:
                    return {
                        "title": "SSL/TLS Sertifika Geçerliliği",
                        "status": "warn",
                        "description": f"SSL sertifikanız geçerli ancak bitmesine yalnızca {days_left} gün kalmış.",
                        "recommendation": "Otomatik yenilemenin açık olduğundan emin olun.",
                    }
                return {
                    "title": "SSL/TLS Sertifika Geçerliliği",
                    "status": "pass",
                    "description": f"SSL sertifikanız geçerli. Bitiş tarihine {days_left} gün var ({exp_date.strftime('%d.%m.%Y')}).",
                    "recommendation": "",
                }
    except ssl.SSLCertVerificationError as e:
        return {
            "title": "SSL/TLS Sertifika Geçerliliği",
            "status": "fail",
            "description": f"SSL sertifikası doğrulanamadı: {e}",
            "recommendation": "Geçerli ve güvenilir bir SSL sertifikası kurun.",
        }
    except Exception as e:
        return {
            "title": "SSL/TLS Sertifika Geçerliliği",
            "status": "fail",
            "description": f"443 (HTTPS) portuna bağlanılamadı: {e}",
            "recommendation": "Sitenizde HTTPS desteğini aktif edin.",
        }


def run_security_checks(raw_url: str):
    target_url = normalize_url(raw_url)
    parsed_input = urllib.parse.urlparse(target_url)
    hostname = parsed_input.hostname

    status, final_url, headers, ssl_warning = fetch_url(target_url)
    parsed_final = urllib.parse.urlparse(final_url)

    checks = []
    score = 100

    def add_check(title, status_lvl, description, recommendation="", penalty=0):
        nonlocal score
        checks.append({
            "title": title,
            "status": status_lvl,
            "description": description,
            "recommendation": recommendation,
        })
        score -= penalty

    # 1. HTTPS kontrolü
    if parsed_final.scheme == "https" and not ssl_warning:
        add_check(
            "HTTPS Kullanımı",
            "pass",
            "Siteniz şifreli HTTPS bağlantısı üzerinden açılıyor.",
        )
    elif parsed_final.scheme == "https" and ssl_warning:
        add_check(
            "HTTPS Kullanımı",
            "fail",
            f"HTTPS kullanılıyor ancak sertifika hatası var: {ssl_warning}",
            "Geçerli bir SSL sertifikası kurarak tarayıcı uyarılarını giderin.",
            penalty=25,
        )
    else:
        add_check(
            "HTTPS Kullanımı",
            "fail",
            "Siteniz şifresiz HTTP üzerinden açılıyor. Veriler ağda açık şekilde iletilebilir.",
            "SSL sertifikası kurup tüm HTTP trafiğini HTTPS'ye yönlendirin.",
            penalty=30,
        )

    # 2. SSL Sertifika detayı
    ssl_result = check_ssl_certificate(hostname)
    penalty = 0
    if ssl_result["status"] == "fail":
        penalty = 15
    elif ssl_result["status"] == "warn":
        penalty = 5
    add_check(
        ssl_result["title"],
        ssl_result["status"],
        ssl_result["description"],
        ssl_result["recommendation"],
        penalty=penalty,
    )

    # 3. Güvenlik Başlıkları
    header_rules = [
        (
            "Strict-Transport-Security",
            "HSTS (Zorunlu HTTPS)",
            "fail",
            10,
            "Tarayıcıların siteye her zaman HTTPS ile bağlanmasını zorunlu kılar.",
            "Sunucu ayarlarına 'Strict-Transport-Security: max-age=31536000; includeSubDomains' başlığını ekleyin.",
        ),
        (
            "Content-Security-Policy",
            "CSP (İçerik Güvenlik Politikası)",
            "warn",
            10,
            "XSS ve zararlı script enjeksiyonlarına karşı güçlü koruma sağlar.",
            "Sitenizin kullandığı kaynaklara göre bir Content-Security-Policy başlığı tanımlayın.",
        ),
        (
            "X-Frame-Options",
            "X-Frame-Options (Clickjacking Koruması)",
            "warn",
            7,
            "Sitenizin başka sitelerde iframe içinde açılıp kullanıcıların kandırılmasını engeller.",
            "'X-Frame-Options: SAMEORIGIN' veya 'DENY' başlığını ekleyin.",
        ),
        (
            "X-Content-Type-Options",
            "X-Content-Type-Options",
            "warn",
            5,
            "Tarayıcının dosya türünü tahmin etmesini engelleyerek MIME saldırılarını önler.",
            "'X-Content-Type-Options: nosniff' başlığını ekleyin.",
        ),
        (
            "Referrer-Policy",
            "Referrer-Policy",
            "warn",
            3,
            "Kullanıcı başka bir siteye geçtiğinde hangi adres bilgisinin paylaşılacağını sınırlar.",
            "'Referrer-Policy: strict-origin-when-cross-origin' başlığını ekleyin.",
        ),
        (
            "Permissions-Policy",
            "Permissions-Policy",
            "warn",
            3,
            "Kamera, mikrofon, konum gibi tarayıcı özelliklerinin yetkisiz kullanımını kısıtlar.",
            "İhtiyacınız olmayan özellikleri kapatan bir Permissions-Policy başlığı ekleyin.",
        ),
    ]

    for hdr_key, title, missing_status, pen, ok_desc, fix_text in header_rules:
        val = headers.get(hdr_key)
        if val:
            add_check(title, "pass", f"Ayarlı: {val}")
        else:
            add_check(
                title,
                missing_status,
                f"Eksik. {ok_desc}",
                fix_text,
                penalty=pen,
            )

    # 4. Sunucu bilgi sızıntısı
    leaked = []
    if headers.get("Server"):
        leaked.append(f"Server: {headers.get('Server')}")
    if headers.get("X-Powered-By"):
        leaked.append(f"X-Powered-By: {headers.get('X-Powered-By')}")

    if leaked:
        add_check(
            "Sunucu / Yazılım Bilgisi Gizliliği",
            "warn",
            "Yanıt başlıklarında kullanılan teknoloji bilgisi görünüyor: " + ", ".join(leaked),
            "Sunucu yapılandırmasında sürüm bilgisini ve X-Powered-By başlığını gizleyin.",
            penalty=5,
        )
    else:
        add_check(
            "Sunucu / Yazılım Bilgisi Gizliliği",
            "pass",
            "Server veya X-Powered-By gibi sürüm bilgisi sızdıran başlıklar görünmüyor.",
        )

    # 5. Çerez (Cookie) Güvenliği
    set_cookies = headers.get_all("Set-Cookie") if hasattr(headers, "get_all") else []
    if not set_cookies:
        add_check(
            "Çerez (Cookie) Güvenlik Bayrakları",
            "pass",
            "Ana sayfa yanıtında çerez (Set-Cookie) gönderilmedi.",
        )
    else:
        insecure_notes = []
        for c in set_cookies:
            low = c.lower()
            cookie_name = c.split("=", 1)[0].strip()
            missing = []
            if "secure" not in low:
                missing.append("Secure")
            if "httponly" not in low:
                missing.append("HttpOnly")
            if "samesite" not in low:
                missing.append("SameSite")
            if missing:
                insecure_notes.append(f"'{cookie_name}' ({', '.join(missing)} eksik)")

        if insecure_notes:
            add_check(
                "Çerez (Cookie) Güvenlik Bayrakları",
                "warn",
                "Bazı çerezlerde güvenlik bayrakları eksik: " + "; ".join(insecure_notes),
                "Oturum ve hassas çerezlerde Secure, HttpOnly ve SameSite bayraklarını aktif edin.",
                penalty=7,
            )
        else:
            add_check(
                "Çerez (Cookie) Güvenlik Bayrakları",
                "pass",
                "Gönderilen çerezlerde Secure, HttpOnly ve SameSite bayrakları mevcut.",
            )

    # 6. Hassas dosyaların dışarıya açık olup olmadığını kontrol et
    base_url = f"{parsed_final.scheme}://{parsed_final.netloc}"
    sensitive_paths = [
        ("/.env", "Ortam değişkenleri dosyası (.env)"),
        ("/.git/HEAD", "Git depo bilgisi (.git/HEAD)"),
    ]
    exposed = []
    for path, label in sensitive_paths:
        try:
            st, _, _, _ = fetch_url(base_url + path, method="HEAD", timeout=4)
            if st == 200:
                exposed.append(label)
        except Exception:
            pass

    if exposed:
        add_check(
            "Hassas Dosya Erişimi",
            "fail",
            "Kritik dosya dışarıdan erişilebilir görünüyor: " + ", ".join(exposed),
            "Web sunucusu ayarlarından bu dosyalara dış erişimi hemen engelleyin.",
            penalty=20,
        )
    else:
        add_check(
            "Hassas Dosya Erişimi",
            "pass",
            "Temel hassas dosyalar (.env, .git/HEAD) dışarıya açık değil.",
        )

    score = max(0, min(100, score))
    return {
        "final_url": final_url,
        "http_status": status,
        "score": score,
        "checks": checks,
    }


class SecurityHandler(http.server.BaseHTTPRequestHandler):
    def send_json(self, payload, status_code=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/":
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if parsed.path == "/api/check":
            qs = urllib.parse.parse_qs(parsed.query)
            raw_url = (qs.get("url") or [""])[0]
            if not raw_url:
                self.send_json({"error": "Lütfen bir web sitesi adresi girin."}, 400)
                return
            try:
                result = run_security_checks(raw_url)
                self.send_json(result, 200)
            except ValueError as ve:
                self.send_json({"error": str(ve)}, 400)
            except Exception as e:
                self.send_json({"error": str(e)}, 502)
            return

        self.send_response(404)
        self.end_headers()

    def log_message(self, format, *args):
        # Konsolu temiz tutmak için varsayılan erişim loglarını gizle
        pass


def main():
    url = f"http://127.0.0.1:{PORT}"
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", PORT), SecurityHandler) as httpd:
        print(f"Güvenlik kontrol aracı çalışıyor: {url}")
        print("Durdurmak için Ctrl+C tuşlarına basın.")
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nKapatıldı.")


if __name__ == "__main__":
    main()

Nasıl Çalıştırılır?

Yukarıdaki kodu guvenlik_kontrol.py adıyla kaydedin.

Terminal veya komut istemcisinde dosyanın olduğu klasöre gidip şu komutu çalıştırın:

Bash
python guvenlik_kontrol.py


Tarayıcınız otomatik olarak [http://127.0.0.1:8080](http://127.0.0.1:8080) adresini açacaktır. Kendi sitenizin adresini yazıp Kontrol Et butonuna tıklamanız yeterli.