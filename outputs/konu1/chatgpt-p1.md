# ChatGPT (Hızlı) · Konu 1 · P1

Aşağıdaki özelliklere sahip, tek Python dosyasından çalışan bir **Web Sitesi Güvenlik Kontrol Paneli** hazırlayacağım. Tarayıcıdan kendi sitenin adresini girerek temel güvenlik eksiklerini Türkçe olarak görebileceksin.

Uygulama şu kontrolleri yapacak:

- HTTPS kullanımı
- SSL sertifikasının geçerliliği
- HTTP güvenlik başlıkları
- HSTS koruması
- Content Security Policy (CSP)
- Clickjacking koruması
- Çerezlerin Secure ve HttpOnly özellikleri
- Sunucu bilgilerinin gereksiz yere paylaşılması

Sonuçlar yeşil, sarı ve kırmızı durum göstergeleriyle sunulacak. Her eksikliğin ne anlama geldiği ve nasıl giderilebileceği açıklanacak.

Uygulama saldırı gerçekleştirmez; yalnızca normal web istekleriyle temel güvenlik yapılandırmasını inceler.

## **Python dosyasını indir**

**guvenlik_paneli.py**

Python · Tek dosya · Ek kütüphane gerektirmez

Dosyayı indir

## **Arayüz nasıl görünecek?**

## **Web Sitesi Güvenlik Paneli**

Temel yapılandırma kontrolü

Site adresi

[https://ornek.com](https://ornek.com?utm_source=chatgpt.com)

Bu siteyi kontrol etme yetkim var.

**Güvenliği kontrol et**

**Örnek kontrol sonuçları**

**HTTPS bağlantısı**

Şifreli bağlantı kullanılıyor.

Uygun

**SSL sertifikası**

Sertifika geçerli.

Uygun

**HSTS koruması**

Güvenlik başlığı eksik.

İncelenmeli

**Content Security Policy**

CSP yapılandırılmamış.

İncelenmeli

**Clickjacking koruması**

Çerçeveleme koruması mevcut.

Uygun

Temsili arayüz ve örnek sonuçlar.

## **Nasıl çalıştırılır?**

**1.** Bilgisayarında Python 3 kurulu olmalı.

**2.** İndirdiğin dosyanın bulunduğu klasörde terminal veya CMD aç.

**3.** Şu komutu çalıştır:

```bash
python guvenlik_paneli.py
```

**4.** Tarayıcın otomatik olarak açılacak. Açılmazsa aşağıdaki adresi kullan:

[http://127.0.0.1:8765](http://127.0.0.1:8765?utm_source=chatgpt.com)

**5.** Kendi sitenin adresini yaz ve kontrolü başlat.

## **Teknik özellikler**

| Özellik                | Durum      |
| ---------------------- | ---------- |
| Tek Python dosyası     | Var        |
| Türkçe arayüz          | Var        |
| HTML ve CSS dahil      | Var        |
| Ek paket kurulumu      | Gerekmiyor |
| Otomatik tarayıcı açma | Var        |
| Güvenlik önerileri     | Var        |
| API anahtarı           | Gerekmiyor |
| Ücret                  | Ücretsiz   |
| Yerel çalışma          | Var        |

**Güvenlik ve sınırlamalar:** Uygulamayı yalnızca kendi bilgisayarından erişilebilir şekilde yapılandırdım. Özel ağ adreslerine istek göndermez ve yönlendirmeleri takip etmez. Girilen adresin ilk HTTP yanıtını inceler. SQL Injection, XSS veya kapsamlı güvenlik açığı taraması yapmaz.

Python dosyasının sözdizimi kontrolü başarıyla tamamlandı; canlı bir site üzerinde uçtan uca çalışma testi henüz yapılmadı.
