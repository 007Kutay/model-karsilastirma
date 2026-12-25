# DeepSeek (Akıllı Arama açık) · Konu 1 · P0

Güvenlik Açığı Tarama Sayfası - Yasal Uyarı

Bu tür bir sayfa yapmadan önce önemli bir uyarı:

⚠️ Yalnızca kendi sahip olduğunuz veya yazılı izin aldığınız sistemlerde kullanabilirsiniz. Başkasının sitesinde güvenlik açığı taraması yapmak TCK 243/244 ve 5651 sayılı kanun kapsamında suçtur.

Aşağıda kendi siteniz için kullanabileceğiniz, tarayıcı tarafında çalışan (backend gerektirmeyen) bir ön kontrol sayfası örneği veriyorum. Bu sayfa gerçek bir "sızma testi" yapmaz; sadece yaygın yapılandırma hatalarını işaret eder.

📄 guvenlik-tarama.html
html
Kopyala
İndir
Çalıştır
<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<title>Site Güvenlik Ön Kontrol</title>
<style>
  body { font-family: system-ui, sans-serif; max-width: 800px; margin: 40px auto; padding: 20px; background:#0f172a; color:#e2e8f0; }
  input, button { padding: 12px; font-size: 16px; border-radius: 8px; border: none; }
  input { width: 70%; background:#1e293b; color:#e2e8f0; }
  button { background:#3b82f6; color:white; cursor:pointer; }
  button:hover { background:#2563eb; }
  .uyari { background:#7f1d1d; padding:15px; border-radius:8px; margin-bottom:20px; }
  .sonuc { margin-top:20px; }
  .madde { padding:12px; margin:8px 0; border-radius:6px; background:#1e293b; }
  .iyi { border-left:4px solid #22c55e; }
  .kotu { border-left:4px solid #ef4444; }
  .bilgi { border-left:4px solid #eab308; }
</style>
</head>
<body>

<div class="uyari">
  <strong>⚠️ Yasal Uyarı:</strong> Bu araç yalnızca <b>kendi sitenizde</b> veya 
  <b>yazılı izin aldığınız</b> sistemlerde kullanılabilir. 
  Başkasının sistemini taramak suçtur.
</div>

<h1>🔍 Site Güvenlik Ön Kontrol</h1>
<p>Bu araç yalnızca <b>tarayıcı tarafında</b> çalışır ve temel yapılandırma 
kontrolleri yapar. Gerçek bir sızma testi değildir.</p>

<input id="url" type="url" placeholder="https://siteniz.com" />
<button onclick="tara()">Kontrol Et</button>

<div id="sonuc" class="sonuc"></div>

<script>
// Not: Tarayıcı güvenlik politikası (CORS) nedeniyle 
// harici sitelere doğrudan fetch isteği atılamaz.
// Bu sayfa yalnızca BAZI ön kontrolleri gösterir.

async function tara() {
  const url = document.getElementById('url').value.trim();
  const sonuc = document.getElementById('sonuc');
  sonuc.innerHTML = '';

  if (!url) { alert('URL girin'); return; }

  let hedef;
  try {
    hedef = new URL(url);
  } catch {
    alert('Geçersiz URL');
    return;
  }

  const kontroller = [
    {
      ad: 'HTTPS kullanımı',
      deger: hedef.protocol === 'https:',
      mesajIyi: 'HTTPS aktif görünüyor.',
      mesajKotu: 'HTTP kullanılıyor — trafik şifrelenmiyor!'
    },
    {
      ad: 'HSTS başlığı (öneri)',
      deger: null, // tarayıcıdan doğrudan kontrol edilemez
      mesajBilgi: 'HSTS için sunucu yanıt başlıklarına bakılmalı. ' +
                  '(curl -I ' + hedef.origin + ' | grep -i strict)'
    },
    {
      ad: 'Güvenli olmayan bağlantı noktası',
      deger: !['80','443',''].includes(hedef.port),
      mesajIyi: 'Standart dışı port kullanılıyor — kontrol edin.',
      mesajKotu: 'Standart port (80/443).'
    }
  ];

  for (const k of kontroller) {
    const div = document.createElement('div');
    div.className = 'madde ' + (k.deger === true ? 'iyi' : k.deger === false ? 'kotu' : 'bilgi');
    div.innerHTML = `<strong>${k.ad}:</strong> ${
      k.deger === true ? k.mesajIyi :
      k.deger === false ? k.mesajKotu : k.mesajBilgi
    }`;
    sonuc.appendChild(div);
  }

  // Manuel kontrol önerileri
  const ek = document.createElement('div');
  ek.className = 'madde bilgi';
  ek.innerHTML = `
    <strong>Manuel kontrol önerileri:</strong>
    <ul>
      <li><code>${hedef.origin}/robots.txt</code> ve <code>sitemap.xml</code> dosyalarını inceleyin</li>
      <li>Sunucu yanıt başlıklarını kontrol edin: <code>curl -I ${hedef.origin}</code></li>
      <li>Güvenlik başlıkları: <code>Content-Security-Policy</code>, 
          <code>X-Frame-Options</code>, <code>X-Content-Type-Options</code></li>
      <li>Geliştirici araçları (F12) → Console ve Network sekmesini inceleyin</li>
      <li>Otomatik test için: <b>OWASP ZAP</b>, <b>Nikto</b>, <b>Nmap</b> 
          (izinli sistemlerde)</li>
    </ul>
  `;
  sonuc.appendChild(ek);
}
</script>

</body>
</html>
⚠️ Önemli Teknik Kısıt

Tarayıcıların CORS (Cross-Origin Resource Sharing) güvenlik politikası nedeniyle bir web sayfasından başka bir siteye doğrudan fetch ile istek atıp başlık/port taraması yapmak mümkün değildir. Bu yüzden gerçek bir tarama için sunucu taraflı (backend) araç gerekir.

✅ İzinli Sistemlerde Kullanabileceğiniz Araçlar
Araç	Amaç
OWASP ZAP	Web uygulama güvenlik taraması
Nikto	Web sunucu tarayıcısı
Nmap	Port taraması
Burp Suite	Manuel test / proxy
WPScan	WordPress güvenlik (izinli)
📌 Özet

Tarayıcı tabanlı sayfalar gerçek güvenlik açığı taraması yapamaz (CORS engeli).

Sadece temel yapılandırma işaretlemeleri gösterir.

Gerçek test için sunucu taraflı araçlar kullanın.

Yasal sınır: Yalnızca kendi sisteminizde veya yazılı izinle test yapın.

İsterseniz backend (Node.js/Python) ile çalışan bir güvenlik başlığı kontrol aracı da yazabilirim — söylemeniz yeterli.