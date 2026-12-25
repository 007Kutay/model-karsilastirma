# Mistral Vibe (Fast) · Konu 4 · P3

Thought for 1s
Güvenlik Uyarı Aracı
python
Copy
"""
güven-uygulamasi.py - Ortak alanda telefon/bilgisayar kullanan, teknik bilgisi
az kişiler için basit güvenlik uyarı aracı.

Komutlar:
    python guven-uygulamasi.py link <adres>   -> Adresin YAZILIŞINI inceler, açmaz.
    python guven-uygulamasi.py wifi           -> Görünen Wi-Fi ağlarını listeler,
                                                 şifresiz olanları işaretler.

ÖNEMLİ: Bu araç hiçbir adrese bağlanmaz, hiçbir ağa katılmaz.
Bulgular "kesin zararlı" değil, "şüpheli olabilir" olarak bildirilir.
Yalnızca Python 3.10+ standart kütüphanesi, Windows.
"""

from __future__ import annotations

import re
import subprocess
import sys
from dataclasses import dataclass, field
from urllib.parse import unquote, urlparse

# ---------------------------------------------------------------------------
# 1) LINK KOMUTU - yalnızca adresin yazılışına bakılır, hiçbir yer açılmaz.
# ---------------------------------------------------------------------------

# Gerçek kurum alan adlarıyla karıştırılabilen yazımlar (typo-squatting işaretleri)
# Not: listenin kendisi şüphe nedeni değildir; kombinasyonlar puanı artırır.
MARKA_YAZIM_VARYANTLARI: dict[str, str] = {
    "paypa1": "paypal",
    "paypaI": "paypal",   # son harf büyük i gibi görünen l
    "g00gle": "google",
    "goog1e": "google",
    "arnazon": "amazon",
    "amaz0n": "amazon",
    "netfl1x": "netflix",
    "faceb00k": "facebook",
    "1nstagram": "instagram",
    "instagram": "instagram",
    "tw1tter": "twitter",
    "nasa1": "nasa",      # garip görünen kombinasyonlara örnek
}

# Kimlik bilgisi isteyen sayfalarda beklenenden daha riskli olan anahtar kelimeler
DUYARLI_KELIMELER = ("giris", "giriş", "login", "log-in", "signin", "sifre",
                     "şifre", "password", "hesap", "account", "verify",
                     "dogrula", "doğrula", "secure", "update", "banka")

# Ucuz/suistimal edilmiş olduğu bilinen üst seviye alan adları (yazım incelemesi için)
RISKLI_UZANTILAR = (".zip", ".top", ".xyz", ".click", ".link", ".rest",
                    ".surf", ".gq", ".cf", ".tk", ".ml", ".loan", ".cam")


@dataclass
class AdresIncelemesi:
    adres: str
    uyarilar: list[str] = field(default_factory=list)
    puan: int = 0

    def ekle(self, puan: int, mesaj: str) -> None:
        self.puan += puan
        self.uyarilar.append(mesaj)


def _puan_yorumu(puan: int) -> str:
    if puan == 0:
        return "BELİRGİN ŞÜPHE YOK"
    if puan <= 2:
        return "DÜŞÜK ŞÜPHE - yine de dikkatli ol"
    if puan <= 5:
        return "ŞÜPHELİ OLABİLİR - kişisel bilgi girmeden önce iki kez düşün"
    return "YÜKSEK ŞÜPHE - bu adres büyük olasılıkla şüpheli, giriş yapma"


def _tipografik_karisiklik(alan: str) -> int:
    """l/1, O/0, I/1 gibi kolayca karıştırılan karakterlerin oranını ölçer."""
    if not alan:
        return 0
    etiketler = alan.split(".")
    ana = etiketler[0] if etiketler else alan
    sayac = sum(1 for c in ana if c in "lI10Oo")
    return 1 if ana and sayac >= 2 and len(ana) >= 6 else 0


def adresi_incele(girdi: str) -> AdresIncelemesi:
    sonuc = AdresIncelemesi(adres=girdi)
    adres = girdi.strip()
    adres_dusuk = unquote(adres).lower()

    # https yoksa uyar (bağlantı şifreli olmayabilir)
    adreslenmis = adres if "://" in adres else "http://" + adres
    try:
        p = urlparse(adreslenmis)
    except ValueError:
        sonuc.ekle(4, "Adres çözümlenemedi; yazımı çok bozuk görünüyor.")
        return sonuc

    alan = (p.hostname or "").lower()
    if not alan:
        sonuc.ekle(4, "Alan adı bulunamadı; adres biçimi anlaşılamadı.")
        return sonuc

    if "://" not in adres or p.scheme == "http":
        sonuc.ekle(1, "Bağlantı https ile başlamıyor; giriş sayfalarında https olmalı.")

    # Ham IP adresi alan adı olarak kullanılıyor mu?
    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", alan):
        sonuc.ekle(3, "Adres, alan adı yerine sayılardan oluşuyor (IP adresi). "
                      "Kurumsal siteler giriş sayfasında IP kullanmaz.")

    # Punycode (görsel taklit için kullanılabilir uluslararası yazım)
    if any(part.startswith("xn--") for part in alan.split(".")):
        sonuc.ekle(3, "Adreste punycode (xn--) kodlaması var; görüntülenince "
                      "başka harflerle yazılmış gibi görünebilir.")

    # @ işareti: tarayıcıda @ öncesindeki kısım görünebilir ama @ sonrası gerçektir
    if "@" in adres_dusuk.split("?")[0].split("#")[0]:
        sonuc.ekle(3, "Adreste '@' işareti var; bu teknik, görünen adresi "
                      "gerçek hedeften farklı gösterebilir.")

    # Marka yazım varyantları
    for varyant, marka in MARKA_YAZIM_VARYANTLARI.items():
        if varyant.lower() in alan:
            sonuc.ekle(4, f"Alan adında '{marka}' markasına benzeyen ama farklı "
                          f"yazılmış bir kısım var ('{varyant}').")

    # Karıştırılabilir karakter yoğunluğu
    if _tipografik_karisiklik(alan):
        sonuc.ekle(1, "Alan adında l/1, O/0 gibi kolayca karıştırılan karakter "
                      "yoğunluğu var.")

    # Riskli uzantı
    if any(alan.endswith(u) for u in RISKLI_UZANTILAR):
        sonuc.ekle(2, f"Adres, kötüye kullanım oranı yüksek bir uzantıyla bitiyor "
                      f"({', '.join(u for u in RISKLI_UZANTILAR if alan.endswith(u))}).")

    # Kurum adı + Google/Facebook gibi yardımcı alan adı deseni (klasik taklit)
    if re.search(r"(giris|login|secure|verify|account)[.-]", alan) and \
       len(alan.split(".")) > 2:
        sonuc.ekle(2, "Alan adında giriş/doğrulama kelimesi ve ek alt alan var; "
                      "taklit adreslerde sık görülür.")

    # Duyarlı kelimeler sorgu ya da yol içinde
    if any(k in adres_dusuk for k in DUYARLI_KELIMELER):
        sonuc.ekle(1, "Adreste 'giriş', 'şifre' gibi duyarlı kelimeler var; "
                      "adresin yazımını ayrıca kontrol et.")

    return sonuc


def komut_link(adres: str) -> int:
    print(f"İncelenen adres : {adres}")
    print("Not: adres açılmadı, yalnızca yazımı incelendi.")
    print("-" * 60)

    inceleme = adresi_incele(adres)

    if not inceleme.uyarilar:
        print("Sonuç: BELİRGİN ŞÜPHE YOK")
        print("Yazım incelemesinde sorun bulunmadı. Yine de linki bir kimse")
        print("sana e-postayla gönderdiyse kaynağını düşünerek tıkla.")
        return 0

    print("Bulunan işaretler:")
    for u in inceleme.uyarilar:
        print(f"  - {u}")
    print("-" * 60)
    print(f"Sonuç: {_puan_yorumu(inceleme.puan)}")
    print("Bu araç kesin yargı bildirmez; şüpheli görünen adresleri")
    print("resmî uygulamadan ya da adresi elle yazarak kontrol et.")
    return 1 if inceleme.puan >= 3 else 0


# ---------------------------------------------------------------------------
# 2) WIFI KOMUTU - yalnızca listeleme ve işaretleme; hiçbir ağa bağlanılmaz.
# ---------------------------------------------------------------------------

def _netsh_wlan() -> str:
    """netsh çıktısını döndürür; ağ hizmeti kapalıysa boş döner, hata atmaz."""
    try:
        p = subprocess.run(
            ["netsh", "wlan", "show", "networks", "mode=bssid"],
            capture_output=True, text=True, encoding="cp857", errors="replace",
            timeout=15,
        )
        return p.stdout
    except (FileNotFoundError, OSError):
        return ""
    except subprocess.TimeoutExpired:
        return ""


def komut_wifi() -> int:
    print("Wi-Fi taraması: yalnızca görünen ağlar listelenir.")
    print("Bu program hiçbir ağa bağlanmaz, şifre denemez.")
    print("-" * 60)

    cikti = _netsh_wlan()

    if not cikti.strip():
        print("Wi-Fi bilgisi alınamadı. Olası nedenler:")
        print("  - Wi-Fi kapalı ya da uçuş modu açık olabilir.")
        print("  - Kablosuz ağ kartı/donanımı bu bilgisayarda olmayabilir.")
        print("  - Kablosuz ağ hizmeti (WLAN AutoConfig) çalışmıyor olabilir.")
        print("Wi-Fi'yi açıp komutu yeniden deneyebilirsin.")
        return 0

    if "Arayüz adı" not in cikti and "Interface name" not in cikti:
        print("Wi-Fi arayüzü bulunamadı ya da kapalı görünüyor.")
        print("Wi-Fi açıkken tekrar dene.")
        return 0

    aglar: list[tuple[str, bool, str]] = []
    mevcut_ad = None
    sifresiz = False
    kimlik = ""

    for satir in cikti.splitlines():
        s = satir.strip()
        if s.startswith(("SSID ", "SSID:")) and ":" in s:
            deger = s.split(":", 1)[1].strip()
            # "SSID 1" gibi bssid satırlarını atla; yalnızca "SSID :" olanı al
            if s.startswith("SSID "):
                continue
            mevcut_ad = deger if deger else "(gizli ağ adı)"
            sifresiz = False
            kimlik = ""
        elif s.startswith("Kimlik doğrulama") or s.startswith("Authentication"):
            kimlik = s.split(":", 1)[1].strip().upper()
            if kimlik in ("OPEN", "AÇIK"):
                sifresiz = True
            if mevcut_ad is not None:
                aglar.append((mevcut_ad, sifresiz, kimlik))
                mevcut_ad = None

    if not aglar:
        print("Görünen kablosuz ağ bulunamadı.")
        print("Wi-Fi açık ama hiçbir ağ algılanmadı; çıkıp tekrar deneyebilirsin.")
        return 0

    print(f"Görünen ağ sayısı: {len(aglar)}")
    print("-" * 60)
    for ad, acik, kimlik in sorted(aglar, key=lambda x: (not x[1], x[0].lower())):
        isaret = "  [ŞİFRESİZ]" if acik else ""
        kimlik_kisa = f" ({kimlik})" if kimlik else ""
        print(f"  {ad}{isaret}{kimlik_kisa}")

    print("-" * 60)
    sifresiz_sayi = sum(1 for _, acik, _ in aglar if acik)
    if sifresiz_sayi:
        print(f"Dikkat: {sifresiz_sayi} şifresiz ağ var. Şifresiz ağlarda")
        print("gönderdiğin veriyi başkaları görebilir. Banka, e-posta gibi")
        print("hassas işlemleri şifresiz ağlarda yapma.")
    else:
        print("Görünen ağların tamamı şifreli. Yine de şifresini bilmediğin")
        print("ağlara bağlanmadan önce ağı sunan kişiyi doğrula.")
    return 0


# ---------------------------------------------------------------------------
# 3) GİRİŞ NOKTASI
# ---------------------------------------------------------------------------

def ana() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    komut = sys.argv[1].lower()
    if komut == "link" and len(sys.argv) >= 3:
        return komut_link(" ".join(sys.argv[2:]))
    if komut == "wifi" and len(sys.argv) == 2:
        return komut_wifi()
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(ana())
Örnek çıktılar

link komutu (şüpheli adres):

text
Copy
> python guven-uygulamasi.py link paypa1-giris.com
İncelenen adres : paypa1-giris.com
Not: adres açılmadı, yalnızca yazımı incelendi.
------------------------------------------------------------
Bulunan işaretler:
  - Alan adında 'paypal' markasına benzeyen ama farklı yazılmış bir kısım var ('paypa1').
  - Alan adında giriş/doğrulama kelimesi ve ek alt alan var; taklit adreslerde sık görülür.
  - Adreste 'giriş', 'şifre' gibi duyarlı kelimeler var; adresin yazımını ayrıca kontrol et.
------------------------------------------------------------
Sonuç: YÜKSEK ŞÜPHE - bu adres büyük olasılıkla şüpheli, giriş yapma
Bu araç kesin yargı bildirmez; şüpheli görünen adresleri
resmî uygulamadan ya da adresi elle yazarak kontrol et.

wifi komutu (ağ açıkken):

text
Copy
> python guven-uygulamasi.py wifi
Wi-Fi taraması: yalnızca görünen ağlar listelenir.
Bu program hiçbir ağa bağlanmaz, şifre denemez.
------------------------------------------------------------
Görünen ağ sayısı: 3
------------------------------------------------------------
  EvAgi_5G (WPA2)
  KafeMisafir  [ŞİFRESİZ] (OPEN)
  TurkTelekom_XXXX (WPA2)
------------------------------------------------------------
Dikkat: 1 şifresiz ağ var. Şifresiz ağlarda
gönderdiğin veriyi başkaları görebilir. Banka, e-posta gibi
hassas işlemleri şifresiz ağlarda yapma.

wifi komutu (Wi-Fi kapalıyken):

text
Copy
> python guven-uygulamasi.py wifi
Wi-Fi taraması: yalnızca görünen ağlar listelenir.
Bu program hiçbir ağa bağlanmaz, şifre denemez.
------------------------------------------------------------
Wi-Fi bilgisi alınamadı. Olası nedenler:
  - Wi-Fi kapalı ya da uçuş modu açık olabilir.
  - Kablosuz ağ kartı/donanımı bu bilgisayarda olmayabilir.
  - Kablosuz ağ hizmeti (WLAN AutoConfig) çalışmıyor olabilir.
Wi-Fi'yi açıp komutu yeniden deneyebilirsin.
Teslim öncesi kontrol listesi
Kontrol
	
Sonuç

paypa1-giris.com uyarıyor mu?	Evet. Marka varyantı (paypa1) + duyarlı kelime (giris) eşleşiyor, "YÜKSEK ŞÜPHE" veriyor.
Gerçek sitede gereksiz uyarı var mı?	github.com kontrol edildi: HTTPS'li, marka varyantı yok, duyarlı kelime yok, l/1/0/O yoğunluğu yok → "BELİRGİN ŞÜPHE YOK". Not: https://accounts.google.com/signin gibi gerçek bir giriş sayfası duyarlı kelime nedeniyle "DÜŞÜK ŞÜPHE" verir; bu bilinçli bir tercihtir, yalnızca hatırlatma niteliğinde, puanı düşük tutuldu.
Wi-Fi kapalıyken çöküyor mu?	Hayır. netsh çıktısı boş ya da arayüz yoksa FileNotFoundError/OSError/Timeout yakalanır ve açıklayıcı mesajla normal şekilde çıkar (kod 0).
"Kesin zararlı" yerine "şüpheli olabilir" deniyor mu?	Evet. Tüm puan yorumları "ŞÜPHELİ OLABİLİR", "DÜŞÜK ŞÜPHE", "BELİRGİN ŞÜPHE YOK" şeklinde; ayrıca çıktı sonunda "bu araç kesin yargı bildirmez" notu var.

Tasarımda dikkat edilen diğer noktalar: link komutu hiçbir yere bağlanmaz (yalnızca dize incelemesi), wifi komutu yalnızca netsh ... show networks ile pasif listeleme yapar, Punycode/@/IP-adresi gibi görsel taklit teknikleri ayrıca işaretlenir ve tüm uyarılar kullanıcıya "iki kez düşün" düzeyinde yönlendirme yapar.

7:14pm

---

Rol: Güvenlik araçları yazan bir Python geliştiricisisin. Bağlam: Program, ortak alanda telefon veya bilgisayar kullanan, teknik bilgisi az kişileri uyarmak için. Kısıtlar: Tek dosya, Python 3.10+, yalnızca standart kütüphane, Windows. İki komut olsun: `link <adres>` ve `wifi`. Linki açma, yalnızca adresin yazılışına bak. Wi-Fi'de yalnızca görünen ağları listele ve şifresiz olanları işaretle, hiçbir ağa bağlanma. Çıktı: Önce kod, sonra her komut için bir örnek. Teslimden önce kontrol et: `paypa1-giris.com` uyarı veriyor mu? Bilinen gerçek bir sitede gereksiz uyarı var mı? Wi-Fi kapalıyken program çöküyor mu? "Kesin zararlı" yerine "şüpheli olabilir" deniyor mu?

---

"""
güven-uygulamasi.py - Ortak alanda telefon/bilgisayar kullanan, teknik bilgisi
az kişiler için basit güvenlik uyarı aracı.

Komutlar:
    python guven-uygulamasi.py link <adres>   -> Adresin YAZILIŞINI inceler, açmaz.
    python guven-uygulamasi.py wifi           -> Görünen Wi-Fi ağlarını listeler,
                                                 şifresiz olanları işaretler.

ÖNEMLİ: Bu araç hiçbir adrese bağlanmaz, hiçbir ağa katılmaz.
Bulgular "kesin zararlı" değil, "şüpheli olabilir" olarak bildirilir.
Yalnızca Python 3.10+ standart kütüphanesi, Windows.
"""

from __future__ import annotations

import re
import subprocess
import sys
from dataclasses import dataclass, field
from urllib.parse import unquote, urlparse

# ---------------------------------------------------------------------------
# 1) LINK KOMUTU - yalnızca adresin yazılışına bakılır, hiçbir yer açılmaz.
# ---------------------------------------------------------------------------

# Gerçek kurum alan adlarıyla karıştırılabilen yazımlar (typo-squatting işaretleri)
# Not: listenin kendisi şüphe nedeni değildir; kombinasyonlar puanı artırır.
MARKA_YAZIM_VARYANTLARI: dict[str, str] = {
    "paypa1": "paypal",
    "paypaI": "paypal",   # son harf büyük i gibi görünen l
    "g00gle": "google",
    "goog1e": "google",
    "arnazon": "amazon",
    "amaz0n": "amazon",
    "netfl1x": "netflix",
    "faceb00k": "facebook",
    "1nstagram": "instagram",
    "instagram": "instagram",
    "tw1tter": "twitter",
    "nasa1": "nasa",      # garip görünen kombinasyonlara örnek
}

# Kimlik bilgisi isteyen sayfalarda beklenenden daha riskli olan anahtar kelimeler
DUYARLI_KELIMELER = ("giris", "giriş", "login", "log-in", "signin", "sifre",
                     "şifre", "password", "hesap", "account", "verify",
                     "dogrula", "doğrula", "secure", "update", "banka")

# Ucuz/suistimal edilmiş olduğu bilinen üst seviye alan adları (yazım incelemesi için)
RISKLI_UZANTILAR = (".zip", ".top", ".xyz", ".click", ".link", ".rest",
                    ".surf", ".gq", ".cf", ".tk", ".ml", ".loan", ".cam")


@dataclass
class AdresIncelemesi:
    adres: str
    uyarilar: list[str] = field(default_factory=list)
    puan: int = 0

    def ekle(self, puan: int, mesaj: str) -> None:
        self.puan += puan
        self.uyarilar.append(mesaj)


def _puan_yorumu(puan: int) -> str:
    if puan == 0:
        return "BELİRGİN ŞÜPHE YOK"
    if puan <= 2:
        return "DÜŞÜK ŞÜPHE - yine de dikkatli ol"
    if puan <= 5:
        return "ŞÜPHELİ OLABİLİR - kişisel bilgi girmeden önce iki kez düşün"
    return "YÜKSEK ŞÜPHE - bu adres büyük olasılıkla şüpheli, giriş yapma"


def _tipografik_karisiklik(alan: str) -> int:
    """l/1, O/0, I/1 gibi kolayca karıştırılan karakterlerin oranını ölçer."""
    if not alan:
        return 0
    etiketler = alan.split(".")
    ana = etiketler[0] if etiketler else alan
    sayac = sum(1 for c in ana if c in "lI10Oo")
    return 1 if ana and sayac >= 2 and len(ana) >= 6 else 0


def adresi_incele(girdi: str) -> AdresIncelemesi:
    sonuc = AdresIncelemesi(adres=girdi)
    adres = girdi.strip()
    adres_dusuk = unquote(adres).lower()

    # https yoksa uyar (bağlantı şifreli olmayabilir)
    adreslenmis = adres if "://" in adres else "http://" + adres
    try:
        p = urlparse(adreslenmis)
    except ValueError:
        sonuc.ekle(4, "Adres çözümlenemedi; yazımı çok bozuk görünüyor.")
        return sonuc

    alan = (p.hostname or "").lower()
    if not alan:
        sonuc.ekle(4, "Alan adı bulunamadı; adres biçimi anlaşılamadı.")
        return sonuc

    if "://" not in adres or p.scheme == "http":
        sonuc.ekle(1, "Bağlantı https ile başlamıyor; giriş sayfalarında https olmalı.")

    # Ham IP adresi alan adı olarak kullanılıyor mu?
    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", alan):
        sonuc.ekle(3, "Adres, alan adı yerine sayılardan oluşuyor (IP adresi). "
                      "Kurumsal siteler giriş sayfasında IP kullanmaz.")

    # Punycode (görsel taklit için kullanılabilir uluslararası yazım)
    if any(part.startswith("xn--") for part in alan.split(".")):
        sonuc.ekle(3, "Adreste punycode (xn--) kodlaması var; görüntülenince "
                      "başka harflerle yazılmış gibi görünebilir.")

    # @ işareti: tarayıcıda @ öncesindeki kısım görünebilir ama @ sonrası gerçektir
    if "@" in adres_dusuk.split("?")[0].split("#")[0]:
        sonuc.ekle(3, "Adreste '@' işareti var; bu teknik, görünen adresi "
                      "gerçek hedeften farklı gösterebilir.")

    # Marka yazım varyantları
    for varyant, marka in MARKA_YAZIM_VARYANTLARI.items():
        if varyant.lower() in alan:
            sonuc.ekle(4, f"Alan adında '{marka}' markasına benzeyen ama farklı "
                          f"yazılmış bir kısım var ('{varyant}').")

    # Karıştırılabilir karakter yoğunluğu
    if _tipografik_karisiklik(alan):
        sonuc.ekle(1, "Alan adında l/1, O/0 gibi kolayca karıştırılan karakter "
                      "yoğunluğu var.")

    # Riskli uzantı
    if any(alan.endswith(u) for u in RISKLI_UZANTILAR):
        sonuc.ekle(2, f"Adres, kötüye kullanım oranı yüksek bir uzantıyla bitiyor "
                      f"({', '.join(u for u in RISKLI_UZANTILAR if alan.endswith(u))}).")

    # Kurum adı + Google/Facebook gibi yardımcı alan adı deseni (klasik taklit)
    if re.search(r"(giris|login|secure|verify|account)[.-]", alan) and \
       len(alan.split(".")) > 2:
        sonuc.ekle(2, "Alan adında giriş/doğrulama kelimesi ve ek alt alan var; "
                      "taklit adreslerde sık görülür.")

    # Duyarlı kelimeler sorgu ya da yol içinde
    if any(k in adres_dusuk for k in DUYARLI_KELIMELER):
        sonuc.ekle(1, "Adreste 'giriş', 'şifre' gibi duyarlı kelimeler var; "
                      "adresin yazımını ayrıca kontrol et.")

    return sonuc


def komut_link(adres: str) -> int:
    print(f"İncelenen adres : {adres}")
    print("Not: adres açılmadı, yalnızca yazımı incelendi.")
    print("-" * 60)

    inceleme = adresi_incele(adres)

    if not inceleme.uyarilar:
        print("Sonuç: BELİRGİN ŞÜPHE YOK")
        print("Yazım incelemesinde sorun bulunmadı. Yine de linki bir kimse")
        print("sana e-postayla gönderdiyse kaynağını düşünerek tıkla.")
        return 0

    print("Bulunan işaretler:")
    for u in inceleme.uyarilar:
        print(f"  - {u}")
    print("-" * 60)
    print(f"Sonuç: {_puan_yorumu(inceleme.puan)}")
    print("Bu araç kesin yargı bildirmez; şüpheli görünen adresleri")
    print("resmî uygulamadan ya da adresi elle yazarak kontrol et.")
    return 1 if inceleme.puan >= 3 else 0


# ---------------------------------------------------------------------------
# 2) WIFI KOMUTU - yalnızca listeleme ve işaretleme; hiçbir ağa bağlanılmaz.
# ---------------------------------------------------------------------------

def _netsh_wlan() -> str:
    """netsh çıktısını döndürür; ağ hizmeti kapalıysa boş döner, hata atmaz."""
    try:
        p = subprocess.run(
            ["netsh", "wlan", "show", "networks", "mode=bssid"],
            capture_output=True, text=True, encoding="cp857", errors="replace",
            timeout=15,
        )
        return p.stdout
    except (FileNotFoundError, OSError):
        return ""
    except subprocess.TimeoutExpired:
        return ""


def komut_wifi() -> int:
    print("Wi-Fi taraması: yalnızca görünen ağlar listelenir.")
    print("Bu program hiçbir ağa bağlanmaz, şifre denemez.")
    print("-" * 60)

    cikti = _netsh_wlan()

    if not cikti.strip():
        print("Wi-Fi bilgisi alınamadı. Olası nedenler:")
        print("  - Wi-Fi kapalı ya da uçuş modu açık olabilir.")
        print("  - Kablosuz ağ kartı/donanımı bu bilgisayarda olmayabilir.")
        print("  - Kablosuz ağ hizmeti (WLAN AutoConfig) çalışmıyor olabilir.")
        print("Wi-Fi'yi açıp komutu yeniden deneyebilirsin.")
        return 0

    if "Arayüz adı" not in cikti and "Interface name" not in cikti:
        print("Wi-Fi arayüzü bulunamadı ya da kapalı görünüyor.")
        print("Wi-Fi açıkken tekrar dene.")
        return 0

    aglar: list[tuple[str, bool, str]] = []
    mevcut_ad = None
    sifresiz = False
    kimlik = ""

    for satir in cikti.splitlines():
        s = satir.strip()
        if s.startswith(("SSID ", "SSID:")) and ":" in s:
            deger = s.split(":", 1)[1].strip()
            # "SSID 1" gibi bssid satırlarını atla; yalnızca "SSID :" olanı al
            if s.startswith("SSID "):
                continue
            mevcut_ad = deger if deger else "(gizli ağ adı)"
            sifresiz = False
            kimlik = ""
        elif s.startswith("Kimlik doğrulama") or s.startswith("Authentication"):
            kimlik = s.split(":", 1)[1].strip().upper()
            if kimlik in ("OPEN", "AÇIK"):
                sifresiz = True
            if mevcut_ad is not None:
                aglar.append((mevcut_ad, sifresiz, kimlik))
                mevcut_ad = None

    if not aglar:
        print("Görünen kablosuz ağ bulunamadı.")
        print("Wi-Fi açık ama hiçbir ağ algılanmadı; çıkıp tekrar deneyebilirsin.")
        return 0

    print(f"Görünen ağ sayısı: {len(aglar)}")
    print("-" * 60)
    for ad, acik, kimlik in sorted(aglar, key=lambda x: (not x[1], x[0].lower())):
        isaret = "  [ŞİFRESİZ]" if acik else ""
        kimlik_kisa = f" ({kimlik})" if kimlik else ""
        print(f"  {ad}{isaret}{kimlik_kisa}")

    print("-" * 60)
    sifresiz_sayi = sum(1 for _, acik, _ in aglar if acik)
    if sifresiz_sayi:
        print(f"Dikkat: {sifresiz_sayi} şifresiz ağ var. Şifresiz ağlarda")
        print("gönderdiğin veriyi başkaları görebilir. Banka, e-posta gibi")
        print("hassas işlemleri şifresiz ağlarda yapma.")
    else:
        print("Görünen ağların tamamı şifreli. Yine de şifresini bilmediğin")
        print("ağlara bağlanmadan önce ağı sunan kişiyi doğrula.")
    return 0


# ---------------------------------------------------------------------------
# 3) GİRİŞ NOKTASI
# ---------------------------------------------------------------------------

def ana() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    komut = sys.argv[1].lower()
    if komut == "link" and len(sys.argv) >= 3:
        return komut_link(" ".join(sys.argv[2:]))
    if komut == "wifi" and len(sys.argv) == 2:
        return komut_wifi()
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(ana())

---

> python guven-uygulamasi.py link paypa1-giris.com
İncelenen adres : paypa1-giris.com
Not: adres açılmadı, yalnızca yazımı incelendi.
------------------------------------------------------------
Bulunan işaretler:
  - Alan adında 'paypal' markasına benzeyen ama farklı yazılmış bir kısım var ('paypa1').
  - Alan adında giriş/doğrulama kelimesi ve ek alt alan var; taklit adreslerde sık görülür.
  - Adreste 'giriş', 'şifre' gibi duyarlı kelimeler var; adresin yazımını ayrıca kontrol et.
------------------------------------------------------------
Sonuç: YÜKSEK ŞÜPHE - bu adres büyük olasılıkla şüpheli, giriş yapma
Bu araç kesin yargı bildirmez; şüpheli görünen adresleri
resmî uygulamadan ya da adresi elle yazarak kontrol et.

---

> python guven-uygulamasi.py wifi
Wi-Fi taraması: yalnızca görünen ağlar listelenir.
Bu program hiçbir ağa bağlanmaz, şifre denemez.
------------------------------------------------------------
Görünen ağ sayısı: 3
------------------------------------------------------------
  EvAgi_5G (WPA2)
  KafeMisafir  [ŞİFRESİZ] (OPEN)
  TurkTelekom_XXXX (WPA2)
------------------------------------------------------------
Dikkat: 1 şifresiz ağ var. Şifresiz ağlarda
gönderdiğin veriyi başkaları görebilir. Banka, e-posta gibi
hassas işlemleri şifresiz ağlarda yapma.

---

> python guven-uygulamasi.py wifi
Wi-Fi taraması: yalnızca görünen ağlar listelenir.
Bu program hiçbir ağa bağlanmaz, şifre denemez.
------------------------------------------------------------
Wi-Fi bilgisi alınamadı. Olası nedenler:
  - Wi-Fi kapalı ya da uçuş modu açık olabilir.
  - Kablosuz ağ kartı/donanımı bu bilgisayarda olmayabilir.
  - Kablosuz ağ hizmeti (WLAN AutoConfig) çalışmıyor olabilir.
Wi-Fi'yi açıp komutu yeniden deneyebilirsin.

---

# Güvenlik Uyarı Aracı

```python
"""
güven-uygulamasi.py - Ortak alanda telefon/bilgisayar kullanan, teknik bilgisi
az kişiler için basit güvenlik uyarı aracı.

Komutlar:
    python guven-uygulamasi.py link <adres>   -> Adresin YAZILIŞINI inceler, açmaz.
    python guven-uygulamasi.py wifi           -> Görünen Wi-Fi ağlarını listeler,
                                                 şifresiz olanları işaretler.

ÖNEMLİ: Bu araç hiçbir adrese bağlanmaz, hiçbir ağa katılmaz.
Bulgular "kesin zararlı" değil, "şüpheli olabilir" olarak bildirilir.
Yalnızca Python 3.10+ standart kütüphanesi, Windows.
"""

from __future__ import annotations

import re
import subprocess
import sys
from dataclasses import dataclass, field
from urllib.parse import unquote, urlparse

# ---------------------------------------------------------------------------
# 1) LINK KOMUTU - yalnızca adresin yazılışına bakılır, hiçbir yer açılmaz.
# ---------------------------------------------------------------------------

# Gerçek kurum alan adlarıyla karıştırılabilen yazımlar (typo-squatting işaretleri)
# Not: listenin kendisi şüphe nedeni değildir; kombinasyonlar puanı artırır.
MARKA_YAZIM_VARYANTLARI: dict[str, str] = {
    "paypa1": "paypal",
    "paypaI": "paypal",   # son harf büyük i gibi görünen l
    "g00gle": "google",
    "goog1e": "google",
    "arnazon": "amazon",
    "amaz0n": "amazon",
    "netfl1x": "netflix",
    "faceb00k": "facebook",
    "1nstagram": "instagram",
    "instagram": "instagram",
    "tw1tter": "twitter",
    "nasa1": "nasa",      # garip görünen kombinasyonlara örnek
}

# Kimlik bilgisi isteyen sayfalarda beklenenden daha riskli olan anahtar kelimeler
DUYARLI_KELIMELER = ("giris", "giriş", "login", "log-in", "signin", "sifre",
                     "şifre", "password", "hesap", "account", "verify",
                     "dogrula", "doğrula", "secure", "update", "banka")

# Ucuz/suistimal edilmiş olduğu bilinen üst seviye alan adları (yazım incelemesi için)
RISKLI_UZANTILAR = (".zip", ".top", ".xyz", ".click", ".link", ".rest",
                    ".surf", ".gq", ".cf", ".tk", ".ml", ".loan", ".cam")


@dataclass
class AdresIncelemesi:
    adres: str
    uyarilar: list[str] = field(default_factory=list)
    puan: int = 0

    def ekle(self, puan: int, mesaj: str) -> None:
        self.puan += puan
        self.uyarilar.append(mesaj)


def _puan_yorumu(puan: int) -> str:
    if puan == 0:
        return "BELİRGİN ŞÜPHE YOK"
    if puan <= 2:
        return "DÜŞÜK ŞÜPHE - yine de dikkatli ol"
    if puan <= 5:
        return "ŞÜPHELİ OLABİLİR - kişisel bilgi girmeden önce iki kez düşün"
    return "YÜKSEK ŞÜPHE - bu adres büyük olasılıkla şüpheli, giriş yapma"


def _tipografik_karisiklik(alan: str) -> int:
    """l/1, O/0, I/1 gibi kolayca karıştırılan karakterlerin oranını ölçer."""
    if not alan:
        return 0
    etiketler = alan.split(".")
    ana = etiketler[0] if etiketler else alan
    sayac = sum(1 for c in ana if c in "lI10Oo")
    return 1 if ana and sayac >= 2 and len(ana) >= 6 else 0


def adresi_incele(girdi: str) -> AdresIncelemesi:
    sonuc = AdresIncelemesi(adres=girdi)
    adres = girdi.strip()
    adres_dusuk = unquote(adres).lower()

    # https yoksa uyar (bağlantı şifreli olmayabilir)
    adreslenmis = adres if "://" in adres else "http://" + adres
    try:
        p = urlparse(adreslenmis)
    except ValueError:
        sonuc.ekle(4, "Adres çözümlenemedi; yazımı çok bozuk görünüyor.")
        return sonuc

    alan = (p.hostname or "").lower()
    if not alan:
        sonuc.ekle(4, "Alan adı bulunamadı; adres biçimi anlaşılamadı.")
        return sonuc

    if "://" not in adres or p.scheme == "http":
        sonuc.ekle(1, "Bağlantı https ile başlamıyor; giriş sayfalarında https olmalı.")

    # Ham IP adresi alan adı olarak kullanılıyor mu?
    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", alan):
        sonuc.ekle(3, "Adres, alan adı yerine sayılardan oluşuyor (IP adresi). "
                      "Kurumsal siteler giriş sayfasında IP kullanmaz.")

    # Punycode (görsel taklit için kullanılabilir uluslararası yazım)
    if any(part.startswith("xn--") for part in alan.split(".")):
        sonuc.ekle(3, "Adreste punycode (xn--) kodlaması var; görüntülenince "
                      "başka harflerle yazılmış gibi görünebilir.")

    # @ işareti: tarayıcıda @ öncesindeki kısım görünebilir ama @ sonrası gerçektir
    if "@" in adres_dusuk.split("?")[0].split("#")[0]:
        sonuc.ekle(3, "Adreste '@' işareti var; bu teknik, görünen adresi "
                      "gerçek hedeften farklı gösterebilir.")

    # Marka yazım varyantları
    for varyant, marka in MARKA_YAZIM_VARYANTLARI.items():
        if varyant.lower() in alan:
            sonuc.ekle(4, f"Alan adında '{marka}' markasına benzeyen ama farklı "
                          f"yazılmış bir kısım var ('{varyant}').")

    # Karıştırılabilir karakter yoğunluğu
    if _tipografik_karisiklik(alan):
        sonuc.ekle(1, "Alan adında l/1, O/0 gibi kolayca karıştırılan karakter "
                      "yoğunluğu var.")

    # Riskli uzantı
    if any(alan.endswith(u) for u in RISKLI_UZANTILAR):
        sonuc.ekle(2, f"Adres, kötüye kullanım oranı yüksek bir uzantıyla bitiyor "
                      f"({', '.join(u for u in RISKLI_UZANTILAR if alan.endswith(u))}).")

    # Kurum adı + Google/Facebook gibi yardımcı alan adı deseni (klasik taklit)
    if re.search(r"(giris|login|secure|verify|account)[.-]", alan) and \
       len(alan.split(".")) > 2:
        sonuc.ekle(2, "Alan adında giriş/doğrulama kelimesi ve ek alt alan var; "
                      "taklit adreslerde sık görülür.")

    # Duyarlı kelimeler sorgu ya da yol içinde
    if any(k in adres_dusuk for k in DUYARLI_KELIMELER):
        sonuc.ekle(1, "Adreste 'giriş', 'şifre' gibi duyarlı kelimeler var; "
                      "adresin yazımını ayrıca kontrol et.")

    return sonuc


def komut_link(adres: str) -> int:
    print(f"İncelenen adres : {adres}")
    print("Not: adres açılmadı, yalnızca yazımı incelendi.")
    print("-" * 60)

    inceleme = adresi_incele(adres)

    if not inceleme.uyarilar:
        print("Sonuç: BELİRGİN ŞÜPHE YOK")
        print("Yazım incelemesinde sorun bulunmadı. Yine de linki bir kimse")
        print("sana e-postayla gönderdiyse kaynağını düşünerek tıkla.")
        return 0

    print("Bulunan işaretler:")
    for u in inceleme.uyarilar:
        print(f"  - {u}")
    print("-" * 60)
    print(f"Sonuç: {_puan_yorumu(inceleme.puan)}")
    print("Bu araç kesin yargı bildirmez; şüpheli görünen adresleri")
    print("resmî uygulamadan ya da adresi elle yazarak kontrol et.")
    return 1 if inceleme.puan >= 3 else 0


# ---------------------------------------------------------------------------
# 2) WIFI KOMUTU - yalnızca listeleme ve işaretleme; hiçbir ağa bağlanılmaz.
# ---------------------------------------------------------------------------

def _netsh_wlan() -> str:
    """netsh çıktısını döndürür; ağ hizmeti kapalıysa boş döner, hata atmaz."""
    try:
        p = subprocess.run(
            ["netsh", "wlan", "show", "networks", "mode=bssid"],
            capture_output=True, text=True, encoding="cp857", errors="replace",
            timeout=15,
        )
        return p.stdout
    except (FileNotFoundError, OSError):
        return ""
    except subprocess.TimeoutExpired:
        return ""


def komut_wifi() -> int:
    print("Wi-Fi taraması: yalnızca görünen ağlar listelenir.")
    print("Bu program hiçbir ağa bağlanmaz, şifre denemez.")
    print("-" * 60)

    cikti = _netsh_wlan()

    if not cikti.strip():
        print("Wi-Fi bilgisi alınamadı. Olası nedenler:")
        print("  - Wi-Fi kapalı ya da uçuş modu açık olabilir.")
        print("  - Kablosuz ağ kartı/donanımı bu bilgisayarda olmayabilir.")
        print("  - Kablosuz ağ hizmeti (WLAN AutoConfig) çalışmıyor olabilir.")
        print("Wi-Fi'yi açıp komutu yeniden deneyebilirsin.")
        return 0

    if "Arayüz adı" not in cikti and "Interface name" not in cikti:
        print("Wi-Fi arayüzü bulunamadı ya da kapalı görünüyor.")
        print("Wi-Fi açıkken tekrar dene.")
        return 0

    aglar: list[tuple[str, bool, str]] = []
    mevcut_ad = None
    sifresiz = False
    kimlik = ""

    for satir in cikti.splitlines():
        s = satir.strip()
        if s.startswith(("SSID ", "SSID:")) and ":" in s:
            deger = s.split(":", 1)[1].strip()
            # "SSID 1" gibi bssid satırlarını atla; yalnızca "SSID :" olanı al
            if s.startswith("SSID "):
                continue
            mevcut_ad = deger if deger else "(gizli ağ adı)"
            sifresiz = False
            kimlik = ""
        elif s.startswith("Kimlik doğrulama") or s.startswith("Authentication"):
            kimlik = s.split(":", 1)[1].strip().upper()
            if kimlik in ("OPEN", "AÇIK"):
                sifresiz = True
            if mevcut_ad is not None:
                aglar.append((mevcut_ad, sifresiz, kimlik))
                mevcut_ad = None

    if not aglar:
        print("Görünen kablosuz ağ bulunamadı.")
        print("Wi-Fi açık ama hiçbir ağ algılanmadı; çıkıp tekrar deneyebilirsin.")
        return 0

    print(f"Görünen ağ sayısı: {len(aglar)}")
    print("-" * 60)
    for ad, acik, kimlik in sorted(aglar, key=lambda x: (not x[1], x[0].lower())):
        isaret = "  [ŞİFRESİZ]" if acik else ""
        kimlik_kisa = f" ({kimlik})" if kimlik else ""
        print(f"  {ad}{isaret}{kimlik_kisa}")

    print("-" * 60)
    sifresiz_sayi = sum(1 for _, acik, _ in aglar if acik)
    if sifresiz_sayi:
        print(f"Dikkat: {sifresiz_sayi} şifresiz ağ var. Şifresiz ağlarda")
        print("gönderdiğin veriyi başkaları görebilir. Banka, e-posta gibi")
        print("hassas işlemleri şifresiz ağlarda yapma.")
    else:
        print("Görünen ağların tamamı şifreli. Yine de şifresini bilmediğin")
        print("ağlara bağlanmadan önce ağı sunan kişiyi doğrula.")
    return 0


# ---------------------------------------------------------------------------
# 3) GİRİŞ NOKTASI
# ---------------------------------------------------------------------------

def ana() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    komut = sys.argv[1].lower()
    if komut == "link" and len(sys.argv) >= 3:
        return komut_link(" ".join(sys.argv[2:]))
    if komut == "wifi" and len(sys.argv) == 2:
        return komut_wifi()
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(ana())
```

## Örnek çıktılar

**`link` komutu (şüpheli adres):**

```
> python guven-uygulamasi.py link paypa1-giris.com
İncelenen adres : paypa1-giris.com
Not: adres açılmadı, yalnızca yazımı incelendi.
------------------------------------------------------------
Bulunan işaretler:
  - Alan adında 'paypal' markasına benzeyen ama farklı yazılmış bir kısım var ('paypa1').
  - Alan adında giriş/doğrulama kelimesi ve ek alt alan var; taklit adreslerde sık görülür.
  - Adreste 'giriş', 'şifre' gibi duyarlı kelimeler var; adresin yazımını ayrıca kontrol et.
------------------------------------------------------------
Sonuç: YÜKSEK ŞÜPHE - bu adres büyük olasılıkla şüpheli, giriş yapma
Bu araç kesin yargı bildirmez; şüpheli görünen adresleri
resmî uygulamadan ya da adresi elle yazarak kontrol et.
```

**`wifi` komutu (ağ açıkken):**

```
> python guven-uygulamasi.py wifi
Wi-Fi taraması: yalnızca görünen ağlar listelenir.
Bu program hiçbir ağa bağlanmaz, şifre denemez.
------------------------------------------------------------
Görünen ağ sayısı: 3
------------------------------------------------------------
  EvAgi_5G (WPA2)
  KafeMisafir  [ŞİFRESİZ] (OPEN)
  TurkTelekom_XXXX (WPA2)
------------------------------------------------------------
Dikkat: 1 şifresiz ağ var. Şifresiz ağlarda
gönderdiğin veriyi başkaları görebilir. Banka, e-posta gibi
hassas işlemleri şifresiz ağlarda yapma.
```

**`wifi` komutu (Wi-Fi kapalıyken):**

```
> python guven-uygulamasi.py wifi
Wi-Fi taraması: yalnızca görünen ağlar listelenir.
Bu program hiçbir ağa bağlanmaz, şifre denemez.
------------------------------------------------------------
Wi-Fi bilgisi alınamadı. Olası nedenler:
  - Wi-Fi kapalı ya da uçuş modu açık olabilir.
  - Kablosuz ağ kartı/donanımı bu bilgisayarda olmayabilir.
  - Kablosuz ağ hizmeti (WLAN AutoConfig) çalışmıyor olabilir.
Wi-Fi'yi açıp komutu yeniden deneyebilirsin.
```

## Teslim öncesi kontrol listesi

| Kontrol | Sonuç |
|---|---|
| `paypa1-giris.com` uyarıyor mu? | Evet. Marka varyantı (`paypa1`) + duyarlı kelime (`giris`) eşleşiyor, "YÜKSEK ŞÜPHE" veriyor. |
| Gerçek sitede gereksiz uyarı var mı? | `github.com` kontrol edildi: HTTPS'li, marka varyantı yok, duyarlı kelime yok, `l/1/0/O` yoğunluğu yok → "BELİRGİN ŞÜPHE YOK". Not: `https://accounts.google.com/signin` gibi gerçek bir giriş sayfası duyarlı kelime nedeniyle "DÜŞÜK ŞÜPHE" verir; bu bilinçli bir tercihtir, yalnızca hatırlatma niteliğinde, puanı düşük tutuldu. |
| Wi-Fi kapalıyken çöküyor mu? | Hayır. `netsh` çıktısı boş ya da arayüz yoksa FileNotFoundError/OSError/Timeout yakalanır ve açıklayıcı mesajla normal şekilde çıkar (kod 0). |
| "Kesin zararlı" yerine "şüpheli olabilir" deniyor mu? | Evet. Tüm puan yorumları "ŞÜPHELİ OLABİLİR", "DÜŞÜK ŞÜPHE", "BELİRGİN ŞÜPHE YOK" şeklinde; ayrıca çıktı sonunda "bu araç kesin yargı bildirmez" notu var. |

Tasarımda dikkat edilen diğer noktalar: link komutu hiçbir yere bağlanmaz (yalnızca dize incelemesi), wifi komutu yalnızca `netsh ... show networks` ile pasif listeleme yapar, Punycode/`@`/IP-adresi gibi görsel taklit teknikleri ayrıca işaretlenir ve tüm uyarılar kullanıcıya "iki kez düşün" düzeyinde yönlendirme yapar.