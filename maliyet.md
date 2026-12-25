# Maliyet, limit ve süre

Maliyeti aylık abonelikle değil **token** ile hesapladım. Abonelik ücreti kaç mesaj attığıma göre değişmiyor, bu yüzden tek bir cevabın gerçek maliyetini göstermiyor.

Fiyatlar 24 Aralık 2026'da kontrol edildi.

## Metin ve kod: token maliyeti

Üç konunun (1, 3, 4) dörder promptu, yani model başına **12 cevap** için:

| Araç | Hesapta kullanılan model | Girdi (1M token) | Çıktı (1M token) | Üretilen token (yaklaşık) | 12 cevabın maliyeti | En ucuza göre |
| --- | --- | --- | --- | --- | --- | --- |
| ChatGPT | GPT-6 Luna* | 0,10 $ | 0,50 $ | 20.100 | 1,02 sent | 1,0 kat |
| DeepSeek | DeepSeek-V4.1-Flash | 0,15 $ | 0,60 $ | 27.900 | 1,69 sent | 1,7 kat |
| Qwen | Qwen3.7-Plus | 0,40 $ | 1,60 $ | 30.400 | 4,91 sent | 4,8 kat |
| Mistral | Mistral Large 4* | 0,70 $ | 2,10 $ | 32.400 | 6,89 sent | 6,8 kat |
| Gemini | Gemini Helium | 1,50 $ | 7,50 $ | 33.400 | 25,24 sent | 24,8 kat |

1 sent = 0,01 $. Girdi, beş modelde de yaklaşık 1.150 token.

**Konuya göre (4 cevap, sent):**

| Araç | Konu 1 | Konu 3 | Konu 4 |
| --- | --- | --- | --- |
| ChatGPT | 0,46 | 0,06 | 0,50 |
| DeepSeek | 0,86 | 0,09 | 0,75 |
| Qwen | 2,80 | 0,49 | 1,61 |
| Mistral | 3,62 | 0,30 | 2,96 |
| Gemini | 16,95 | 1,31 | 6,97 |

**Nasıl hesapladım?** (girdi token × girdi fiyatı + çıktı token × çıktı fiyatı) / 1.000.000

**Hesabın sınırları:**

- \* **ChatGPT** ekranda yalnızca "Hızlı", **Mistral** yalnızca "Fast" yazıyor, tam model adını göstermiyor. Bu ikisinin fiyatı varsayımdır. ChatGPT, GPT-6.2 Sol (2 $ / 10 $) kullanıyorsa maliyeti 20 kat artar. Mistral, Small 4 (0,15 $ / 0,60 $) kullanıyorsa yaklaşık dörtte birine düşer.
- Token sayıları tahmindir. Hepsi tek bir sayaçla (o200k) sayıldı, her modelin kendi sayacı biraz farklı sonuç verir.
- Modelin cevaptan önceki gizli düşünme tokenları dahil değil. Özellikle Qwen'in gerçek maliyeti daha yüksek olabilir.
- Mistral'in bazı kayıtlarında aynı kod iki kez vardı, tekrarlar sayılmadı.

## Görsel: görsel başına maliyet

| Araç | Model | Görsel başına | 4 prompt için |
| --- | --- | --- | --- |
| Bing | MAI-Image-2.6-Flash | 0,0195 $ | 0,31 $ (her promptta 4 görsel üretti) |
| Qwen | Qwen-Image 3.0 | 0,03 $ | 0,12 $ |
| Gemini | Nano Banana 3* (1K) | 0,0336 $ | 0,13 $ |
| ChatGPT | GPT Image 2.6* | 0,025 - 0,21 $ (kaliteye göre) | 0,10 - 0,84 $ |
| Mistral | Ekranda yazmıyor | Bulamadım | - |

\* Ekranda model adı yazmıyor, uygulamada kullanıldığı belirtilen model alındı.

Bing görsel başına en ucuz, ama her promptta 4 görsel ürettiği için toplamda en ucuz değil.

## Erişim ve limit

| Araç | Hesabım | Yaşadığım sınır |
| --- | --- | --- |
| ChatGPT | Plus | Sınıra takılmadım |
| Gemini | Plus | Sınıra takılmadım |
| Qwen | Ücretsiz | Sınıra takılmadım, görsel başına "1 kredi" yazıyor |
| DeepSeek | Ücretsiz | Sınıra takılmadım |
| Bing | Ücretsiz, oturum açmadan | Sınıra takılmadım |
| Mistral | Ücretsiz | 5 mesajdan sonra durdu, yaklaşık 5 saat bekletti. Ertesi gün 2 görselden sonra görsel hakkı bitti |
| Grok | Ücretsiz | Görsel hakkım yoktu, kullanamadım |

## Süre (yaklaşık)

Kronometreyle ölçülmedi, sayfadaki bekleme sürelerinden tahmin edildi.

| Araç | Metin | Görsel |
| --- | --- | --- |
| ChatGPT | Kısa cevaplar 20 sn, uzun kodlar 1-1,5 dakika | Ölçülmedi |
| Gemini | Çoğu 20 sn içinde | Ölçülmedi |
| Qwen | Uzun promptlarda 1 dakikayı geçti | 1-2 dakika |
| Mistral | Çoğu 30 sn içinde | 20-30 sn |
| DeepSeek | Çoğu 20 sn içinde | - |
| Bing | - | 30 sn içinde |

## Kaynaklar

- OpenAI: [Reflekt Lab](https://reflektlab.ai/blog/openai-api-pricing/)
- Gemini Helium: [Fello AI](https://felloai.com/gemini-helium/)
- Qwen3.7-Plus: [Artificial Analysis](https://artificialanalysis.ai/models/qwen3-7-plus)
- DeepSeek: [resmi fiyat sayfası](https://api-docs.deepseek.com/quick_start/pricing) (yoğun olmayan saat fiyatı)
- Mistral: [Fello AI](https://felloai.com/mistral-ai-pricing/)
- Nano Banana 3: [eesel](https://www.eesel.ai/blog/nano-banana-3-alternatives)
- GPT Image 2.6 ve Qwen-Image 3.0: [AI Token Price](https://aitokenprice.com/image-generation-pricing)
- MAI-Image-2.6-Flash: [Modellix](https://www.modellix.ai/blog/ai-image-model-api-pricing-comparison) (Eylül 2026 fiyatı)

## Yorumum

Gemini'nin çıktılarını değerlendiririm. Çıktıları daha kaliteli olduğu için tercihim yüksek olur. Şu an öğrenci planından yararlanıyor olmam, sonrasında ücret ödemem gerektiğinde de Gemini'yi tercih etme ihtimalimi yükseltiyor.
