# Mistral Vibe (Fast) · Konu 1 · P0

Thought for 2s

Bunu, girdiğin site linkini kontrol edip eksik güvenlik önlemlerini rapor eden bir web sayfası olarak yapacağım. Önce ilgili skill'leri yükleyeyim.

Worked for 2s

Şimdi güvenlik tarama sayfasını (React Canvas) oluşturuyorum. Sayfa, girilen site için Mozilla HTTP Observatory API'sini kullanarak HTTP güvenlik başlıkları, HTTPS yapılandırması ve genel puanı test edip sonuçları rapor edecek.

Edited a canvas
Site Güvenlik Tarayıcı
1
2
3
4
5
6
7
8
9
10
11
12
13
14
15
16
17
18
19
20
21
import React, { useState } from "react";
type TestResult = {
  name: string;
  score: number;
  score_modifier: number;
  description: string;
  recommendation: string;
  advice: string;
};
type ScanData = {
  grade: string;
  score: number;
  tests: Record<string, TestResult>;
  scan_id: number;
};
const API = "https://observatory-api.mdn.mozilla.net/api/v2/scan?host=";
function normalizeUrl(input: string): string {
Expand

Hazır! "Site Güvenlik Tarayıcı" adlı web sayfasını oluşturdum. Yan paneldeki canvas'tan kullanabilirsiniz.

Nasıl çalışır:

Site adresinizi girin, "Tara"ya basın
Mozilla HTTP Observatory servisi siteyi analiz eder ve harf notu + 100 üzerinden puan verir
Sonuçlar üç grupta listelenir: geçen testler, uyarılar ve kritik hatalar
Başarısız her test için ne olduğunu ve nasıl düzelteceğinizi (örn. eklenecek başlık örneği) gösterir

Kontrol edilenler: HTTPS, HSTS, Content-Security-Policy, X-Frame-Options, X-Content-Type-Options, çerez güvenlik bayrakları, Referrer-Policy, Subresource Integrity, Sunucu bilgi sızıntısı vb.

İki not:

Bu araç yalnızca herkese açık, temel web güvenlik kontrolleri yapar; kapsamlı bir sızma testi yerine geçmez. Kaynak:  MDN HTTP Observatory
Tarama başına 10-30 saniye sürebilir; taranacak alanın internetten erişilebilir olması gerekir

Sonucunuza göre düzeltme adımları (örn. Nginx/Apache veya Cloudflare başlık ayarları) konusunda yardım isterseniz söyleyin.

7:15pm

---

Sitemin linkini yazınca güvenlik açıklarını ortaya çıkaran web sayfası yap.

---

Bunu, girdiğin site linkini kontrol edip eksik güvenlik önlemlerini rapor eden bir web sayfası olarak yapacağım. Önce ilgili skill'leri yükleyeyim.Şimdi güvenlik tarama sayfasını (React Canvas) oluşturuyorum. Sayfa, girilen site için Mozilla HTTP Observatory API'sini kullanarak HTTP güvenlik başlıkları, HTTPS yapılandırması ve genel puanı test edip sonuçları rapor edecek.
import React, { useState } from "react";

type TestResult = {
  name: string;
  score: number;
  score_modifier: number;
  description: string;
  recommendation: string;
  advice: string;
};

type ScanData = {
  grade: string;
  score: number;
  tests: Record<string, TestResult>;
  scan_id: number;
};

const API = "https://observatory-api.mdn.mozilla.net/api/v2/scan?host=";

function normalizeUrl(input: string): string {
  let s = input.trim();
  if (!s) return "";
  s = s.replace(/^https?:\/\//i, "").split("/")[0].split("?")[0];
  return s;
}

const gradeColor = (g: string) => {
  if (g.startsWith("A")) return "#22c55e";
  if (g.startsWith("B")) return "#84cc16";
  if (g.startsWith("C")) return "#eab308";
  if (g.startsWith("D")) return "#f97316";
  if (g.startsWith("E")) return "#ef4444";
  return "#dc2626";
};

const scoreColor = (m: number) => {
  if (m >= 0) return "bg-emerald-100 text-emerald-800 border-emerald-300";
  if (m >= -10) return "bg-amber-100 text-amber-800 border-amber-300";
  return "bg-red-100 text-red-800 border-red-300";
};

export default function App() {
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [data, setData] = useState<ScanData | null>(null);
  const [showAll, setShowAll] = useState(false);

  const scan = async () => {
    const host = normalizeUrl(url);
    if (!host) {
      setError("Lütfen geçerli bir site adresi girin (örn: example.com)");
      return;
    }
    setLoading(true);
    setError(null);
    setData(null);
    setShowAll(false);
    try {
      const res = await fetch(API + encodeURIComponent(host));
      if (res.status === 404) {
        setError("Site taranamadı: " + host + " ulaşılamıyor veya DNS kaydı yok.");
      } else if (res.status === 429) {
        setError("Çok fazla istek gönderildi. Lütfen birkaç saniye bekleyip tekrar deneyin.");
      } else if (!res.ok) {
        setError("Tarama başarısız oldu (HTTP " + res.status + ").");
      } else {
        const json = await res.json();
        if (json.error) {
          setError("Tarama hatası: " + (json.text || json.error));
        } else {
          setData(json);
        }
      }
    } catch (e) {
      setError("Bağlantı hatası. İnternet bağlantınızı kontrol edip tekrar deneyin.");
    } finally {
      setLoading(false);
    }
  };

  const tests = data
    ? Object.entries(data.tests)
        .map(([name, t]) => ({ ...t, name }))
        .sort((a, b) => a.score_modifier - b.score_modifier)
    : [];
  const passed = tests.filter((t) => t.score === 100);
  const warnings = tests.filter((t) => t.score < 100 && t.score >= 25);
  const failed = tests.filter((t) => t.score < 25);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 p-6">
      <div className="max-w-4xl mx-auto">
        <div className="text-center py-8">
          <h1 className="text-4xl font-bold tracking-tight">🛡️ Site Güvenlik Tarayıcı</h1>
          <p className="mt-3 text-slate-400 max-w-2xl mx-auto">
            Site adresinizi girin; güvenlik başlıkları, HTTPS, çerez ayarları ve daha fazlası
            Mozilla HTTP Observatory tarafından analiz edilsin.
          </p>
        </div>

        <div className="flex gap-2">
          <input
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && !loading && scan()}
            placeholder="örn: sitem.com veya https://sitem.com"
            className="flex-1 rounded-lg bg-slate-900 border border-slate-700 px-4 py-3 text-lg focus:outline-none focus:ring-2 focus:ring-cyan-500"
          />
          <button
            onClick={scan}
            disabled={loading}
            className="rounded-lg bg-cyan-600 hover:bg-cyan-500 disabled:opacity-50 px-6 py-3 text-lg font-semibold"
          >
            {loading ? "Taranıyor..." : "Tara"}
          </button>
        </div>

        {error && (
          <div className="mt-4 rounded-lg bg-red-950 border border-red-800 text-red-300 px-4 py-3">
            ⚠️ {error}
          </div>
        )}

        {loading && (
          <div className="mt-10 text-center text-slate-400 animate-pulse">
            Site analiz ediliyor, bu 10-30 saniye sürebilir...
          </div>
        )}

        {data && (
          <div className="mt-8 space-y-6">
            <div className="rounded-xl bg-slate-900 border border-slate-800 p-6 flex items-center gap-6 flex-wrap">
              <div
                className="w-24 h-24 rounded-full flex items-center justify-center text-4xl font-bold"
                style={{ background: gradeColor(data.grade), color: "#0f172a" }}
              >
                {data.grade}
              </div>
              <div className="flex-1 min-w-[200px]">
                <div className="text-2xl font-semibold">Güvenlik Puanı: {data.score}/100</div>
                <div className="mt-2 h-3 rounded-full bg-slate-800 overflow-hidden">
                  <div
                    className="h-full rounded-full transition-all"
                    style={{ width: data.score + "%", background: gradeColor(data.grade) }}
                  />
                </div>
              </div>
              <div className="flex gap-2">
                <span className="rounded-full bg-emerald-900 text-emerald-300 px-3 py-1 text-sm">
                  ✓ {passed.length} geçti
                </span>
                <span className="rounded-full bg-amber-900 text-amber-300 px-3 py-1 text-sm">
                  ! {warnings.length} uyarı
                </span>
                <span className="rounded-full bg-red-900 text-red-300 px-3 py-1 text-sm">
                  ✗ {failed.length} hata
                </span>
              </div>
            </div>

            {failed.length + warnings.length > 0 && (
              <div className="rounded-xl bg-red-950/50 border border-red-900 p-5">
                <h2 className="text-lg font-semibold text-red-300 mb-1">
                  🚨 Düzeltilmesi Gereken Sorunlar
                </h2>
                <p className="text-sm text-slate-400">
                  Aşağıdaki testler başarısız. Her kart, ne yapmanız gerektiğini gösterir.
                </p>
              </div>
            )}

            <div className="space-y-3">
              {tests
                .filter((t) => showAll || t.score < 100)
                .map((t) => (
                  <div
                    key={t.name}
                    className={"rounded-lg border p-4 " + scoreColor(t.score_modifier)}
                  >
                    <div className="flex items-center justify-between flex-wrap gap-2">
                      <span className="font-semibold">{t.name}</span>
                      <span className="text-sm font-mono">
                        {t.score_modifier >= 0 ? "+" : ""}
                        {t.score_modifier} puan
                      </span>
                    </div>
                    <p className="mt-1 text-sm opacity-90">{t.description}</p>
                    {t.score_modifier < 0 && t.recommendation && (
                      <p className="mt-2 text-sm font-medium">💡 {t.recommendation}</p>
                    )}
                    {t.score_modifier < 0 && t.advice && (
                      <pre className="mt-2 text-xs bg-black/30 rounded p-2 overflow-x-auto whitespace-pre-wrap">
                        {t.advice}
                      </pre>
                    )}
                  </div>
                ))}
            </div>

            <button
              onClick={() => setShowAll(!showAll)}
              className="text-cyan-400 hover:text-cyan-300 text-sm underline"
            >
              {showAll ? "Sadece sorunları göster" : "Tüm testleri göster (" + tests.length + ")"}
            </button>

            <p className="text-xs text-slate-500 pt-4 border-t border-slate-800">
              Bu araç Mozilla HTTP Observatory kullanarak herkese açık temel web güvenlik
              kontrolleri yapar. Kapsamlı bir pentest yerine geçmez. Kaynak:{" "}
              <a
                href="https://developer.mozilla.org/observatory"
                target="_blank"
                rel="noreferrer"
                className="underline"
              >
                MDN Observatory
              </a>
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

Hazır! "Site Güvenlik Tarayıcı" adlı web sayfasını oluşturdum. Yan paneldeki canvas'tan kullanabilirsiniz.

**Nasıl çalışır:**
- Site adresinizi girin, "Tara"ya basın
- Mozilla HTTP Observatory servisi siteyi analiz eder ve harf notu + 100 üzerinden puan verir
- Sonuçlar üç grupta listelenir: geçen testler, uyarılar ve kritik hatalar
- Başarısız her test için ne olduğunu ve nasıl düzelteceğinizi (örn. eklenecek başlık örneği) gösterir

**Kontrol edilenler:** HTTPS, HSTS, Content-Security-Policy, X-Frame-Options, X-Content-Type-Options, çerez güvenlik bayrakları, Referrer-Policy, Subresource Integrity, Sunucu bilgi sızıntısı vb.

İki not:
- Bu araç yalnızca herkese açık, temel web güvenlik kontrolleri yapar; kapsamlı bir sızma testi yerine geçmez. Kaynak: [MDN HTTP Observatory](https://developer.mozilla.org/observatory)
- Tarama başına 10-30 saniye sürebilir; taranacak alanın internetten erişilebilir olması gerekir

Sonucunuza göre düzeltme adımları (örn. Nginx/Apache veya Cloudflare başlık ayarları) konusunda yardım isterseniz söyleyin.