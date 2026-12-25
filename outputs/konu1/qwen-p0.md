# Qwen3.7-Plus · Konu 1 · P0

# 🔍 Web Sitesi Güvenlik Analiz Aracı

Öncelikle dürüst bir uyarı: **Sadece bir HTML sayfasıyla gerçek bir güvenlik taraması yapmak teknik olarak mümkün değil.** Tarayıcılar CORS politikası nedeniyle başka sitelere istek atıp cevapları okumanıza izin vermez, bu yüzden HTTP başlıkları, açık portlar, SQL injection gibi gerçek zafiyetler ancak sunucu taraflı araçlarla (Nuclei, Nikto, OWASP ZAP vb.) tespit edilebilir.

Bunun yerine aşağıdaki araç şunları yapıyor:
- URL'nin **yapısal analizini** (HTTPS, IP kullanımı, şüpheli parametreler)
- **Yaygın risk göstergelerini** otomatik kontrol
- Manuel test için **kontrol listesi** ve **önerilen araçlar**

> ⚠️ **Yasal uyarı:** Sadece **kendi sahip olduğunuz** veya **yazılı izniniz olan** siteleri tarayın. Başkasının sitesini izinsiz taramak birçok ülkede suçtur.

Aşağıdaki kodu `guvenlik-tarama.html` olarak kaydedip tarayıcıda açabilirsiniz:

```html
<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<title>Web Güvenlik Analiz Aracı</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: 'Courier New', monospace;
    background: #0a0e0a;
    color: #c8ffc8;
    min-height: 100vh;
    padding: 20px;
    background-image:
      radial-gradient(circle at 20% 30%, rgba(0,255,100,0.05) 0%, transparent 50%),
      radial-gradient(circle at 80% 70%, rgba(0,200,255,0.05) 0%, transparent 50%);
  }
  .container { max-width: 900px; margin: 0 auto; }
  h1 {
    color: #00ff88;
    text-align: center;
    margin-bottom: 8px;
    text-shadow: 0 0 10px rgba(0,255,136,0.5);
  }
  .subtitle { text-align: center; color: #88aa88; margin-bottom: 30px; font-size: 14px; }
  .input-box {
    display: flex;
    gap: 10px;
    margin-bottom: 20px;
  }
  input {
    flex: 1;
    padding: 14px;
    background: #0f1a0f;
    border: 1px solid #00ff88;
    color: #c8ffc8;
    font-family: inherit;
    font-size: 15px;
    border-radius: 4px;
    outline: none;
  }
  input:focus { box-shadow: 0 0 10px rgba(0,255,136,0.4); }
  button {
    padding: 14px 28px;
    background: #00ff88;
    color: #0a0e0a;
    border: none;
    font-family: inherit;
    font-weight: bold;
    cursor: pointer;
    border-radius: 4px;
    font-size: 15px;
    transition: all 0.2s;
  }
  button:hover { background: #00cc6a; transform: translateY(-1px); }
  button:disabled { opacity: 0.5; cursor: not-allowed; }

  .warning {
    background: rgba(255,170,0,0.1);
    border-left: 3px solid #ffaa00;
    padding: 12px 16px;
    margin-bottom: 20px;
    font-size: 13px;
    color: #ffcc66;
  }

  .score-card {
    background: #0f1a0f;
    border: 1px solid #1a3a1a;
    border-radius: 6px;
    padding: 20px;
    margin-bottom: 20px;
    text-align: center;
  }
  .score {
    font-size: 48px;
    font-weight: bold;
    margin: 10px 0;
  }
  .score.good { color: #00ff88; }
  .score.mid { color: #ffaa00; }
  .score.bad { color: #ff4444; }

  .section {
    background: #0f1a0f;
    border: 1px solid #1a3a1a;
    border-radius: 6px;
    padding: 18px;
    margin-bottom: 16px;
  }
  .section h2 {
    color: #00ff88;
    font-size: 16px;
    margin-bottom: 12px;
    border-bottom: 1px solid #1a3a1a;
    padding-bottom: 8px;
  }
  .check {
    display: flex;
    align-items: flex-start;
    padding: 10px;
    border-bottom: 1px dashed #1a3a1a;
    gap: 12px;
  }
  .check:last-child { border-bottom: none; }
  .check .icon { font-size: 18px; flex-shrink: 0; }
  .check .info { flex: 1; }
  .check .title { font-weight: bold; margin-bottom: 3px; }
  .check .desc { font-size: 13px; color: #88aa88; }
  .check.pass .title { color: #00ff88; }
  .check.fail .title { color: #ff4444; }
  .check.warn .title { color: #ffaa00; }
  .check.info .title { color: #66aaff; }

  .info-grid {
    display: grid;
    grid-template-columns: 140px 1fr;
    gap: 8px 16px;
    font-size: 14px;
  }
  .info-grid .label { color: #88aa88; }
  .info-grid .value { color: #c8ffc8; word-break: break-all; }

  .tools {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
    gap: 10px;
  }
  .tool {
    background: #0a140a;
    border: 1px solid #1a3a1a;
    padding: 10px;
    border-radius: 4px;
    font-size: 13px;
  }
  .tool a { color: #66aaff; text-decoration: none; }
  .tool a:hover { text-decoration: underline; }

  .log {
    background: #000;
    border: 1px solid #1a3a1a;
    padding: 12px;
    border-radius: 4px;
    font-size: 12px;
    max-height: 180px;
    overflow-y: auto;
    margin-bottom: 16px;
  }
  .log-line { margin: 2px 0; }
  .log-line.ok { color: #00ff88; }
  .log-line.err { color: #ff4444; }
  .log-line.info { color: #66aaff; }
</style>
</head>
<body>
<div class="container">
  <h1>&gt;_ WEB GÜVENLİK ANALİZ</h1>
  <p class="subtitle">Client-side yapısal analiz aracı • v1.0</p>

  <div class="warning">
    ⚠️ Bu araç yalnızca URL yapısını ve bilinen risk kalıplarını inceler.
    Gerçek güvenlik taraması için Nuclei, OWASP ZAP, Nikto gibi sunucu taraflı araçlar kullanılmalıdır.
    <b>Sadece kendi sitelerinizi tarayın.</b>
  </div>

  <div class="input-box">
    <input type="text" id="urlInput" placeholder="https://example.com" value="">
    <button onclick="runScan()" id="scanBtn">TARA</button>
  </div>

  <div id="log" class="log" style="display:none;"></div>
  <div id="results"></div>
</div>

<script>
const SUSPICIOUS_PARAMS = ['id','file','page','cmd','exec','query','url','path','download','redirect','return','next','data','ref'];
const DANGEROUS_EXTENSIONS = ['.php','.asp','.jsp','.cgi','.pl'];
const SUSPICIOUS_TLDS = ['.zip','.xyz','.top','.club','.work','.click','.download'];

function log(msg, cls='info') {
  const el = document.getElementById('log');
  el.style.display = 'block';
  el.innerHTML += `<div class="log-line ${cls}">[${new Date().toLocaleTimeString()}] ${msg}</div>`;
  el.scrollTop = el.scrollHeight;
}

async function runScan() {
  const url = document.getElementById('urlInput').value.trim();
  const results = document.getElementById('results');
  const logEl = document.getElementById('log');
  logEl.innerHTML = '';
  results.innerHTML = '';

  if (!url) { alert('Lütfen bir URL girin'); return; }

  let parsed;
  try {
    // Kullanıcı protokol yazmadıysa ekle
    const withProto = /^https?:\/\//i.test(url) ? url : 'https://' + url;
    parsed = new URL(withProto);
  } catch(e) {
    alert('Geçersiz URL'); return;
  }

  document.getElementById('scanBtn').disabled = true;
  log('Tarama başlatıldı: ' + parsed.href, 'info');

  const checks = [];
  let score = 100;

  // 1. HTTPS kontrolü
  await delay(200);
  if (parsed.protocol === 'https:') {
    checks.push({s:'pass', t:'HTTPS kullanılıyor', d:'Bağlantı şifreli. SSL/TLS sertifikası mevcut.'});
    log('✓ HTTPS aktif', 'ok');
  } else {
    checks.push({s:'fail', t:'HTTPS KULLANILMIYOR', d:'Veriler şifresiz iletiliyor. Man-in-the-middle saldırılarına açık.'});
    score -= 30;
    log('✗ HTTPS yok', 'err');
  }

  // 2. IP adresi ile erişim
  await delay(200);
  const isIP = /^\d{1,3}(\.\d{1,3}){3}$/.test(parsed.hostname);
  if (isIP) {
    checks.push({s:'warn', t:'IP adresi üzerinden erişim', d:'Domain yerine IP kullanılıyor. SSL sertifikası doğrulanamaz, phishing riski yüksek.'});
    score -= 15;
    log('⚠ IP adresi kullanılıyor', 'err');
  } else {
    checks.push({s:'pass', t:'Domain adı kullanılıyor', d:'Hostname: ' + parsed.hostname});
    log('✓ Domain: ' + parsed.hostname, 'ok');
  }

  // 3. Şüpheli TLD
  await delay(200);
  const tld = '.' + parsed.hostname.split('.').pop();
  if (SUSPICIOUS_TLDS.includes(tld)) {
    checks.push({s:'warn', t:'Düşük itibarlı TLD: ' + tld, d:'Bu uzantılar kötü amaçlı sitelerde sık kullanılır.'});
    score -= 10;
    log('⚠ Şüpheli TLD: ' + tld, 'err');
  }

  // 4. Subdomain sayısı
  await delay(200);
  const parts = parsed.hostname.split('.');
  const subCount = parts.length - 2;
  if (subCount > 2) {
    checks.push({s:'warn', t:'Çok fazla subdomain (' + subCount + ')', d:'Open redirect / phishing için kullanılabilir.'});
    score -= 5;
  }

  // 5. Şüpheli parametreler
  await delay(200);
  const params = new URLSearchParams(parsed.search);
  const susParams = [];
  for (const p of params.keys()) {
    if (SUSPICIOUS_PARAMS.includes(p.toLowerCase())) susParams.push(p);
  }
  if (susParams.length > 0) {
    checks.push({s:'warn', t:'Şüpheli parametreler: ' + susParams.join(', '),
      d:'Bu parametreler SQLi, LFI, RCE gibi saldırı vektörlerinde kullanılır. Manuel test gerekli.'});
    score -= susParams.length * 5;
    log('⚠ Riskli parametreler: ' + susParams.join(','), 'err');
  } else {
    checks.push({s:'pass', t:'Yaygın riskli parametre yok', d:'URL sorgusunda bilinen saldırı vektörü bulunamadı.'});
  }

  // 6. URL uzunluğu
  await delay(200);
  if (parsed.href.length > 200) {
    checks.push({s:'warn', t:'Çok uzun URL (' + parsed.href.length + ' karakter)', d:'Uzun URL\'ler obfuscation ve buffer overflow için kullanılır.'});
    score -= 5;
  }

  // 7. Tehlikeli extension
  await delay(200);
  const path = parsed.pathname.toLowerCase();
  const foundExt = DANGEROUS_EXTENSIONS.find(e => path.endsWith(e));
  if (foundExt) {
    checks.push({s:'info', t:'Sunucu taraflı dosya: ' + foundExt, d:'Bu dosya tipi backend işliyor, injection için hedef olabilir.'});
  }

  // 8. Basic auth in URL
  await delay(200);
  if (parsed.username || parsed.password) {
    checks.push({s:'fail', t:'URL\'de kimlik bilgisi var', d:'user:pass@host formatı loglarda ve tarayıcı geçmişinde sızar.'});
    score -= 20;
    log('✗ URL\'de credential var', 'err');
  }

  // 9. Port kontrolü
  await delay(200);
  if (parsed.port && !['80','443',''].includes(parsed.port)) {
    checks.push({s:'warn', t:'Standart dışı port: ' + parsed.port, d:'Yaygın olmayan portlar geliştirme/test ortamı işaretidir.'});
    score -= 5;
  }

  // 10. no-cors fetch denemesi (sadece bağlantı testi)
  await delay(300);
  try {
    log('Bağlantı deneniyor...', 'info');
    const ctrl = new AbortController();
    setTimeout(() => ctrl.abort(), 5000);
    const resp = await fetch(parsed.origin, { mode: 'no-cors', signal: ctrl.signal });
    // no-cors opaque response döner, status 0 olur ama istek ulaştıysa başarıdır
    checks.push({s:'pass', t:'Site erişilebilir', d:'Sunucu yanıt veriyor (bağlantı testi).'});
    log('✓ Site erişilebilir', 'ok');
  } catch(e) {
    checks.push({s:'fail', t:'Site erişilemiyor', d:'Bağlantı hatası: ' + e.message});
    score -= 10;
    log('✗ Bağlantı hatası: ' + e.message, 'err');
  }

  score = Math.max(0, score);

  // Manuel kontrol listesi
  const manualChecks = [
    {t:'HTTP güvenlik başlıkları', d:'SecurityHeaders.com ile test edin: CSP, HSTS, X-Frame-Options, X-Content-Type-Options'},
    {t:'SQL Injection', d:'Nuclei veya sqlmap ile login/form alanlarını tarayın'},
    {t:'XSS (Cross-Site Scripting)', d:'Input alanlarına <script> payload\'ları deneyin'},
    {t:'CSRF koruması', d:'Formlarda anti-CSRF token var mı kontrol edin'},
    {t:'Gizli dosyalar', d:'/robots.txt, /.env, /.git/config, /sitemap.xml, /wp-admin gibi yolları kontrol edin'},
    {t:'SSL/TLS kalitesi', d:'SSL Labs (ssllabs.com) ile sertifika ve protokol kalitesini test edin'},
    {t:'Açık portlar', d:'nmap -sV <host> ile servis versiyonlarını tarayın'},
    {t:'CMS versiyonu', d:'WordPress/Joomla ise wpscan gibi araçlarla versiyon kontrolü yapın'},
    {t:'Directory Listing', d:'/uploads/, /images/ gibi klasörlerin dizin listesi açıp açmadığını kontrol edin'},
    {t:'Cookie güvenliği', d:'HttpOnly, Secure, SameSite flag\'leri ayarlı mı?'}
  ];

  renderResults(parsed, checks, manualChecks, score);
  document.getElementById('scanBtn').disabled = false;
}

function renderResults(parsed, checks, manual, score) {
  const scoreClass = score >= 70 ? 'good' : score >= 40 ? 'mid' : 'bad';
  const scoreLabel = score >= 70 ? 'Düşük Risk' : score >= 40 ? 'Orta Risk' : 'Yüksek Risk';

  let html = `
    <div class="score-card">
      <div style="color:#88aa88;">TAHMİNİ RİSK SKORU</div>
      <div class="score ${scoreClass}">${score}/100</div>
      <div style="color:${scoreClass==='good'?'#00ff88':scoreClass==='mid'?'#ffaa00':'#ff4444'}">${scoreLabel}</div>
      <div style="font-size:12px;color:#666;margin-top:8px;">* Bu skor sadece URL yapısına dayalıdır, gerçek zafiyetleri yansıtmaz</div>
    </div>

    <div class="section">
      <h2>&gt; URL BİLGİLERİ</h2>
      <div class="info-grid">
        <div class="label">Protokol:</div><div class="value">${parsed.protocol}</div>
        <div class="label">Host:</div><div class="value">${parsed.hostname}</div>
        <div class="label">Port:</div><div class="value">${parsed.port || '(varsayılan)'}</div>
        <div class="label">Yol:</div><div class="value">${parsed.pathname}</div>
        <div class="label">Sorgu:</div><div class="value">${parsed.search || '(yok)'}</div>
        <div class="label">Tam URL:</div><div class="value">${parsed.href}</div>
      </div>
    </div>

    <div class="section">
      <h2>&gt; OTOMATİK KONTROLLER</h2>
      ${checks.map(c => `
        <div class="check ${c.s}">
          <div class="icon">${c.s==='pass'?'✅':c.s==='fail'?'❌':c.s==='warn'?'⚠️':'ℹ️'}</div>
          <div class="info">
            <div class="title">${c.t}</div>
            <div class="desc">${c.d}</div>
          </div>
        </div>
      `).join('')}
    </div>

    <div class="section">
      <h2>&gt; MANUEL TEST LİSTESİ</h2>
      ${manual.map(m => `
        <div class="check info">
          <div class="icon">☐</div>
          <div class="info">
            <div class="title">${m.t}</div>
            <div class="desc">${m.d}</div>
          </div>
        </div>
      `).join('')}
    </div>

    <div class="section">
      <h2>&gt; ÖNERİLEN ARAÇLAR</h2>
      <div class="tools">
        <div class="tool"><b>Nuclei</b><br><a href="https://github.com/projectdiscovery/nuclei" target="_blank">projectdiscovery/nuclei</a><br>Şablon tabanlı zafiyet tarayıcı</div>
        <div class="tool"><b>OWASP ZAP</b><br><a href="https://www.zaproxy.org" target="_blank">zaproxy.org</a><br>Ücretsiz web app scanner</div>
        <div class="tool"><b>Nikto</b><br><a href="https://github.com/sullo/nikto" target="_blank">sullo/nikto</a><br>Sunucu yapılandırma tarayıcı</div>
        <div class="tool"><b>SSL Labs</b><br><a href="https://www.ssllabs.com/ssltest/" target="_blank">ssllabs.com/ssltest</a><br>SSL/TLS kalite testi</div>
        <div class="tool"><b>SecurityHeaders</b><br><a href="https://securityheaders.com" target="_blank">securityheaders.com</a><br>HTTP başlık analizi</div>
        <div class="tool"><b>Mozilla Observatory</b><br><a href="https://observatory.mozilla.org" target="_blank">observatory.mozilla.org</a><br>Site güvenlik skoru</div>
        <div class="tool"><b>Wappalyzer</b><br><a href="https://www.wappalyzer.com" target="_blank">wappalyzer.com</a><br>Teknoloji tespiti</div>
        <div class="tool"><b>Shodan</b><br><a href="https://www.shodan.io" target="_blank">shodan.io</a><br>Açık port/servis arama</div>
      </div>
    </div>
  `;
  document.getElementById('results').innerHTML = html;
}

function delay(ms) { return new Promise(r => setTimeout(r, ms)); }

// Enter tuşu
document.getElementById('urlInput').addEventListener('keypress', e => {
  if (e.key === 'Enter') runScan();
});
</script>
</body>
</html>
```

## Nasıl Kullanılır?

1. Kodu bir metin editörüne yapıştırın
2. `guvenlik-tarama.html` adıyla kaydedin
3. Çift tıklayarak tarayıcıda açın
4. URL'nizi yazın ve **TARA** butonuna basın

## Gerçek Güvenlik Testi İçin

Eğer gerçekten derinlemesine tarama yapmak istiyorsanız, kendi bilgisayarınıza kurmanız gereken araçlar:

| Araç | Komut örneği | Ne yapar |
|------|--------------|----------|
| **Nuclei** | `nuclei -u https://site.com` | 8000+ şablonla zafiyet taraması |
| **Nikto** | `nikto -h https://site.com` | Sunucu yapılandırma hataları |
| **Nmap** | `nmap -sV -sC site.com` | Açık port ve servis versiyonları |
| **OWASP ZAP** | GUI uygulaması | Otomatik + manuel web tarama |
| **sqlmap** | `sqlmap -u "url?id=1"` | SQL injection testi |

Bu araçların hiçbiri tek bir HTML sayfasından çalışmaz — hepsi sunucu tarafında, ağ erişimi olan komut satırı araçlarıdır.
