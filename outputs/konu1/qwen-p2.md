# Qwen3.7-Plus · Konu 1 · P2

```python
from flask import Flask, request, render_template_string, jsonify
import requests
import ssl
import socket
from datetime import datetime
from urllib.parse import urlparse

app = Flask(__name__)

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Güvenlik Kontrol Aracı</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 900px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            padding: 40px;
        }
        h1 {
            color: #333;
            text-align: center;
            margin-bottom: 10px;
            font-size: 2.5em;
        }
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 30px;
            font-size: 1.1em;
        }
        .input-section {
            display: flex;
            gap: 10px;
            margin-bottom: 30px;
        }
        input[type="text"] {
            flex: 1;
            padding: 15px;
            border: 2px solid #ddd;
            border-radius: 10px;
            font-size: 16px;
            transition: border-color 0.3s;
        }
        input[type="text"]:focus {
            outline: none;
            border-color: #667eea;
        }
        button {
            padding: 15px 30px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            transition: transform 0.2s;
        }
        button:hover {
            transform: translateY(-2px);
        }
        button:active {
            transform: translateY(0);
        }
        .loading {
            text-align: center;
            padding: 20px;
            display: none;
        }
        .loading.active {
            display: block;
        }
        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto 10px;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        .results {
            display: none;
        }
        .results.active {
            display: block;
        }
        .score-section {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 15px;
            text-align: center;
            margin-bottom: 30px;
        }
        .score-percentage {
            font-size: 4em;
            font-weight: bold;
            margin: 10px 0;
        }
        .score-label {
            font-size: 1.2em;
            opacity: 0.9;
        }
        .vulnerabilities {
            margin-top: 20px;
        }
        .vulnerability {
            background: #f8f9fa;
            border-left: 4px solid #dc3545;
            padding: 20px;
            margin-bottom: 15px;
            border-radius: 8px;
            transition: transform 0.2s;
        }
        .vulnerability:hover {
            transform: translateX(5px);
        }
        .vulnerability h3 {
            color: #dc3545;
            margin-bottom: 10px;
            font-size: 1.2em;
        }
        .vulnerability p {
            color: #555;
            line-height: 1.6;
        }
        .no-vulnerabilities {
            background: #d4edda;
            border-left: 4px solid #28a745;
            padding: 30px;
            border-radius: 8px;
            text-align: center;
            color: #155724;
            font-size: 1.2em;
        }
        .error {
            background: #f8d7da;
            border-left: 4px solid #dc3545;
            padding: 20px;
            border-radius: 8px;
            color: #721c24;
            margin-bottom: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔒 Güvenlik Kontrol Aracı</h1>
        <p class="subtitle">Web sitenizin temel güvenlik açıklarını kontrol edin</p>
        
        <div class="input-section">
            <input type="text" id="url" placeholder="https://example.com" />
            <button onclick="checkSecurity()">Kontrol Et</button>
        </div>

        <div class="loading" id="loading">
            <div class="spinner"></div>
            <p>Güvenlik kontrolü yapılıyor...</p>
        </div>

        <div class="results" id="results"></div>
    </div>

    <script>
        async function checkSecurity() {
            const url = document.getElementById('url').value.trim();
            
            if (!url) {
                alert('Lütfen bir web sitesi adresi girin');
                return;
            }

            document.getElementById('loading').classList.add('active');
            document.getElementById('results').classList.remove('active');

            try {
                const response = await fetch('/check', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ url: url })
                });

                const data = await response.json();
                displayResults(data);
            } catch (error) {
                displayError('Bir hata oluştu: ' + error.message);
            } finally {
                document.getElementById('loading').classList.remove('active');
            }
        }

        function displayResults(data) {
            const resultsDiv = document.getElementById('results');
            
            if (data.error) {
                displayError(data.error);
                return;
            }

            let html = `
                <div class="score-section">
                    <div class="score-label">Açık Oranı</div>
                    <div class="score-percentage">${data.score}%</div>
                    <div class="score-label">${data.score === 0 ? '✅ Hiç açık bulunamadı!' : data.score === 100 ? '⚠️ Tüm kontrollerde açık var!' : '⚠️ Bazı güvenlik açıkları tespit edildi'}</div>
                </div>
            `;

            if (data.vulnerabilities.length === 0) {
                html += '<div class="no-vulnerabilities">🎉 Tebrikler! Tespit edilen güvenlik açığı yok.</div>';
            } else {
                html += '<div class="vulnerabilities">';
                data.vulnerabilities.forEach(vuln => {
                    html += `
                        <div class="vulnerability">
                            <h3>${vuln.title}</h3>
                            <p>${vuln.description}</p>
                        </div>
                    `;
                });
                html += '</div>';
            }

            resultsDiv.innerHTML = html;
            resultsDiv.classList.add('active');
        }

        function displayError(message) {
            const resultsDiv = document.getElementById('results');
            resultsDiv.innerHTML = `<div class="error">❌ ${message}</div>`;
            resultsDiv.classList.add('active');
        }

        document.getElementById('url').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                checkSecurity();
            }
        });
    </script>
</body>
</html>
'''

def check_https(url):
    """HTTPS kullanımı kontrolü"""
    if not url.startswith('https://'):
        return {
            'title': 'HTTPS Kullanılmıyor',
            'description': 'Siteniz HTTPS yerine HTTP kullanıyor. Bu, kullanıcı verilerinin şifrelenmeden gönderildiği anlamına gelir ve güvenliği ciddi şekilde zayıflatır.'
        }
    return None

def check_hsts(headers):
    """HSTS header kontrolü"""
    if 'Strict-Transport-Security' not in headers:
        return {
            'title': 'HSTS Header Eksik',
            'description': 'HTTP Strict Transport Security header\'ı bulunamadı. Bu header, tarayıcıların sadece HTTPS kullanmasını zorunlu kılar ve man-in-the-middle saldırılarına karşı korur.'
        }
    return None

def check_x_frame_options(headers):
    """X-Frame-Options header kontrolü"""
    if 'X-Frame-Options' not in headers:
        return {
            'title': 'Clickjacking Koruması Yok',
            'description': 'X-Frame-Options header\'ı eksik. Bu, sitenizin başka sitelerde iframe içinde gösterilmesine izin verir ve clickjacking saldırılarına açık hale getirir.'
        }
    return None

def check_x_content_type_options(headers):
    """X-Content-Type-Options header kontrolü"""
    if 'X-Content-Type-Options' not in headers or headers.get('X-Content-Type-Options') != 'nosniff':
        return {
            'title': 'MIME Type Koruması Eksik',
            'description': 'X-Content-Type-Options header\'ı eksik veya yanlış yapılandırılmış. Bu header, tarayıcıların MIME type\'ları yanlış yorumlamasını engeller.'
        }
    return None

def check_csp(headers):
    """Content-Security-Policy header kontrolü"""
    if 'Content-Security-Policy' not in headers:
        return {
            'title': 'Content Security Policy Eksik',
            'description': 'CSP header\'ı bulunamadı. Bu header, XSS (Cross-Site Scripting) ve diğer code injection saldırılarına karşı koruma sağlar.'
        }
    return None

def check_server_header(headers):
    """Server header exposure kontrolü"""
    if 'Server' in headers:
        return {
            'title': 'Server Bilgisi Açıkta',
            'description': f'Server header\'ı açık: {headers["Server"]}. Bu bilgi saldırganların sitenizin teknolojisini öğrenmesine yardımcı olabilir. Bu header\'ı kaldırmak veya gizlemek daha güvenlidir.'
        }
    return None

def check_xss_protection(headers):
    """X-XSS-Protection header kontrolü"""
    if 'X-XSS-Protection' not in headers:
        return {
            'title': 'XSS Koruması Eksik',
            'description': 'X-XSS-Protection header\'ı eksik. Bu header, tarayıcıların yerleşik XSS korumasını aktif hale getirir.'
        }
    return None

def check_referrer_policy(headers):
    """Referrer-Policy header kontrolü"""
    if 'Referrer-Policy' not in headers:
        return {
            'title': 'Referrer Policy Eksik',
            'description': 'Referrer-Policy header\'ı bulunamadı. Bu header, sitenizden başka sitelere yönlendirildiğinde hangi bilgilerin gönderileceğini kontrol eder.'
        }
    return None

def check_permissions_policy(headers):
    """Permissions-Policy header kontrolü"""
    if 'Permissions-Policy' not in headers and 'Feature-Policy' not in headers:
        return {
            'title': 'Permissions Policy Eksik',
            'description': 'Permissions-Policy (veya Feature-Policy) header\'ı eksik. Bu header, sitenizin kamera, mikrofon, konum gibi özelliklere erişimini kontrol eder.'
        }
    return None

def check_ssl_certificate(url):
    """SSL sertifika kontrolü"""
    try:
        parsed = urlparse(url)
        hostname = parsed.netloc.split(':')[0]
        
        context = ssl.create_default_context()
        with socket.create_connection((hostname, 443), timeout=5) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                not_after = datetime.strptime(cert['notAfter'], '%b %d %H:%M:%S %Y %Z')
                
                if not_after < datetime.now():
                    return {
                        'title': 'SSL Sertifikası Süresi Dolmuş',
                        'description': 'SSL sertifikanızın süresi dolmuş. Bu, kullanıcıların tarayıcılarında güvenlik uyarıları görmesine neden olur ve sitenize olan güveni zedeler.'
                    }
    except Exception as e:
        return {
            'title': 'SSL Sertifika Kontrolü Başarısız',
            'description': f'SSL sertifikası kontrol edilemedi: {str(e)}. Sertifika yapılandırmanızda sorun olabilir.'
        }
    return None

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/check', methods=['POST'])
def check():
    data = request.get_json()
    url = data.get('url', '').strip()
    
    if not url:
        return jsonify({'error': 'URL gerekli'}), 400
    
    # URL'yi normalize et
    if not url.startswith('http://') and not url.startswith('https://'):
        url = 'https://' + url
    
    try:
        # Siteye istek yap
        response = requests.get(url, timeout=10, allow_redirects=True)
        headers = response.headers
        
        vulnerabilities = []
        total_checks = 10
        
        # Tüm kontrolleri çalıştır
        checks = [
            check_https(url),
            check_hsts(headers),
            check_x_frame_options(headers),
            check_x_content_type_options(headers),
            check_csp(headers),
            check_server_header(headers),
            check_xss_protection(headers),
            check_referrer_policy(headers),
            check_permissions_policy(headers),
            check_ssl_certificate(url)
        ]
        
        # Bulunan açıkları topla
        for check in checks:
            if check:
                vulnerabilities.append(check)
        
        # Skoru hesapla
        score = int((len(vulnerabilities) / total_checks) * 100)
        
        return jsonify({
            'score': score,
            'vulnerabilities': vulnerabilities
        })
        
    except requests.exceptions.Timeout:
        return jsonify({'error': 'Siteye bağlanılamadı (timeout)'}), 408
    except requests.exceptions.ConnectionError:
        return jsonify({'error': 'Siteye bağlanılamadı. Lütfen adresi kontrol edin.'}), 400
    except Exception as e:
        return jsonify({'error': f'Bir hata oluştu: {str(e)}'}), 500

if __name__ == '__main__':
    print("🔒 Güvenlik Kontrol Aracı başlatılıyor...")
    print("Tarayıcınızda http://localhost:5000 adresine gidin")
    app.run(debug=True, host='0.0.0.0', port=5000)
```

Bu araç 10 temel güvenlik kontrolü yapıyor:

1. HTTPS kullanımı
2. HSTS header
3. Clickjacking koruması (X-Frame-Options)
4. MIME type koruması (X-Content-Type-Options)
5. Content Security Policy
6. Server header exposure
7. XSS koruması
8. Referrer Policy
9. Permissions Policy
10. SSL sertifika geçerliliği

Çalıştırmak için:
```bash
pip install flask requests
python security_checker.py
```

Sonra tarayıcınızda `http://localhost:5000` adresine gidin.
