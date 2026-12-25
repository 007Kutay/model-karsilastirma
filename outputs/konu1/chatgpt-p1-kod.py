import http.client
import ssl
import socket
import ipaddress
import html
import webbrowser
import threading
from urllib.parse import urlsplit, parse_qs
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = 8765

def kontrol(adres):
    u = urlsplit(adres if '://' in adres else 'https://' + adres)
    if u.scheme not in ('http', 'https') or not u.hostname or u.username or u.password:
        raise ValueError('Geçerli bir HTTP veya HTTPS adresi girin.')
    host = u.hostname.encode('idna').decode('ascii')
    port = u.port or (443 if u.scheme == 'https' else 80)
    if port not in (80, 443):
        raise ValueError('Yalnızca standart web portları desteklenir.')
    ips = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    if not ips or any(not ipaddress.ip_address(x[4][0]).is_global for x in ips):
        raise ValueError('Yalnızca herkese açık internet adresleri desteklenir.')
    ip = ips[0][4][0]
    sonuc = []
    def ekle(ad, durum, aciklama):
        sonuc.append((ad, durum, aciklama))
    tls = u.scheme == 'https'
    ekle('HTTPS', 'iyi' if tls else 'kotu', 'HTTPS adresi seçildi.' if tls else 'HTTPS kullanın; HTTP trafiği şifrelenmez.')
    conn = http.client.HTTPSConnection(host, port, timeout=7, context=ssl.create_default_context()) if tls else http.client.HTTPConnection(host, port, timeout=7)
    # DNS yeniden çözümlemesini önlemek için doğrulanan IP adresine bağlan.
    conn._create_connection = lambda address, timeout=None, source_address=None: socket.create_connection((ip, port), timeout, source_address)
    try:
        conn.connect()
        if tls:
            cert = conn.sock.getpeercert()
            ekle('SSL sertifikası', 'iyi', 'Sertifika ve alan adı doğrulandı. Bitiş: ' + cert.get('notAfter', 'Bilinmiyor'))
        conn.request('GET', (u.path or '/') + ('?' + u.query if u.query else ''), headers={'User-Agent':'TemelGuvenlikPaneli/1.0','Connection':'close'})
        r = conn.getresponse()
        headers = {k.lower():v for k,v in r.getheaders()}
        cookies = r.headers.get_all('Set-Cookie') or []
        ekle('HTTP yanıtı', 'uyari' if r.status >= 300 else 'iyi', f'Durum kodu: {r.status}. Yönlendirmeler takip edilmez; yalnızca bu yanıt incelenir.')
    except ssl.SSLCertVerificationError:
        ekle('SSL sertifikası', 'kotu', 'Sertifika doğrulanamadı. Geçerlilik, güven zinciri ve alan adını kontrol edin.')
        return sonuc
    finally:
        conn.close()
    for key, ad, tavsiye in [
        ('strict-transport-security','HSTS','HTTPS üzerinde Strict-Transport-Security başlığını yapılandırın.'),
        ('content-security-policy','CSP','Sitenizin ihtiyaçlarına uygun Content-Security-Policy tanımlayın.'),
        ('x-content-type-options','MIME koruması','X-Content-Type-Options: nosniff kullanın.'),
        ('referrer-policy','Referrer politikası','Uygun bir Referrer-Policy belirleyin.'),
        ('permissions-policy','Tarayıcı izinleri','Gereksiz tarayıcı özelliklerini Permissions-Policy ile sınırlandırın.')]:
        mevcut = bool(headers.get(key))
        if key == 'x-content-type-options': mevcut = headers.get(key,'').lower().strip() == 'nosniff'
        if key == 'strict-transport-security': mevcut = tls and mevcut
        ekle(ad, 'iyi' if mevcut else 'uyari', 'Başlık mevcut; politika içeriği ayrıca incelenmelidir.' if mevcut else tavsiye)
    frame = headers.get('x-frame-options','').upper().strip() in ('DENY','SAMEORIGIN') or 'frame-ancestors' in headers.get('content-security-policy','').lower()
    ekle('Clickjacking', 'iyi' if frame else 'uyari', 'Çerçeveleme koruması başlığı mevcut.' if frame else 'CSP frame-ancestors veya X-Frame-Options yapılandırın.')
    if not cookies:
        ekle('Çerezler','bilgi','Bu yanıtta Set-Cookie başlığı yok; çerez güvenliği değerlendirilemedi.')
    for i,c in enumerate(cookies,1):
        attrs = {p.strip().split('=',1)[0].lower() for p in c.split(';')[1:]}
        eksik = [a for a in ('secure','httponly','samesite') if a not in attrs]
        ekle(f'Çerez {i}', 'uyari' if eksik else 'iyi', 'Eksik özellikler: '+', '.join(eksik)+'. Çerezin amacına göre yapılandırın.' if eksik else 'Secure, HttpOnly ve SameSite mevcut.')
    for key in ('server','x-powered-by'):
        ekle(key, 'uyari' if key in headers else 'iyi', 'Sunucu bilgisi paylaşılıyor; gereksiz sürüm bilgilerini kaldırmayı değerlendirin.' if key in headers else 'Bu başlık paylaşılmıyor.')
    return sonuc

CSS = '''body{font:16px system-ui;background:#f1f5f9;color:#172033;margin:0}main{max-width:850px;margin:45px auto;padding:20px}form,article{background:white;border:1px solid #dce3eb;border-radius:14px;padding:20px;margin:12px 0}input{box-sizing:border-box;width:100%;padding:13px;border:1px solid #aab6c5;border-radius:8px;font:inherit}button{background:#164e9b;color:white;border:0;border-radius:8px;padding:12px 22px;font:inherit;margin-top:12px;cursor:pointer}article{border-left:5px solid #64748b}article.iyi{border-left-color:#15803d}article.uyari{border-left-color:#ca8a04}article.kotu{border-left-color:#dc2626}small{color:#475569}h3{margin:0}p{line-height:1.55}'''
class Panel(BaseHTTPRequestHandler):
    def do_GET(self):
        self.sayfa()
    def do_POST(self):
        try:
            if self.headers.get('Origin') not in (None, f'http://127.0.0.1:{PORT}'):
                self.send_error(403); return
            n = int(self.headers.get('Content-Length','0'))
            if not 0 < n <= 8192:
                self.send_error(400); return
            data = parse_qs(self.rfile.read(n).decode('utf-8'))
            adres = data.get('adres',[''])[0].strip()
            if data.get('izin') != ['evet']:
                raise ValueError('Siteyi kontrol etme yetkinizi onaylayın.')
            self.sayfa(adres, kontrol(adres))
        except Exception as e:
            self.sayfa(hata=str(e))
    def sayfa(self, adres='', sonuc=None, hata=''):
        esc = html.escape
        body = '<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Güvenlik Paneli</title><style>'+CSS+'</style><main><h1>Web Sitesi Güvenlik Paneli</h1><p>Temel yapılandırma kontrolü · Pasif inceleme</p><form method="post"><label for="adres">Site adresi</label><input id="adres" name="adres" required placeholder="https://ornek.com" value="'+esc(adres,quote=True)+'"><p><label><input style="width:auto" type="checkbox" name="izin" value="evet" required> Bu siteyi kontrol etme yetkim var.</label></p><button>Güvenliği kontrol et</button></form>'
        if hata: body += '<article class="kotu">Kontrol tamamlanamadı: '+esc(hata)+'</article>'
        if sonuc is not None:
            labels={'iyi':'Uygun / mevcut','uyari':'İncelenmeli','kotu':'Sorun','bilgi':'Bilgi'}
            body += '<h2>Kontrol sonuçları</h2>'
            for ad,durum,aciklama in sonuc:
                body += f'<article class="{durum}"><small>{labels[durum]}</small><h3>{esc(ad)}</h3><p>{esc(aciklama)}</p></article>'
        body += '<p><small>Bu kontrol kapsamlı bir güvenlik testi değildir. Başlıkların varlığı tek başına güvenlik garantisi vermez. Yalnızca girilen adresin ilk yanıtı incelenir.</small></p></main></html>'
        b=body.encode('utf-8'); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(b))); self.send_header('Cache-Control','no-store'); self.send_header('X-Frame-Options','DENY'); self.end_headers(); self.wfile.write(b)

if __name__ == '__main__':
    server = HTTPServer(('127.0.0.1',PORT),Panel)
    url=f'http://127.0.0.1:{PORT}'
    print('Panel:',url,' | Kapatmak için Ctrl+C')
    threading.Timer(0.5,lambda:webbrowser.open(url)).start()
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
