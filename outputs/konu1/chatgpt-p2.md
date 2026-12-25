# ChatGPT (Hızlı) · Konu 1 · P2

Bunun için **Türkçe, tek Python dosyasından çalışan bir web güvenlik kontrol paneli** hazırlayacağım. Özellikle vibe coding ile site geliştirmiş, teknik güvenlik bilgisi az olan kişilerin anlayabileceği bir arayüz olacak.

Kullanıcı site adresini girdiğinde temel güvenlik kontrolleri yapılacak ve sonuçlar şu şekilde gösterilecek:

- **Açık oranı:** %0–%100 arasında renkli bir gösterge.
- **Bulunan açıklar:** Başlık, risk seviyesi ve kısa Türkçe açıklama.
- **Çözüm önerileri:** Her bulgunun nasıl giderilebileceği.
- **Başarılı kontroller:** Güvenlik açısından olumlu sonuçlar.

Tarama, zarar vermeyen pasif kontroller üzerinden çalışacak. %0 sonucu, sitenin tamamen güvenli olduğunu değil, yapılan kontrollerde sorun bulunmadığını ifade edecek.

## **Python dosyasını indir**

**guvenlik_kontrol.py**

Tek dosya · Türkçe · Harici kütüphane gerektirmez

Python dosyasını indir

## **Arayüz nasıl görünecek?**

WEB GÜVENLİĞİ / TEMEL KONTROL

# **Siteniz ne kadar güvenli?**

Temel güvenlik sorunlarını bulun ve nasıl düzelteceğinizi öğrenin.

AÇIK ORANI

## **%67**

# **6**

Bulgu

# **3**

Başarılı

# **9**

Kontrol

Site adresi

[https://ornek.com](https://ornek.com?utm_source=chatgpt.com)

Bu site bana ait veya kontrol etmek için iznim var.

Güvenliği kontrol et

## **Bulunan sorunlar**

Orta öncelik

**İçerik güvenlik politikası (CSP)**

İçerik kaynaklarını sınırlayan politika bulunamadı.

Çözüm: Uygun bir Content-Security-Policy başlığı ekleyin.

Orta öncelik

**HSTS koruması eksik**

Tarayıcıya HTTPS kullanma zorunluluğu bildirilmemiş.

Çözüm: Strict-Transport-Security başlığını yapılandırın.

Orta öncelik

**Çerezlerde HttpOnly**

En az bir çerez JavaScript erişimine açık olabilir.

Çözüm: Hassas oturum çerezlerinde HttpOnly kullanın.

Temsili arayüz ve örnek tarama sonucu.

## **Hangi açıkları kontrol ediyor?**

| Güvenlik kontrolü             | Öncelik |
| ----------------------------- | ------- |
| HTTPS kullanımı               | Yüksek  |
| HSTS koruması                 | Orta    |
| Content Security Policy (CSP) | Orta    |
| Clickjacking koruması         | Orta    |
| MIME türü koruması            | Düşük   |
| Referrer-Policy               | Düşük   |
| Secure çerez niteliği         | Orta    |
| HttpOnly çerez niteliği       | Orta    |
| SameSite çerez niteliği       | Düşük   |

## **Nasıl çalıştırılır?**

Bilgisayarında Python 3.10 veya üzeri kurulu olması yeterli. Flask, Django veya başka bir paket yüklemene gerek yok.

Dosyayı indirdikten sonra bulunduğu klasörde terminal aç ve şu komutu çalıştır:

```bash
python guvenlik_kontrol.py
```

Ardından tarayıcında şu adresi aç:

[http://127.0.0.1:8000](http://127.0.0.1:8000?utm_source=chatgpt.com)

## **Açık oranı nasıl hesaplanıyor?**

Her değerlendirilebilen kontrol eşit ağırlığa sahip.

\\[ \text{Açık oranı}=\frac{\text{Sorun bulunan kontrol}}{\text{Değerlendirilen kontrol}}\times100 \\]

Örneğin:

İnteraktif açık oranı hesaplayıcısı

## **%33**

Değerlendirilen kontrol sayısı

6789

Sorun bulunan kontrol sayısı

**3**

3 sorunlu, 6 başarılı kontrol.

## **Güvenlik ve sınırlamalar**

Uygulamanın kendisinde de bazı güvenlik önlemleri ekledim. Yerel IP adreslerine istek gönderilmesi engelleniyor, DNS üzerinden doğrulanan IP kullanılıyor, yönlendirmeler otomatik takip edilmiyor ve kullanıcı girdileri HTML açısından güvenli hale getiriliyor.

Uygulamayı varsayılan olarak yalnızca kendi bilgisayarında çalışacak şekilde ayarladım.

**Önemli:** Bu sürüm temel HTTP güvenlik yapılandırmalarını inceler. SQL Injection, XSS, yetkilendirme hataları ve veritabanı açıklarını doğrudan test etmez. Bulguların bazıları kesin güvenlik açığı değil, potansiyel yapılandırma eksiklikleridir.

Python dosyasının sözdizimi kontrolü başarıyla tamamlandı. Canlı siteler üzerinde çalışma testi henüz yapılmadı.
