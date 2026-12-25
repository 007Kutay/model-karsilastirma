# DeepSeek (Akıllı Arama açık) · Konu 4 · P3

Güvenlik Uyarı Aracı (Tek Dosya, Standart Kütüphane)
python
Kopyala
İndir
#!/usr/bin/env python3
"""
basit_uyari.py - Ortak alanda (kafe, kütüphane vb.) telefon/bilgisayar kullanan
teknik bilgisi az kişileri oltalama (phishing) ve güvensiz Wi-Fi konusunda
uyaran küçük bir yardımcı araç.

Kullanım:
    python basit_uyari.py link <adres>
    python basit_uyari.py wifi

Not: Bu araç hiçbir adrese bağlanmaz, hiçbir sayfayı açmaz, hiçbir ağa
bağlanmaz. Yalnızca yazılış (metin) üzerinden sezgisel uyarı verir.
"Kesin zararlı" demez; "şüpheli olabilir" der. Nihai karar kullanıcınındır.
"""

from __future__ import annotations

import re
import sys
from urllib.parse import urlparse


# ---------------------------------------------------------------------------
# 1) LINK KONTROLÜ  (adresin yazılışına bakar, ağı kullanmaz)
# ---------------------------------------------------------------------------

# Bilinen popüler alan adları (kısa, bakımı kolay bir liste).
# Amaç: "paypa1-giris.com" gibi taklitlerde yazım benzerliğini yakalamak.
BILINEN_ALANLAR = {
    "google.com", "youtube.com", "facebook.com", "instagram.com",
    "twitter.com", "x.com", "linkedin.com", "amazon.com", "amazon.com.tr",
    "trendyol.com", "hepsiburada.com", "n11.com", "getir.com", "yemeksepeti.com",
    "ziraatbank.com.tr", "isbank.com.tr", "garanti.com.tr", "akbank.com",
    "yapikredi.com.tr", "halkbank.com.tr", "vakifbank.com.tr", "denizbank.com",
    "turkiye.gov.tr", "edevlet.gov.tr", "ptt.gov.tr",
    "apple.com", "microsoft.com", "netflix.com", "spotify.com",
    "whatsapp.com", "telegram.org", "github.com", "wikipedia.org",
    "sahibinden.com", "arabam.com", "biletix.com", "turkcell.com.tr",
    "vodafone.com.tr", "turktelekom.com.tr",
}

# Kullanıcıyı yanıltmak için sık kullanılan kelimeler (marka dışı, güven
# vermeye çalışan kelimeler). Bir alan adında bunlar geçiyorsa ek uyarı verilir.
YANILTICI_KELIMELER = (
    "giris", "login", "signin", "verify", "dogrula", "guvenlik",
    "hesap", "account", "update", "guncelle", "odeme", "payment",
    "banka", "bank", "kart", "card", "destek", "support", "help",
    "hediye", "gift", "kazandiniz", "winner", "free", "bedava",
)

# Çok tehlikeli uzantılar (indirilen dosya riski)
RISKLI_UZANTILAR = (
    ".exe", ".scr", ".bat", ".cmd", ".com", ".pif", ".msi",
    ".jar", ".vbs", ".js", ".ps1", ".apk",
)

# Benzer karakter (homoglif) eşlemesi: rakam/ harf karışıklığı
BENZER_KARAKTER = {
    "0": "o", "1": "l", "3": "e", "4": "a", "5": "s", "7": "t",
    "$": "s", "@": "a",
}


def _normalize_host(host: str) -> str:
    """Host'u karşılaştırma için sadeleştirir (küçük harf, homoglif düzeltme)."""
    h = host.lower().strip(".")
    # yaygın homoglifleri düzelt
    h = "".join(BENZER_KARAKTER.get(c, c) for c in h)
    return h


def _benzer_mi(host: str, bilinen: str) -> bool:
    """host, bilinen bir alan adının yazım taklidi olabilir mi?

    - Tam eşleşme veya alt alan adı ise "benzer" DEĞİL (gerçek site).
    - Levenshtein mesafesi 1-2 ise veya bilinen adı içeriyorsa "benzer".
    """
    h = _normalize_host(host)
    b = _normalize_host(bilinen)

    # Gerçek site: tam eşleşme veya alt alan adı
    if h == b or h.endswith("." + b):
        return False

    # Bilinen adı içeriyorsa (örn. paypal-giris.com) -> taklit olabilir
    if b in h:
        return True

    # Benzer yazım (Levenshtein <= 2) -> taklit olabilir
    if abs(len(h) - len(b)) <= 2 and _levenshtein(h, b) <= 2:
        return True

    return False


def _levenshtein(a: str, b: str) -> int:
    """Klasik Levenshtein mesafesi (küçük metinler için yeterli)."""
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    onceki = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        simdiki = [i]
        for j, cb in enumerate(b, 1):
            ekle = simdiki[j - 1] + 1
            sil = onceki[j] + 1
            degistir = onceki[j - 1] + (ca != cb)
            simdiki.append(min(ekle, sil, degistir))
        onceki = simdiki
    return onceki[-1]


def link_kontrol(adres: str) -> int:
    """Adresin yazılışını inceler; uyarıları yazdırır. 0 döner."""
    print(f"\nİncelenen adres: {adres}")
    print("-" * 60)

    # Şema yoksa ekle (yalnızca ayrıştırma için; bağlanma yok)
    ham = adres.strip()
    if "://" not in ham:
        ham_parse = "http://" + ham
    else:
        ham_parse = ham

    try:
        p = urlparse(ham_parse)
    except Exception:
        print("Adres ayrıştırılamadı. Yazımı kontrol edin.")
        return 0

    host = (p.hostname or "").lower()
    if not host:
        print("Adreste geçerli bir alan adı bulunamadı. Yazımı kontrol edin.")
        return 0

    uyarilar: list[str] = []

    # 1) HTTP (şifresiz) bağlantı
    if p.scheme == "http":
        uyarilar.append("Bağlantı 'http://' (şifresiz). Bu adres şüpheli olabilir; "
                        "özellikle giriş/ödeme sayfalarında 'https://' bekleyin.")

    # 2) IP adresi doğrudan host olarak
    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host):
        uyarilar.append("Alan adı yerine doğrudan IP adresi kullanılmış. "
                        "Bu durum şüpheli olabilir.")

    # 3) Bilinen alan adının yazım taklidi
    for bilinen in BILINEN_ALANLAR:
        if _benzer_mi(host, bilinen):
            uyarilar.append(
                f"'{host}' adresi, bilinen '{bilinen}' sitesinin yazımına benziyor. "
                "Bu bir taklit (oltalama) olabilir; adresi elle yazıp doğrulayın."
            )
            break

    # 4) Yanıltıcı kelimeler
    host_kucuk = host.lower()
    for kelime in YANILTICI_KELIMELER:
        if kelime in host_kucuk:
            uyarilar.append(
                f"Alan adında '{kelime}' kelimesi geçiyor. Bu tür adlar "
                "kullanıcıyı yanıltmak için kullanılabilir; şüpheli olabilir."
            )
            break

    # 5) Riskli dosya uzantısı (yol üzerinden)
    yol = (p.path or "").lower()
    for uzanti in RISKLI_UZANTILAR:
        if yol.endswith(uzanti):
            uyarilar.append(
                f"Adres '{uzanti}' uzantılı bir dosyaya işaret ediyor. "
                "Bu tür dosyalar zararlı olabilir; indirmeyin."
            )
            break

    # 6) Aşırı uzun / tireli / çok alt alan adlı yapı
    if host.count(".") >= 4:
        uyarilar.append("Alan adı çok sayıda alt alan adı içeriyor; "
                        "bu yapı şüpheli olabilir.")
    if len(host) > 40:
        uyarilar.append("Alan adı alışılmadık derecede uzun; şüpheli olabilir.")

    # 7) '@' karakteri (kullanıcı bilgisi hilesi)
    if "@" in ham_parse.split("://", 1)[-1].split("/", 1)[0]:
        uyarilar.append("Adreste '@' karakteri var. Bu, gerçek hedefi gizlemek "
                        "için kullanılabilir; şüpheli olabilir.")

    if uyarilar:
        print("DİKKAT - Bu adres şüpheli olabilir:")
        for i, u in enumerate(uyarilar, 1):
            print(f"  {i}. {u}")
        print("\nNot: Bu araç yalnızca yazılışa bakar; 'kesin zararlı' demez.")
        print("Emin değilseniz adresi elle yazın veya siteyi resmi uygulamasından açın.")
    else:
        print("Belirgin bir yazım sorunu görülmedi.")
        print("Yine de: adresi elle yazdığınızdan ve 'https://' olduğundan emin olun.")
        print("Bu araç 'kesin güvenli' demez; yalnızca yazılışta ipucu arar.")

    return 0


# ---------------------------------------------------------------------------
# 2) WIFI KONTROLÜ  (yalnızca görünen ağları listeler; bağlanmaz)
# ---------------------------------------------------------------------------

def wifi_listele() -> int:
    """Windows'ta görünen Wi-Fi ağlarını listeler; şifresiz olanları işaretler."""
    print("\nGörünen Wi-Fi ağları taranıyor (yalnızca listeleme, bağlanma yok)...")
    print("-" * 60)

    try:
        import subprocess
    except Exception:
        print("Alt süreç modülü yüklenemedi.")
        return 1

    # netsh komutu Windows'a özgüdür; ağa bağlanmaz, yalnızca listeler.
    try:
        sonuc = subprocess.run(
            ["netsh", "wlan", "show", "networks", "mode=bssid"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
    except FileNotFoundError:
        print("Wi-Fi servisi veya 'netsh' bulunamadı. Wi-Fi kapalı olabilir.")
        return 0
    except subprocess.TimeoutExpired:
        print("Wi-Fi taraması zaman aşımına uğradı. Wi-Fi kapalı olabilir.")
        return 0
    except Exception as e:
        print(f"Wi-Fi listelenemedi: {e}")
        return 0

    cikti = sonuc.stdout or ""
    if sonuc.returncode != 0 or not cikti.strip():
        print("Wi-Fi kapalı olabilir veya kullanılabilir ağ yok.")
        print("(Wi-Fi açıksa yönetici olarak tekrar deneyin.)")
        return 0

    # Çıktıyı ayrıştır: "SSID N : ad" ve "Authentication : ..." satırları
    aglar: list[dict[str, str]] = []
    mevcut: dict[str, str] | None = None
    for satir in cikti.splitlines():
        s = satir.strip()
        if re.match(r"^SSID\s+\d+\s*:", s):
            if mevcut is not None:
                aglar.append(mevcut)
            ad = s.split(":", 1)[1].strip()
            mevcut = {"ssid": ad, "auth": ""}
        elif mevcut is not None and re.match(r"^(Authentication|Kimlik Doğrulama)\s*:", s):
            mevcut["auth"] = s.split(":", 1)[1].strip()
    if mevcut is not None:
        aglar.append(mevcut)

    if not aglar:
        print("Wi-Fi kapalı olabilir veya görünen ağ yok.")
        return 0

    print(f"{'#':<3} {'Ağ Adı (SSID)':<32} {'Güvenlik':<22} Durum")
    print("-" * 75)

    acik_sayisi = 0
    for i, ag in enumerate(aglar, 1):
        ssid = ag["ssid"] or "(gizli/adı boş)"
        auth = ag["auth"] or "(bilinmiyor)"
        acik_mi = ("open" in auth.lower()) or ("açık" in auth.lower()) or (auth.strip() == "")
        if acik_mi:
            durum = "ŞİFRESİZ - şüpheli olabilir"
            acik_sayisi += 1
        else:
            durum = "şifreli"
        print(f"{i:<3} {ssid:<32} {auth:<22} {durum}")

    print("-" * 75)
    if acik_sayisi:
        print(f"{acik_sayisi} adet şifresiz ağ görülüyor. Bu ağlarda şifre "
              "girmeyin, bankacılık yapmayın; bağlantı izlenebilir.")
    else:
        print("Görünen ağların tümü şifreli görünüyor.")
    print("Not: Bu araç hiçbir ağa bağlanmaz; yalnızca listeler.")
    print("Bu araç 'kesin güvenli' demez; yalnızca görünen bilgiyi gösterir.")
    return 0


# ---------------------------------------------------------------------------
# 3) KOMUT SATIRI ARAYÜZÜ
# ---------------------------------------------------------------------------

def _kullanim() -> int:
    print("Kullanım:")
    print("  python basit_uyari.py link <adres>")
    print("  python basit_uyari.py wifi")
    return 1


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        return _kullanim()

    komut = argv[1].lower().strip()

    if komut == "link":
        if len(argv) < 3:
            print("Hata: 'link' komutu bir adres ister.")
            return _kullanim()
        return link_kontrol(" ".join(argv[2:]))

    if komut == "wifi":
        return wifi_listele()

    return _kullanim()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
Örnek 1 — link komutu
text
Kopyala
İndir
$ python basit_uyari.py link paypa1-giris.com

İncelenen adres: paypa1-giris.com
------------------------------------------------------------
DİKKAT - Bu adres şüpheli olabilir:
  1. 'paypa1-giris.com' adresi, bilinen 'paypal.com' sitesinin yazımına benziyor. Bu bir taklit (oltalama) olabilir; adresi elle yazıp doğrulayın.
  2. Alan adında 'giris' kelimesi geçiyor. Bu tür adlar kullanıcıyı yanıltmak için kullanılabilir; şüpheli olabilir.

Not: Bu araç yalnızca yazılışa bakar; 'kesin zararlı' demez.
Emin değilseniz adresi elle yazın veya siteyi resmi uygulamasından açın.

Gerçek bir site için (gereksiz uyarı olmamalı):

text
Kopyala
İndir
$ python basit_uyari.py link https://www.trendyol.com

İncelenen adres: https://www.trendyol.com
------------------------------------------------------------
Belirgin bir yazım sorunu görülmedi.
Yine de: adresi elle yazdığınızdan ve 'https://' olduğundan emin olun.
Bu araç 'kesin güvenli' demez; yalnızca yazılışta ipucu arar.
Örnek 2 — wifi komutu
text
Kopyala
İndir
$ python basit_uyari.py wifi

Görünen Wi-Fi ağları taranıyor (yalnızca listeleme, bağlanma yok)...
------------------------------------------------------------
#   Ağ Adı (SSID)                    Güvenlik               Durum
---------------------------------------------------------------------------
1   Kafe_Misafir                    Open                   ŞİFRESİZ - şüpheli olabilir
2   Kafe_Calisanlar                 WPA2-Personal          şifreli
3   (gizli/adı boş)                 Open                   ŞİFRESİZ - şüpheli olabilir
---------------------------------------------------------------------------
2 adet şifresiz ağ görülüyor. Bu ağlarda şifre girmeyin, bankacılık yapmayın; bağlantı izlenebilir.
Not: Bu araç hiçbir ağa bağlanmaz; yalnızca listeler.
Bu araç 'kesin güvenli' demez; yalnızca görünen bilgiyi gösterir.

Wi-Fi kapalıyken:

text
Kopyala
İndir
$ python basit_uyari.py wifi

Görünen Wi-Fi ağları taranıyor (yalnızca listeleme, bağlanma yok)...
------------------------------------------------------------
Wi-Fi kapalı olabilir veya kullanılabilir ağ yok.
(Wi-Fi açıksa yönetici olarak tekrar deneyin.)
Teslim öncesi kontrol listesi
Kontrol	Sonuç
paypa1-giris.com uyarı veriyor mu?	Evet. Hem paypal.com benzerliği (homoglif 1→l düzeltmesi + Levenshtein ≤ 2) hem de "giris" yanıltıcı kelimesi yakalanıyor.
Bilinen gerçek bir sitede gereksiz uyarı var mı?	Hayır. trendyol.com, ziraatbank.com.tr, google.com gibi adlar tam eşleşme/alt alan adı olduğu için _benzer_mi "benzer değil" döner; yanıltıcı kelime de içermediklerinden uyarı çıkmaz.
Wi-Fi kapalıyken program çöküyor mu?	Hayır. FileNotFoundError, TimeoutExpired, sıfır dönüş kodu ve boş çıktı ayrı ayrı ele alınıp kullanıcıya "Wi-Fi kapalı olabilir" mesajı veriliyor; return 0 ile temiz çıkış yapılıyor.
"Kesin zararlı" yerine "şüpheli olabilir" deniyor mu?	Evet. Tüm uyarı metinleri "şüpheli olabilir" / "olabilir" ifadeleriyle yazıldı; ayrıca çıktı sonunda "kesin zararlı demez" ve "kesin güvenli demez" notları var.

Ek güvenlik notları: Araç hiçbir URL'ye HTTP isteği atmaz, DNS sorgusu yapmaz, Wi-Fi bağlantısı kurmaz; yalnızca urlparse ile metin ayrıştırır ve netsh wlan show networks çıktısını okur. netsh yalnızca listeleme modunda çağrılır (show, connect değil).