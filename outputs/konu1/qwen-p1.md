# Qwen3.7-Plus · Konu 1 · P1

# Web Sitesi Güvenlik Tarayıcı

Aşağıda tek dosyalık bir Python uygulaması bulacaksın. Flask ve requests kütüphanelerine ihtiyaç var. Önce onları kur:

```bash
pip install flask requests
```

Sonra aşağıdaki kodu `guvenlik_tarayici.py` olarak kaydet ve çalıştır:

```bash
python guvenlik_tarayici.py
```

Tarayıcında `http://localhost:5000` açılacak. İstediğin sitenin adresini yazıp "Güvenliği Tara" butonuna bas.

```python
"""
Tek Dosyalık Web Güvenlik Tarayıcı
Kullanım: python guvenlik_tarayici.py
Tarayıcıda: http://localhost:5000
"""

import socket
import ssl
import time
from urllib.parse import urlparse
import requests
from flask import Flask, request, render_template_string, jsonify

app = Flask(__name__)

# ---------- GÜVENLİK KONTROL FONKSİYONLARI ----------

def https_kontrol(url):
    """Site HTTPS kullanıyor mu?"""
    parsed = urlparse(url)
    if parsed.scheme == "https":
        return {"durum": "basarili", "baslik": "HTTPS Kullanımı",
                "aciklama": "Site güvenli bağlantı (HTTPS) kullanıyor.",
                "oneri": "Her şey yolunda."}
    else:
        return {"durum": "hata", "baslik": "HTTPS Kullanımı",
                "aciklama": "Site HTTPS kullanmıyor. Veriler şifresiz iletiliyor.",
                "oneri": "SSL sertifikası al ve HTTPS'e geç (Let's Encrypt ücretsiz)."}


def ssl_sertifika_kontrol(domain):
    """SSL sertifikasının geçerliliğini kontrol et."""
    try:
        ctx = ssl.create_default_context()
        with ctx.wrap_socket(socket.socket(), server_hostname=domain) as s:
            s.settimeout(5)
            s.connect((domain, 443))
            cert = s.getpeercert()
            not_after = cert.get("notAfter", "")  # örn: 'Jan  1 12:00:00 2026 GMT'
            issuer = dict(x[0] for x in cert.get("issuer", []))
            issuer_name = issuer.get("organizationName", "Bilinmiyor")
            return {"durum": "basarili", "baslik": "SSL Sertifikası",
                    "aciklama": f"Geçerli sertifika. Sağlayıcı: {issuer_name}. Bitiş: {not_after}",
                    "oneri": "Sertifika geçerli. Süresinin dolmasına dikkat et."}
    except ssl.CertificateError as e:
        return {"durum": "hata", "baslik": "SSL Sertifikası",
                "aciklama": f"Sertifika doğrulanamadı: {e}",
                "oneri": "Sertifikanı gözden geçir, yanlış domain için alınmış olabilir."}
    except socket.timeout:
        return {"durum": "hata", "baslik": "SSL Sertifikası",
                "aciklama": "SSL bağlantısı zaman aşımına uğradı.",
                "oneri": "Sunucunun 443 portunun açık olduğundan emin ol."}
    except Exception as e:
        return {"durum": "hata", "baslik": "SSL Sertifikası",
                "aciklama": f"Sertifika kontrol edilemedi: {e}",
                "oneri": "HTTPS düzgün yapılandırılmış mı kontrol et."}


def guvenlik_basliklari_kontrol(url):
    """HTTP güvenlik başlıklarını kontrol et."""
    sonuclar = []
    try:
        r = requests.get(url, timeout=10, allow_redirects=True)
        headers = r.headers

        # HSTS
        if "strict-transport-security" in headers:
            sonuclar.append({"durum": "basarili", "baslik": "HSTS Başlığı",
                             "aciklama": "HTTP Strict Transport Security aktif.",
                             "oneri": "max-age değerinin en az 31536000 (1 yıl) olduğundan emin ol."})
        else:
            sonuclar.append({"durum": "hata", "baslik": "HSTS Başlığı",
                             "aciklama": "HSTS başlığı yok. Tarayıcılar HTTPS zorlamıyor.",
                             "oneri": "Strict-Transport-Security: max-age=31536000; includeSubDomains ekle."})

        # X-Frame-Options
        if "x-frame-options" in headers:
            sonuclar.append({"durum": "basarili", "baslik": "X-Frame-Options",
                             "aciklama": "Clickjacking koruması aktif.",
                             "oneri": "Değerin 'DENY' veya 'SAMEORIGIN' olduğundan emin ol."})
        else:
            sonuclar.append({"durum": "uyari", "baslik": "X-Frame-Options",
                             "aciklama": "Clickjacking koruması yok.",
                             "oneri": "X-Frame-Options: SAMEORIGIN başlığını ekle."})

        # X-Content-Type-Options
        if headers.get("x-content-type-options", "").lower() == "nosniff":
            sonuclar.append({"durum": "basarili", "baslik": "X-Content-Type-Options",
                             "aciklama": "MIME tipi tahmini engellenmiş.",
                             "oneri": "Her şey yolunda."})
        else:
            sonuclar.append({"durum": "uyari", "baslik": "X-Content-Type-Options",
                             "aciklama": "nosniff başlığı yok.",
                             "oneri": "X-Content-Type-Options: nosniff ekle."})

        # Content-Security-Policy
        if "content-security-policy" in headers:
            sonuclar.append({"durum": "basarili", "baslik": "Content-Security-Policy",
                             "aciklama": "CSP başlığı tanımlı (XSS koruması).",
                             "oneri": "Politikanın yeterince sıkı olduğundan emin ol."})
        else:
            sonuclar.append({"durum": "hata", "baslik": "Content-Security-Policy",
                             "aciklama": "CSP başlığı yok. XSS saldırılarına açıklık var.",
                             "oneri": "Content-Security-Policy başlığını yapılandır."})

        # Referrer-Policy
        if "referrer-policy" in headers:
            sonuclar.append({"durum": "basarili", "baslik": "Referrer-Policy",
                             "aciklama": "Yönlendirme bilgisi kontrol altında.",
                             "oneri": "'strict-origin-when-cross-origin' önerilir."})
        else:
            sonuclar.append({"durum": "uyari", "baslik": "Referrer-Policy",
                             "aciklama": "Referrer-Policy başlığı yok.",
                             "oneri": "Referrer-Policy: strict-origin-when-cross-origin ekle."})

        # Permissions-Policy
        if "permissions-policy" in headers or "feature-policy" in headers:
            sonuclar.append({"durum": "basarili", "baslik": "Permissions-Policy",
                             "aciklama": "Tarayıcı özellikleri kısıtlanmış.",
                             "oneri": "Sadece ihtiyacın olan özelliklere izin ver."})
        else:
            sonuclar.append({"durum": "uyari", "baslik": "Permissions-Policy",
                             "aciklama": "Permissions-Policy başlığı yok.",
                             "oneri": "Kamera, mikrofon gibi özellikleri kısıtlayan başlık ekle."})

        # Server başlığı (bilgi sızıntısı)
        if "server" in headers:
            sonuclar.append({"durum": "uyari", "baslik": "Server Başlığı",
                             "aciklama": f"Sunucu bilgisi açıkta: {headers['server']}",
                             "oneri": "Server başlığını kaldır veya genel tut (sürüm gizle)."})
        else:
            sonuclar.append({"durum": "basarili", "baslik": "Server Başlığı",
                             "aciklama": "Sunucu bilgisi gizli.",
                             "oneri": "Her şey yolunda."})

    except requests.exceptions.RequestException as e:
        sonuclar.append({"durum": "hata", "baslik": "HTTP Erişimi",
                         "aciklama": f"Siteye ulaşılamadı: {e}",
                         "oneri": "Adresi ve internet bağlantını kontrol et."})
    return sonuclar


def port_taramasi(domain):
    """Temel portların açık olup olmadığını kontrol et."""
    portlar = {
        21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
        80: "HTTP", 443: "HTTPS", 3306: "MySQL",
        5432: "PostgreSQL", 6379: "Redis", 8080: "HTTP-Alternatif"
    }
    acik_portlar = []
    for port, isim in portlar.items():
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1.5)
            sonuc = s.connect_ex((domain, port))
            s.close()
            if sonuc == 0:
                acik_portlar.append(f"{port} ({isim})")
        except Exception:
            pass
    if acik_portlar:
        return {"durum": "uyari", "baslik": "Açık Portlar",
                "aciklama": f"Tespit edilen açık portlar: {', '.join(acik_portlar)}",
                "oneri": "Gereksiz portları güvenlik duvarı ile kapat. Veritabanı portları (3306, 5432, 6379) asla dışarıya açık olmamalı."}
    else:
        return {"durum": "basarili", "baslik": "Açık Portlar",
                "aciklama": "Temel taramada şüpheli açık port bulunamadı.",
                "oneri": "Düzenli olarak port taraması yap."}


def dosya_kontrol(url, dosya_adi):
    """robots.txt veya security.txt gibi dosyaları kontrol et."""
    try:
        r = requests.get(f"{url.rstrip('/')}/{dosya_adi}", timeout=5)
        if r.status_code == 200 and len(r.text.strip()) > 0:
            return {"durum": "basarili", "baslik": f"{dosya_adi} Dosyası",
                    "aciklama": f"{dosya_adi} dosyası mevcut.",
                    "oneri": "İçeriğin doğru yapılandırıldığından emin ol."}
        else:
            return {"durum": "uyari", "baslik": f"{dosya_adi} Dosyası",
                    "aciklama": f"{dosya_adi} dosyası bulunamadı.",
                    "oneri": f"{dosya_adi} dosyası oluştur."}
    except Exception:
        return {"durum": "uyari", "baslik": f"{dosya_adi} Dosyası",
                "aciklama": f"{dosya_adi} dosyasına erişilemedi.",
                "oneri": f"{dosya_adi} dosyasını sunucuna ekle."}


def cookie_guvenlik_kontrol(url):
    """Cookie'lerin güvenlik bayraklarını kontrol et."""
    try:
        r = requests.get(url, timeout=10)
        cookies = r.cookies
        if not cookies:
            return {"durum": "basarili", "baslik": "Cookie Güvenliği",
                    "aciklama": "Site cookie kullanmıyor.",
                    "oneri": "Cookie kullanmaya başlarsan Secure, HttpOnly, SameSite bayraklarını ekle."}
        sorunlu = []
        for c in cookies:
            eksik = []
            if not c.secure:
                eksik.append("Secure")
            if not c.has_nonstandard_attr("HttpOnly") and not c.has_nonstandard_attr("httponly"):
                eksik.append("HttpOnly")
            if eksik:
                sorunlu.append(f"{c.name} (eksik: {', '.join(eksik)})")
        if sorunlu:
            return {"durum": "uyari", "baslik": "Cookie Güvenliği",
                    "aciklama": f"Güvenlik bayrağı eksik cookie'ler: {', '.join(sorunlu[:3])}",
                    "oneri": "Tüm cookie'lere Secure; HttpOnly; SameSite=Lax bayraklarını ekle."}
        else:
            return {"durum": "basarili", "baslik": "Cookie Güvenliği",
                    "aciklama": "Cookie'lerin güvenlik bayrakları doğru ayarlanmış.",
                    "oneri": "Her şey yolunda."}
    except Exception as e:
        return {"durum": "hata", "baslik": "Cookie Güvenliği",
                "aciklama": f"Cookie kontrolü yapılamadı: {e}",
                "oneri": "Siteye erişilebildiğinden emin ol."}


def site_tara(url):
    """Tüm kontrolleri çalıştır ve sonuçları topla."""
    if not url.startswith("http"):
        url = "https://" + url
    parsed = urlparse(url)
    domain = parsed.netloc

    sonuclar = []
    sonuclar.append(https_kontrol(url))
    if parsed.scheme == "https":
        sonuclar.append(ssl_sertifika_kontrol(domain))
    sonuclar.extend(guvenlik_basliklari_kontrol(url))
    sonuclar.append(port_taramasi(domain))
    sonuclar.append(dosya_kontrol(url, "robots.txt"))
    sonuclar.append(dosya_kontrol(url, ".well-known/security.txt"))
    sonuclar.append(cookie_guvenlik_kontrol(url))

    # Özet istatistik
    basarili = sum(1 for s in sonuclar if s["durum"] == "basarili")
    uyari = sum(1 for s in sonuclar if s["durum"] == "uyari")
    hata = sum(1 for s in sonuclar if s["durum"] == "hata")
    ozet = {"toplam": len(sonuclar), "basarili": basarili, "uyari": uyari, "hata": hata}

    return sonuclar, ozet


# ---------- HTML ARAYÜZÜ ----------

HTML_SABLON = """
<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<title>Güvenlik Tarayıcı</title>
<style>
  * { box-sizing: border-box; }
  body {
    font-family: -apple-system, "Segoe UI", Roboto, sans-serif;
    background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
    margin: 0; padding: 20px; min-height: 100vh; color: #333;
  }
  .kapsayici {
    max-width: 900px; margin: 0 auto;
    background: #fff; border-radius: 16px;
    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
    overflow: hidden;
  }
  .baslik {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white; padding: 30px; text-align: center;
  }
  .baslik h1 { margin: 0 0 8px 0; font-size: 28px; }
  .baslik p { margin: 0; opacity: 0.9; }
  .form_alani { padding: 25px 30px; background: #f8f9fb; border-bottom: 1px solid #eee; }
  .form_grup { display: flex; gap: 10px; }
  input[type="text"] {
    flex: 1; padding: 14px 18px; font-size: 16px;
    border: 2px solid #ddd; border-radius: 8px;
    outline: none; transition: border 0.2s;
  }
  input[type="text"]:focus { border-color: #667eea; }
  button {
    padding: 14px 28px; font-size: 16px; font-weight: 600;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white; border: none; border-radius: 8px;
    cursor: pointer; transition: transform 0.1s;
  }
  button:hover { transform: translateY(-1px); }
  button:disabled { opacity: 0.6; cursor: not-allowed; }
  .sonuc_alani { padding: 25px 30px; }
  .ozet {
    display: grid; grid-template-columns: repeat(4, 1fr);
    gap: 12px; margin-bottom: 25px;
  }
  .ozet_kutu {
    padding: 18px; border-radius: 10px; text-align: center;
    color: white;
  }
  .ozet_kutu .sayi { font-size: 32px; font-weight: 700; }
  .ozet_kutu .etiket { font-size: 13px; opacity: 0.9; }
  .toplam { background: #4a5568; }
  .basarili_kutu { background: #48bb78; }
  .uyari_kutu { background: #ed8936; }
  .hata_kutu { background: #f56565; }
  .kart {
    border-radius: 10px; padding: 18px; margin-bottom: 12px;
    border-left: 5px solid; background: #fff;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
  }
  .kart.basarili { border-color: #48bb78; background: #f0fff4; }
  .kart.uyari { border-color: #ed8936; background: #fffaf0; }
  .kart.hata { border-color: #f56565; background: #fff5f5; }
  .kart_baslik {
    font-weight: 700; font-size: 17px; margin-bottom: 6px;
    display: flex; align-items: center; gap: 8px;
  }
  .ikon { font-size: 20px; }
  .kart_aciklama { margin: 6px 0; color: #555; }
  .kart_oneri {
    background: rgba(0,0,0,0.04); padding: 10px 12px;
    border-radius: 6px; margin-top: 8px; font-size: 14px;
  }
  .kart_oneri strong { color: #2d3748; }
  .yukleniyor {
    text-align: center; padding: 40px; color: #667eea;
    font-size: 18px;
  }
  .spinner {
    display: inline-block; width: 24px; height: 24px;
    border: 3px solid #e2e8f0; border-top-color: #667eea;
    border-radius: 50%; animation: spin 0.8s linear infinite;
    vertical-align: middle; margin-right: 10px;
  }
  @keyframes spin { to { transform: rotate(360deg); } }
  @media (max-width: 600px) {
    .ozet { grid-template-columns: repeat(2, 1fr); }
    .form_grup { flex-direction: column; }
  }
</style>
</head>
<body>
<div class="kapsayici">
  <div class="baslik">
    <h1>🛡️ Web Güvenlik Tarayıcı</h1>
    <p>Sitenin temel güvenlik eksiklerini hızlıca tespit et</p>
  </div>
  <div class="form_alani">
    <form method="post" action="/tara" id="taramaFormu">
      <div class="form_grup">
        <input type="text" name="url" id="urlGirdisi"
               placeholder="ornek.com veya https://ornek.com"
               value="{{ url or '' }}" required>
        <button type="submit" id="taraBtn">🔍 Güvenliği Tara</button>
      </div>
    </form>
  </div>
  <div class="sonuc_alani" id="sonucAlani">
    {% if sonuclar %}
      <div class="ozet">
        <div class="ozet_kutu toplam">
          <div class="sayi">{{ ozet.toplam }}</div>
          <div class="etiket">Toplam Kontrol</div>
        </div>
        <div class="ozet_kutu basarili_kutu">
          <div class="sayi">{{ ozet.basarili }}</div>
          <div class="etiket">Başarılı</div>
        </div>
        <div class="ozet_kutu uyari_kutu">
          <div class="sayi">{{ ozet.uyari }}</div>
          <div class="etiket">Uyarı</div>
        </div>
        <div class="ozet_kutu hata_kutu">
          <div class="sayi">{{ ozet.hata }}</div>
          <div class="etiket">Hata</div>
        </div>
      </div>
      {% for s in sonuclar %}
        <div class="kart {{ s.durum }}">
          <div class="kart_baslik">
            <span class="ikon">
              {% if s.durum == 'basarili' %}✅{% elif s.durum == 'uyari' %}⚠️{% else %}❌{% endif %}
            </span>
            {{ s.baslik }}
          </div>
          <div class="kart_aciklama">{{ s.aciklama }}</div>
          <div class="kart_oneri"><strong>💡 Öneri:</strong> {{ s.oneri }}</div>
        </div>
      {% endfor %}
    {% else %}
      <p style="text-align:center; color:#718096; padding:30px;">
        Yukarıya bir site adresi yazarak taramayı başlatabilirsin.
      </p>
    {% endif %}
  </div>
</div>
<script>
  document.getElementById('taramaFormu').addEventListener('submit', function() {
    document.getElementById('taraBtn').disabled = true;
    document.getElementById('taraBtn').innerHTML = '<span class="spinner"></span>Taranıyor...';
    document.getElementById('sonucAlani').innerHTML =
      '<div class="yukleniyor"><span class="spinner"></span>Site taranıyor, lütfen bekle...</div>';
  });
</script>
</body>
</html>
"""


# ---------- ROUTE'LAR ----------

@app.route("/", methods=["GET"])
def ana_sayfa():
    return render_template_string(HTML_SABLON, sonuclar=None, ozet=None, url="")


@app.route("/tara", methods=["POST"])
def tara():
    url = request.form.get("url", "").strip()
    if not url:
        return render_template_string(HTML_SABLON, sonuclar=None, ozet=None, url="")
    try:
        sonuclar, ozet = site_tara(url)
        return render_template_string(HTML_SABLON, sonuclar=sonuclar, ozet=ozet, url=url)
    except Exception as e:
        hata_sonuc = [{"durum": "hata", "baslik": "Tarama Hatası",
                       "aciklama": f"Beklenmeyen hata: {e}",
                       "oneri": "Adresin doğru olduğundan emin ol ve tekrar dene."}]
        return render_template_string(HTML_SABLON, sonuclar=hata_sonuc,
                                      ozet={"toplam": 1, "basarili": 0, "uyari": 0, "hata": 1}, url=url)


if __name__ == "__main__":
    print("=" * 55)
    print("  🛡️  GÜVENLİK TARAYICI BAŞLATILDI")
    print("  Tarayıcıda aç: http://localhost:5000")
    print("=" * 55)
    app.run(host="127.0.0.1", port=5000, debug=False)
```

## Ne Yapıyor?

Tarama sırasında şu kontrolleri yapıyor:

| Kontrol | Ne İşe Yarar? |
|---|---|
| **HTTPS** | Site şifreli bağlantı kullanıyor mu |
| **SSL Sertifikası** | Sertifika geçerli mi, kim sağlamış |
| **HSTS** | Tarayıcı HTTPS'e zorluyor mu |
| **X-Frame-Options** | Clickjacking koruması |
| **X-Content-Type-Options** | MIME tahmin koruması |
| **CSP** | XSS saldırılarına karşı koruma |
| **Referrer-Policy** | Yönlendirme bilgisi sızıntısı |
| **Permissions-Policy** | Kamera/mikrofon gibi özellikler |
| **Server başlığı** | Sunucu bilgisi sızıntısı |
| **Port taraması** | Açık portlar (MySQL, SSH vb.) |
| **robots.txt / security.txt** | Standart dosyaların varlığı |
| **Cookie güvenliği** | Secure, HttpOnly bayrakları |

## Önemli Notlar

- Bu araç **hızlı ve temel** kontroller yapar. Kapsamlı test için [Mozilla Observatory](https://observatory.mozilla.org) veya [Qualys SSL Labs](https://www.ssllabs.com) gibi servisleri de kullan.
- Port taraması sadece senin makinenden görünen portları gösterir; sunucu tarafında farklı olabilir.
- Sadece **kendi siten** veya **izinli** siteler üzerinde kullan. Başka sitelerde izinsiz tarama yapmak yasal sorun çıkarabilir.
