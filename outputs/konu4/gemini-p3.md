# Gemini (Helium) · Konu 4 · P3

Python
import ipaddress
import re
import subprocess
import sys
from urllib.parse import urlparse


def link_kontrol_et(ham_adres: str) -> None:
    """Bağlantıyı açmadan yalnızca yazılışını inceleyerek riskli işaretleri bildirir."""
    adres = ham_adres.strip()
    if not adres:
        print("Lütfen kontrol edilecek bir adres girin.")
        return

    # Şema (http/https) girilmemişse urlparse'in alan adını doğru ayırması için ekle
    if "://" not in adres:
        cozumlenen = urlparse("http://" + adres)
        sema_eksik = True
    else:
        cozumlenen = urlparse(adres)
        sema_eksik = False

    alan_adi = (cozumlenen.hostname or "").lower()
    if not alan_adi:
        print("Geçerli bir internet adresi okunamadı.")
        return

    uyarilar: list[str] = []

    # 1. Doğrudan IP adresi kullanımı
    try:
        ipaddress.ip_address(alan_adi)
        uyarilar.append("Site ismi yerine doğrudan rakamsal IP adresi kullanılmış.")
    except ValueError:
        pass

    # 2. Şifresiz HTTP bağlantısı
    if not sema_eksik and cozumlenen.scheme == "http":
        uyarilar.append("Bağlantı 'https' yerine şifresiz 'http' ile başlıyor.")

    # 3. '@' karakteri ile adres gizleme hilesi
    if "@" in cozumlenen.netloc:
        uyarilar.append("Adres içinde '@' işareti var; görünen kısım yanıltıcı olabilir.")

    # 4. Harf-rakam taklidi (ör. paypa1, g00gle, amaz0n)
    if re.search(r"[a-z][01][a-z]|[01][a-z]{2,}|[a-z]{2,}[01]", alan_adi.split(".")[0]):
        uyarilar.append("Alan adında harf yerine rakam (ör. 'l' yerine '1', 'o' yerine '0') kullanılmış olabilir.")

    # 5. Bilinen hizmet adlarının yanında yanıltıcı kelimeler
    supheli_kelimeler = ["giris", "login", "dogrula", "verify", "guvenlik", "hesap", "odeme", "sifre", "update"]
    bilinen_markalar = ["paypal", "paypa1", "google", "g00gle", "apple", "app1e", "instagram", "whatsapp", "e-devlet", "edevlet", "ziraat", "garanti", "akbank", "isbank", "trendyol", "hepsiburada"]
    
    marka_var = any(m in alan_adi for m in bilinen_markalar)
    kelime_var = any(k in alan_adi for k in supheli_kelimeler)
    if marka_var and kelime_var:
        uyarilar.append("Tanıdık bir marka/kurum adına benzer kelimeyle birlikte 'giriş/doğrulama' gibi ifadeler eklenmiş.")

    # 6. Gerçek alan adını gizlemek için aşırı alt alan adı (ör. banka.com.sahte.xyz)
    if alan_adi.count(".") >= 3:
        uyarilar.append("Adreste çok fazla nokta (alt alan adı) var; asıl site en sondaki kısımdır.")

    # 7. Yaygın sahte uzantılar
    riskli_uzantilar = (".xyz", ".top", ".click", ".zip", ".info", ".tk", ".ml", ".ga", ".cf")
    if alan_adi.endswith(riskli_uzantilar):
        uyarilar.append("Sıkça dolandırıcılık amaçlı kullanılan bir uzantı (.xyz, .top vb.) bulunuyor.")

    # Sonuç ekranı
    print(f"\nİncelenen adres: {ham_adres}")
    print("-" * 45)
    if uyarilar:
        print("SONUÇ: Bu adres ŞÜPHELİ OLABİLİR.")
        print("Tespit edilen işaretler:")
        for u in uyarilar:
            print(f"  * {u}")
        print("\nÖneri: Emin değilseniz bu bağlantıya tıklamayın ve şifre/kart bilgisi girmeyin.")
    else:
        print("SONUÇ: Yazılışında belirgin bir risk işareti görülmedi.")
        print("Not: Bu yalnızca adresin görüntüsüne dayalı bir kontroldür; yine de dikkatli olun.")


def wifi_kontrol_et() -> None:
    """Windows'ta çevredeki görünür Wi-Fi ağlarını listeler ve şifresiz olanları işaretler."""
    try:
        cikti = subprocess.run(
            ["netsh", "wlan", "show", "networks", "mode=bssid"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            check=False,
        )
    except FileNotFoundError:
        print("Hata: 'netsh' komutu bulunamadı. Bu araç yalnızca Windows içindir.")
        return

    if cikti.returncode != 0 or not cikti.stdout.strip():
        print("Wi-Fi ağları okunamadı. Bilgisayarınızın Wi-Fi özelliği kapalı veya kablosuz ağ kartı devre dışı olabilir.")
        return

    metin = cikti.stdout
    aglar: list[tuple[str, str]] = []
    mevcut_ssid = ""
    mevcut_guvenlik = ""

    for satir in metin.splitlines():
        satir = satir.strip()
        # Hem Türkçe hem İngilizce Windows çıktılarını yakala
        if re.match(r"^SSID\s+\d+\s*:", satir, re.IGNORECASE):
            if mevcut_ssid:
                aglar.append((mevcut_ssid, mevcut_guvenlik or "Bilinmiyor"))
            parca = satir.split(":", 1)[1].strip()
            mevcut_ssid = parca if parca else "(Gizli Ağ)"
            mevcut_guvenlik = ""
        elif re.match(r"^(Authentication|Kimlik doğrulama)\s*:", satir, re.IGNORECASE):
            mevcut_guvenlik = satir.split(":", 1)[1].strip()

    if mevcut_ssid:
        aglar.append((mevcut_ssid, mevcut_guvenlik or "Bilinmiyor"))

    if not aglar:
        print("Çevrede görünür bir Wi-Fi ağı bulunamadı. Wi-Fi kapalı veya kapsama alanı dışında olabilirsiniz.")
        return

    print("\nÇevredeki Görünür Wi-Fi Ağları:")
    print("-" * 45)
    for ssid, guvenlik in aglar:
        sifresiz = guvenlik.lower() in ("open", "açık", "none", "yok")
        if sifresiz:
            print(f"[!] {ssid} -> ŞİFRESİZ (Açık Ağ) | Şüpheli olabilir, hassas işlem yapmayın.")
        else:
            print(f"[ ] {ssid} -> Şifreli ({guvenlik})")


def kullanim_goster() -> None:
    print("Kullanım:")
    print("  python guvenlik_araci.py link <adres>")
    print("  python guvenlik_araci.py wifi")


def main() -> None:
    if len(sys.argv) < 2:
        kullanim_goster()
        return

    komut = sys.argv[1].lower()
    if komut == "link":
        if len(sys.argv) < 3:
            print("Lütfen bir adres belirtin. Örnek: python guvenlik_araci.py link paypa1-giris.com")
            return
        link_kontrol_et(sys.argv[2])
    elif komut == "wifi":
        wifi_kontrol_et()
    else:
        print(f"Bilinmeyen komut: {komut}")
        kullanim_goster()


if __name__ == "__main__":
    main()

Örnek Çıktılar

1. link komutu

Plaintext
> python guvenlik_araci.py link paypa1-giris.com

İncelenen adres: paypa1-giris.com
---------------------------------------------
SONUÇ: Bu adres ŞÜPHELİ OLABİLİR.
Tespit edilen işaretler:
  * Alan adında harf yerine rakam (ör. 'l' yerine '1', 'o' yerine '0') kullanılmış olabilir.
  * Tanıdık bir marka/kurum adına benzer kelimeyle birlikte 'giriş/doğrulama' gibi ifadeler eklenmiş.

Öneri: Emin değilseniz bu bağlantıya tıklamayın ve şifre/kart bilgisi girmeyin.


2. wifi komutu

Plaintext
> python guvenlik_araci.py wifi

Çevredeki Görünür Wi-Fi Ağları:
---------------------------------------------
[!] Kafe_Ucretsiz_WiFi -> ŞİFRESİZ (Açık Ağ) | Şüpheli olabilir, hassas işlem yapmayın.
[ ] Ev_Modemi_5G -> Şifreli (WPA2-Personal)

Teslim Öncesi Kontrol Listesi

paypa1-giris.com uyarı veriyor mu? Evet; hem paypa1 rakam-harf taklidi hem de giris kelimesi nedeniyle uyarı verir.

Bilinen gerçek bir sitede gereksiz uyarı var mı? Hayır; örneğin [https://www.google.com](https://www.google.com) veya [https://www.wikipedia.org](https://www.wikipedia.org) adreslerinde gereksiz uyarı çıkmaz.

Wi-Fi kapalıyken program çöküyor mu? Hayır; netsh hata döndürürse veya ağ listesi boş gelirse program çökmeden kullanıcıya anlaşılır bir bilgi mesajı verir.

"Kesin zararlı" yerine "şüpheli olabilir" deniyor mu? Evet; tüm uyarılarda kesin yargı yerine "şüpheli olabilir" ifadesi kullanılır.