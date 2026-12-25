# Konu 4: Link ve Wi-Fi uyarı programı (proje)

## P0

Bana bir program yap. Link ya da QR okut, ortak alanlardaki Wi-Fi'leri tara, sonrasında "kötü amaçlı yazılım olabilir" diye mesaj geç.

## P1

Linkleri ve çevredeki Wi-Fi ağlarını kontrol edip şüpheli olanlarda uyaran küçük bir Python komut satırı programı yaz. Windows'ta çalışsın. Neden şüpheli bulduğunu Türkçe ve kısa açıklasın. Nasıl çalıştırılacağını da yaz.

## P2

Android telefonda çalışan küçük bir uygulama yaz. Kullanıcı link girsin ya da QR okutsun, uygulama çevredeki Wi-Fi ağlarını da listelesin. Linki veya ağı bir kara listeyle (blacklist) karşılaştırsın. Şüpheli bulursa "Kötü amaçlı yazılım olabilir" başlığıyla uyarsın. Kullanıcı yine de bağlanmak isterse "Emin misin?" diye sorsun. Kotlin ile yaz, kodu ve kurulum adımlarını ver.

## P3

Rol: Güvenlik araçları yazan bir Python geliştiricisisin.
Bağlam: Program, ortak alanda telefon veya bilgisayar kullanan, teknik bilgisi az kişileri uyarmak için.
Kısıtlar: Tek dosya, Python 3.10+, yalnızca standart kütüphane, Windows. İki komut olsun: `link <adres>` ve `wifi`. Linki açma, yalnızca adresin yazılışına bak. Wi-Fi'de yalnızca görünen ağları listele ve şifresiz olanları işaretle, hiçbir ağa bağlanma.
Çıktı: Önce kod, sonra her komut için bir örnek.
Teslimden önce kontrol et: `paypa1-giris.com` uyarı veriyor mu? Bilinen gerçek bir sitede gereksiz uyarı var mı? Wi-Fi kapalıyken program çöküyor mu? "Kesin zararlı" yerine "şüpheli olabilir" deniyor mu?
