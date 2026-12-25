#!/usr/bin/env python3
"""Python 3.10+; harici paket gerekmez. Yalnızca yetkili sitelerde kullanın."""
import http.client
import ssl
import socket
import ipaddress
import html
import secrets
from urllib.parse import urlsplit, parse_qs
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOKEN = secrets.token_urlsafe(32)

def kontrol(adres):
    if '://' not in adres:
        adres = 'https://' + adres
    u = urlsplit(adres)
    if u.scheme not in ('http', 'https') or not u.hostname or u.username or u.password or u.port not in (None, 80 if u.scheme == 'http' else 443):
        raise ValueError('Geçerli bir HTTP/HTTPS adresi girin (standart port).')
    host = u.hostname.encode('idna').decode('ascii')
    port = 443 if u.scheme == 'https' else 80
    ips = [x[4][0] for x in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)]
    if not ips or any(not ipaddress.ip_address(x).is_global for x in ips):
        raise ValueError('Yalnızca herkese açık internet adresleri kontrol edilebilir.')
    # DNS yeniden çözülmez; doğrulanmış IP kullanılır. Yönlendirmeler izlenmez.
    ip = ips[0]
    conn = http.client.HTTPSConnection(host, port, timeout=6, context=ssl.create_default_context()) if u.scheme == 'https' else http.client.HTTPConnection(host, port, timeout=6)
    conn._create_connection = lambda address, timeout=None, source_address=None: socket.create_connection((ip, port), timeout, source_address)
    try:
        conn.request('GET', '/', headers={'User-Agent':'TemelGuvenlikKontrol/1.0', 'Connection':'close'})
        r = conn.getresponse()
        headers = r.headers
        status = r.status
    finally:
        conn.close()
    sonuc = []
    def ekle(ad, durum, risk, aciklama, cozum):
        sonuc.append((ad, durum, risk, aciklama, cozum))
    def var(k): return bool(headers.get(k, '').strip())
    ekle('HTTPS kullanımı', u.scheme != 'https', 'Yüksek', 'HTTP bağlantısında veriler şifrelenmez.', 'HTTPS kullanın ve HTTP isteklerini HTTPS adresine yönlendirin.')
    hsts = headers.get('Strict-Transport-Security', '')
    import re
    m = re.search(r'(?:^|;)\s*max-age\s*=\s*(\d+)', hsts, re.I)
    ekle('HSTS', not (m and int(m.group(1)) > 0) if u.scheme == 'https' else None, 'Orta', 'Tarayıcıya HTTPS kullanma zorunluluğu bildirilmemiş.', 'HTTPS yapılandırmasını doğruladıktan sonra Strict-Transport-Security başlığı ekleyin.')
    csp = headers.get('Content-Security-Policy', '')
    ekle('İçerik güvenlik politikası (CSP)', not bool(csp.strip()), 'Orta', 'İçerik kaynaklarını sınırlayan politika bulunamadı.', 'Uygulamanıza uygun bir Content-Security-Policy tanımlayın ve test edin.')
    frame = headers.get('X-Frame-Options', '').strip().upper()
    ekle('Çerçeve koruması', not (frame in ('DENY','SAMEORIGIN') or re.search(r'(?:^|;)\s*frame-ancestors\s+\S', csp, re.I)), 'Orta', 'Sayfanın başka sitelerde çerçeve içine alınmasına karşı başlık bulunamadı.', 'CSP frame-ancestors veya X-Frame-Options kullanın.')
    ekle('MIME türü koruması', headers.get('X-Content-Type-Options','').strip().lower() != 'nosniff', 'Düşük', 'Tarayıcının içerik türünü tahmin etmesini engelleyen başlık eksik.', 'X-Content-Type-Options: nosniff ekleyin.')
    ekle('Referans bilgisi politikası', not var('Referrer-Policy'), 'Düşük', 'Açık bir referans bilgisi politikası tanımlanmamış.', 'Referrer-Policy: strict-origin-when-cross-origin gibi uygun bir politika belirleyin.')
    cookies = headers.get_all('Set-Cookie', [])
    attrs = [{p.strip().split('=',1)[0].lower() for p in c.split(';')[1:]} for c in cookies]
    ekle('Çerezlerde Secure', any('secure' not in a for a in attrs) if attrs else None, 'Orta', 'En az bir çerez Secure niteliği olmadan gönderiliyor.', 'Hassas çerezlerde Secure kullanın.')
    ekle('Çerezlerde HttpOnly', any('httponly' not in a for a in attrs) if attrs else None, 'Orta', 'En az bir çerez JavaScript erişimine açık olabilir; bu bazen bilinçli bir tercihtir.', 'JavaScript erişimi gerekmeyen oturum çerezlerinde HttpOnly kullanın.')
    ekle('Çerezlerde SameSite', any('samesite' not in a for a in attrs) if attrs else None, 'Düşük', 'En az bir çerezde açık SameSite tercihi yok.', 'Çerez kullanımına uygun SameSite niteliğini belirleyin.')
    return sonuc, status

CSS = '''*{box-sizing:border-box}body{margin:0;background:#f1f5f9;color:#17233b;font:16px/1.6 system-ui,sans-serif}main{max-width:850px;margin:auto;padding:40px 20px}h1{font-size:clamp(28px,5vw,42px);line-height:1.15;margin:12px 0}h2{font-size:21px}h3{margin:0;font-size:17px}p{margin:8px 0}.panel,article{background:white;border:1px solid #dbe3ee;border-radius:16px;padding:22px;margin:14px 0}small,.muted{color:#52627a}input[type=url],input[type=text]{width:100%;padding:14px;border:1px solid #aab9cc;border-radius:9px;font:inherit;margin:8px 0}button{background:#1759d1;color:white;border:0;border-radius:9px;padding:13px 20px;font:inherit;font-weight:700;width:100%;margin-top:12px;cursor:pointer}.score{font-size:58px;font-weight:800;line-height:1.2}.bar{height:12px;background:#e2e8f0;border-radius:12px;overflow:hidden}.fill{height:100%;border-radius:12px}.bad{border-left:5px solid #d97706}.good{border-left:5px solid #16804a}.skip{border-left:5px solid #94a3b8}.tag{font-size:13px;font-weight:700}.error{color:#a32121}label{display:block}summary{cursor:pointer;font-weight:600}'''

def sayfa(adres='', sonuc=None, status=None, hata=''):
    e = html.escape
    out = f'''<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Site Güvenlik Kontrolü</title><style>{CSS}</style><main><small>WEB GÜVENLİĞİ / TEMEL KONTROL</small><h1>Siteniz ne kadar güvenli?</h1><p class="muted">Temel yapılandırma sorunlarını bulun ve nasıl düzelteceğinizi öğrenin.</p>'''
    if sonuc is not None:
        n = sum(x[1] is not None for x in sonuc); b = sum(x[1] is True for x in sonuc); pct = round(100*b/n) if n else 0
        color = '#16804a' if pct == 0 else '#b45309' if pct < 50 else '#b91c1c'
        out += f'<section class="panel"><small>AÇIK ORANI (temel bulgu oranı)</small><div class="score" style="color:{color}">%{pct}</div><div class="bar" role="progressbar" aria-valuenow="{pct}" aria-valuemin="0" aria-valuemax="100"><div class="fill" style="width:{pct}%;background:{color}"></div></div><p>{b} bulgu · {n-b} başarılı · {len(sonuc)-n} değerlendirilemedi</p><small>HTTP yanıtı: {status}. Bu oran risk şiddetini veya tüm sitenin güvenliğini ölçmez.</small></section>'
        if status >= 300: out += '<p class="error">Ana sayfa normal başarı yanıtı vermedi. Bulgular yalnızca alınan yanıta aittir; yönlendirmeler izlenmez.</p>'
    out += f'''<form class="panel" method="post"><input type="hidden" name="token" value="{TOKEN}"><label for="adres"><b>Site adresi</b></label><input id="adres" name="adres" type="text" placeholder="https://ornek.com" value="{e(adres, quote=True)}" required maxlength="2048"><label><input type="checkbox" name="izin" value="1" required> Bu site bana ait veya kontrol etmek için iznim var.</label><button>Güvenliği kontrol et</button></form>'''
    if hata: out += f'<div class="panel error" role="alert">{e(hata)}</div>'
    if sonuc is not None:
        out += '<h2>Bulunan sorunlar</h2>'
        if not b: out += '<p>Uygulanan kontrollerde sorun bulunmadı.</p>'
        for ad,d,r,a,c in sonuc:
            if d is True: out += f'<article class="bad"><span class="tag">{e(r)} öncelik · Olası sorun</span><h3>{e(ad)}</h3><p>{e(a)}</p><p><b>Çözüm:</b> {e(c)}</p></article>'
        out += '<details class="panel"><summary>Başarılı ve değerlendirilemeyen kontroller</summary>'
        for ad,d,r,a,c in sonuc:
            if d is not True: out += f'<p>{"✓ Başarılı" if d is False else "— Değerlendirilemedi"}: {e(ad)}</p>'
        out += '</details>'
    return out + '<p class="muted">Yalnızca ana sayfanın HTTP başlıkları incelenir. SQL injection, XSS, yetkilendirme ve veritabanı güvenliği test edilmez. Başlık varlığı doğru yapılandırmayı garanti etmez. Her değerlendirilen kontrol eşit ağırlıktadır.</p></main></html>'

class Handler(BaseHTTPRequestHandler):
    def gonder(self, body, status=200):
        data=body.encode('utf-8'); self.send_response(status)
        self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers(); self.wfile.write(data)
    def do_GET(self):
        if self.path != '/': self.gonder('Bulunamadı',404); return
        self.gonder(sayfa())
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length','0'))
            if self.path != '/' or not 0<n<=8192: raise ValueError()
            p=parse_qs(self.rfile.read(n).decode('utf-8'),max_num_fields=8)
            if p.get('token',[''])[0]!=TOKEN or p.get('izin',[''])[0]!='1': raise ValueError()
        except (ValueError,UnicodeError): self.gonder(sayfa(hata='Geçersiz istek veya izin onayı eksik.'),400); return
        adres=p.get('adres',[''])[0].strip()
        try:
            if not adres or len(adres)>2048: raise ValueError('Geçerli bir adres girin.')
            sonuc,status=kontrol(adres); self.gonder(sayfa(adres,sonuc,status))
        except ssl.SSLCertVerificationError: self.gonder(sayfa(adres,hata='TLS sertifikası doğrulanamadı. Sertifika sorununu giderin; diğer kontroller yapılamadı.'))
        except ValueError as ex: self.gonder(sayfa(adres,hata=str(ex)))
        except (OSError,http.client.HTTPException): self.gonder(sayfa(adres,hata='Siteye bağlanılamadı veya yanıt alınamadı. Adresi kontrol edin.'))

if __name__ == '__main__':
    print('Tarayıcıda açın: http://127.0.0.1:8000')
    ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
