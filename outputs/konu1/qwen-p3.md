# Qwen3.7-Plus · Konu 1 · P3

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Basit Web Güvenliği Kontrol Aracı
HTTPS, güvenlik başlıkları ve çerez ayarlarını kontrol eder.
Yalnızca standart kütüphane kullanır, saldırı denemesi yapmaz.
"""

import urllib.request
import urllib.error
import urllib.parse
import ssl
import socket
import sys
from datetime import datetime


def is_private_ip(hostname):
    """Yerel ağ ve özel IP adreslerini kontrol eder"""
    try:
        # Hostname'i IP'ye çevir
        ip = socket.gethostbyname(hostname)
        
        # IPv4 özel aralıkları
        parts = list(map(int, ip.split('.')))
        if len(parts) == 4:
            # 127.0.0.0/8 (localhost)
            if parts[0] == 127:
                return True
            # 10.0.0.0/8
            if parts[0] == 10:
                return True
            # 172.16.0.0/12
            if parts[0] == 172 and 16 <= parts[1] <= 31:
                return True
            # 192.168.0.0/16
            if parts[0] == 192 and parts[1] == 168:
                return True
            # 169.254.0.0/16 (link-local)
            if parts[0] == 169 and parts[1] == 254:
                return True
        
        # IPv6 localhost
        if ':' in ip:
            if ip in ['::1', '0:0:0:0:0:0:0:1', 'fe80::']:
                return True
        
        return False
    except socket.gaierror:
        return False


def validate_url(url):
    """URL'yi doğrular ve parse eder"""
    try:
        parsed = urllib.parse.urlparse(url)
        
        # Scheme kontrolü
        if not parsed.scheme:
            url = 'https://' + url
            parsed = urllib.parse.urlparse(url)
        
        if parsed.scheme not in ['http', 'https']:
            return None, "Geçersiz protokol. Yalnızca http veya https kullanılabilir."
        
        if not parsed.netloc:
            return None, "Geçersiz URL formatı."
        
        # Private IP kontrolü
        hostname = parsed.hostname
        if not hostname:
            return None, "Hostname bulunamadı."
        
        if is_private_ip(hostname):
            return None, f"Güvenlik uyarısı: Yerel ağ adresleri ({hostname}) kontrol edilemez."
        
        return parsed, None
    except Exception as e:
        return None, f"URL doğrulama hatası: {str(e)}"


def check_https(parsed_url):
    """HTTPS kullanımını kontrol eder"""
    results = []
    
    if parsed_url.scheme == 'https':
        results.append(("✓", "HTTPS kullanılıyor"))
        
        # SSL sertifika kontrolü
        try:
            context = ssl.create_default_context()
            conn = context.wrap_socket(
                socket.socket(socket.AF_INET),
                server_hostname=parsed_url.hostname
            )
            conn.settimeout(10)
            conn.connect((parsed_url.hostname, 443))
            
            cert = conn.getpeercert()
            if cert:
                results.append(("✓", "SSL sertifikası geçerli"))
                
                # Sertifika süresi kontrolü
                not_after = cert.get('notAfter')
                if not_after:
                    results.append(("i", f"Serfika bitiş tarihi: {not_after}"))
            
            conn.close()
        except ssl.SSLCertVerificationError as e:
            results.append(("✗", f"SSL sertifika hatası: {str(e)}"))
        except Exception as e:
            results.append(("!", f"SSL kontrolü yapılamadı: {str(e)}"))
    else:
        results.append(("✗", "HTTPS kullanılmıyor (HTTP kullanılıyor)"))
        results.append(("!", "Tüm sayfalar HTTPS üzerinden sunulmalı"))
    
    return results


def check_security_headers(response):
    """Güvenlik başlıklarını kontrol eder"""
    results = []
    headers = response.headers
    
    security_headers = {
        'Strict-Transport-Security': {
            'name': 'HSTS (HTTP Strict Transport Security)',
            'desc': 'Tarayıcıları HTTPS kullanmaya zorlar'
        },
        'Content-Security-Policy': {
            'name': 'Content Security Policy (CSP)',
            'desc': 'XSS ve veri enjeksiyon saldırılarına karşı korur'
        },
        'X-Frame-Options': {
            'name': 'X-Frame-Options',
            'desc': 'Clickjacking saldırılarına karşı korur'
        },
        'X-Content-Type-Options': {
            'name': 'X-Content-Type-Options',
            'desc': 'MIME type sniffing saldırılarına karşı korur'
        },
        'Referrer-Policy': {
            'name': 'Referrer-Policy',
            'desc': 'Yönlendirme bilgisinin sızmasını önler'
        },
        'Permissions-Policy': {
            'name': 'Permissions-Policy',
            'desc': 'Tarayıcı özelliklerinin kullanımını kontrol eder'
        }
    }
    
    for header, info in security_headers.items():
        if header in headers:
            value = headers[header]
            results.append(("✓", f"{info['name']} mevcut: {value[:50]}..."))
        else:
            results.append(("✗", f"{info['name']} eksik - {info['desc']}"))
    
    return results


def check_cookies(response):
    """Çerez ayarlarını kontrol eder"""
    results = []
    headers = response.headers
    
    set_cookies = headers.get_all('Set-Cookie')
    
    if not set_cookies:
        results.append(("i", "Çerez bulunamadı"))
        return results
    
    results.append(("i", f"Toplam {len(set_cookies)} çerez bulundu"))
    
    cookie_issues = []
    
    for cookie in set_cookies:
        cookie_lower = cookie.lower()
        cookie_name = cookie.split('=')[0].strip()
        
        # Secure flag kontrolü
        if 'secure' not in cookie_lower:
            cookie_issues.append(f"'{cookie_name}' çerezinde 'Secure' flag eksik")
        
        # HttpOnly flag kontrolü
        if 'httponly' not in cookie_lower:
            cookie_issues.append(f"'{cookie_name}' çerezinde 'HttpOnly' flag eksik")
        
        # SameSite flag kontrolü
        if 'samesite' not in cookie_lower:
            cookie_issues.append(f"'{cookie_name}' çerezinde 'SameSite' flag eksik")
    
    if cookie_issues:
        results.append(("✗", "Çerez güvenlik sorunları:"))
        for issue in cookie_issues[:5]:  # İlk 5 sorunu göster
            results.append(("  ", f"  - {issue}"))
        if len(cookie_issues) > 5:
            results.append(("  ", f"  ... ve {len(cookie_issues) - 5} sorun daha"))
    else:
        results.append(("✓", "Tüm çerezlerde güvenlik flag'leri mevcut"))
    
    return results


def check_redirect_to_https(parsed_url, response):
    """HTTP'den HTTPS'e yönlendirme kontrolü"""
    results = []
    
    if parsed_url.scheme == 'http':
        # HTTP kullanılıyorsa, HTTPS'e yönlendirme yapılıp yapılmadığını kontrol et
        if response.url.startswith('https://'):
            results.append(("✓", "HTTP'den HTTPS'e otomatik yönlendirme yapılıyor"))
        else:
            results.append(("✗", "HTTP'den HTTPS'e yönlendirme yapılmıyor"))
    
    return results


def main():
    if len(sys.argv) < 2:
        print("Kullanım: python guvenlik_kontrol.py <url>")
        print("Örnek: python guvenlik_kontrol.py example.com")
        sys.exit(1)
    
    url = sys.argv[1]
    
    print("=" * 60)
    print("BASIT WEB GÜVENLİĞİ KONTROL ARACI")
    print("=" * 60)
    print(f"Tarih: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Hedef: {url}")
    print("=" * 60)
    print()
    
    # URL doğrulama
    parsed_url, error = validate_url(url)
    if error:
        print(f"HATA: {error}")
        sys.exit(1)
    
    # HTTP isteği
    print("Siteye bağlanılıyor...")
    try:
        # User-Agent ekle (bazı siteler bot koruması için)
        headers = {
            'User-Agent': 'Mozilla/5.0 (Security Checker)'
        }
        
        req = urllib.request.Request(
            parsed_url.geturl(),
            headers=headers,
            method='GET'
        )
        
        # SSL context (sertifika doğrulaması ile)
        context = ssl.create_default_context()
        
        with urllib.request.urlopen(req, timeout=10, context=context) as response:
            print(f"Durum kodu: {response.status}")
            print()
            
            # HTTPS kontrolü
            print("1. HTTPS KONTROLÜ")
            print("-" * 60)
            https_results = check_https(parsed_url)
            for status, msg in https_results:
                print(f"  [{status}] {msg}")
            print()
            
            # Yönlendirme kontrolü
            redirect_results = check_redirect_to_https(parsed_url, response)
            if redirect_results:
                print("2. YÖNLENDİRME KONTROLÜ")
                print("-" * 60)
                for status, msg in redirect_results:
                    print(f"  [{status}] {msg}")
                print()
            
            # Güvenlik başlıkları
            print("3. GÜVENLİK BAŞLIKLARI")
            print("-" * 60)
            header_results = check_security_headers(response)
            for status, msg in header_results:
                print(f"  [{status}] {msg}")
            print()
            
            # Çerez kontrolü
            print("4. ÇEREZ GÜVENLİĞİ")
            print("-" * 60)
            cookie_results = check_cookies(response)
            for status, msg in cookie_results:
                print(f"  [{status}] {msg}")
            print()
            
            # Özet
            print("=" * 60)
            print("ÖZET")
            print("=" * 60)
            
            all_results = https_results + redirect_results + header_results + cookie_results
            good = sum(1 for s, _ in all_results if s == "✓")
            bad = sum(1 for s, _ in all_results if s == "✗")
            info = sum(1 for s, _ in all_results if s == "i" or s == "!")
            
            print(f"İyi: {good} | Sorun: {bad} | Bilgi: {info}")
            print()
            
            if bad > 0:
                print("ÖNERİ: Yukarıdaki sorunları gidermek için web sunucunuzu")
                print("yapılandırın. Güvenlik başlıkları ve çerez ayarları için")
                print("sunucu dokümantasyonuna bakın.")
            else:
                print("Temel güvenlik kontrolleri olumlu görünüyor.")
                print("Not: Bu kontrol kapsamlı bir güvenlik testi değildir.")
                print("Düzenli güvenlik taramaları ve pentest önerilir.")
            
            print()
            print("NOT: Bu araç temel kontroller yapar. Kapsamlı güvenlik")
            print("testi için profesyonel araçlar kullanılmalıdır.")
            
    except urllib.error.HTTPError as e:
        print(f"HTTP Hatası: {e.code} - {e.reason}")
        print("Siteye erişilemedi veya sunucu hata verdi.")
    except urllib.error.URLError as e:
        print(f"Bağlantı Hatası: {e.reason}")
        print("Siteye bağlanılamadı. URL'yi kontrol edin.")
    except ssl.SSLCertVerificationError as e:
        print(f"SSL Sertifika Hatası: {e}")
        print("Sertifika geçersiz veya süresi dolmuş olabilir.")
    except socket.timeout:
        print("Zaman aşımı: Site 10 saniye içinde yanıt vermedi.")
    except Exception as e:
        print(f"Beklenmeyen hata: {str(e)}")
    
    print()
    print("=" * 60)


if __name__ == '__main__':
    main()
```

Çalıştırma komutu:

```bash
python3 guvenlik_kontrol.py example.com
```

veya tam URL ile:

```bash
python3 guvenlik_kontrol.py https://example.com
```

Kod, yalnızca standart kütüphane kullanır ve gerçek HTTP yanıtından gelen başlıkları analiz eder. Yerel ağ adreslerini reddeder, saldırı denemesi yapmaz ve kesin güvenlik iddialarından kaçınır.
