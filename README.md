# Model Karşılaştırma

NEXA Fellowship, Ekip 2, Week 3. Alan: Siber güvenlik ve yapay zeka
4 konu × 4 prompt × 5 model = 80 çıktı

## Konular

1. **Kod:** Site adresini yazınca temel güvenlik eksiklerini gösteren web sayfası
2. **Resim:** Yapay zekanın etkisiyle 2036'da dünya
3. **Ürün:** KareKontrol adlı QR ve link güvenliği uygulamasının açılış yazıları
4. **Proje:** Link ve Wi-Fi ağlarını kontrol edip uyaran program

## Neden bu konular?

Bu dört konuyu seçtim, çünkü seçtiğim alan olan siber güvenlikle ilgileri var. Sonuçları karşılaştırınca farkı burada daha rahat göreceğim sonucuna vardım.

## Modeller

| Araç | Ekranda yazan model | Hesap | Konular |
| --- | --- | --- | --- |
| ChatGPT | Hızlı | Plus | Hepsi |
| Gemini | Helium | Plus | Hepsi |
| Qwen | Qwen3.7-Plus, Qwen-Image 3.0 | Ücretsiz | Hepsi |
| Mistral Vibe | Fast | Ücretsiz | Hepsi |
| DeepSeek | Akıllı Arama açık | Ücretsiz | 1, 3, 4 |
| Bing Image Creator | MAI-Image-2.6-Flash | Ücretsiz | 2 |

DeepSeek görsel için kullanılmadı, onun yerine Bing kullanıldı. Böylece her konuda 5 farklı model var.

## Prompt yöntemleri

- **P0:** Kendi cümlem
- **P1:** Yapay zekadan doğrudan istenen prompt
- **P2:** Yapay zekanın sorularına verdiğim cevaplarla yazılan prompt
- **P3:** Rol, bağlam, kısıt ve kontrol listesi olan prompt

## Nasıl yapıldı?

- P1, P2 ve P3 promptlarını Claude yazdı. 2036 konusunun P3'ünü başka bir yapay zekaya yazdırdım.
- Promptları modellere çoğunlukla Claude, tarayıcım üzerinden gönderdi. 2036 P3'ü ben gönderdim.
- Her prompt yeni sohbette denendi.

## Sınırlar

- 80 çıktının 79'u var. Mistral'in Konu 2 P2 görseli eksik, çünkü ücretsiz hesabın görsel hakkı bitti.
- ChatGPT ve Gemini ücretli hesaptı, diğerleri ücretsizdi.
- ChatGPT'de metinlerde kişiselleştirme kapalıydı. Gemini'de açıktı, bazı cevapları eski sohbetlerimden etkilenmiş olabilir.
- ChatGPT'nin Konu 1 (P0-P3) ve Konu 4 (P1-P3) cevapları ilk deneme değil. İlkleri geçici sohbette kayboldu, 25 Aralık'ta aynı promptlarla yeniden alındı. Konu 2 P0 da ikinci denemedir.
- Bing'de en boy oranı varsayılan 3:2 ayarında kaldı.
- Qwen ve Mistral'in Konu 2 P0-P2 görselleri sayfadaki önizleme boyutundadır, asıl çözünürlükleri daha yüksek olabilir.
- Konu 4 P2'deki Android uygulamaları derlenmedi.
- `outputs/` içindeki kodlar yapay zeka çıktısıdır, hataları düzeltilmedi. Gerçek bir işte kullanma.

## Kaynaklar ve lisans

- Prompt yöntemleri için: Anthropic'in prompt yazma rehberi
- Fiyat ve benchmark kaynakları `maliyet.md` ve `benchmark.md` içinde.

## Dosyalar

- `prompts/`: 16 prompt
- `outputs/`: 79 çıktı (konu ve modele göre)
- [`puanlama.md`](puanlama.md), [`maliyet.md`](maliyet.md), [`benchmark.md`](benchmark.md), [`SONUC.md`](SONUC.md)
