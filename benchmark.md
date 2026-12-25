# Benchmark araştırması

Veriler 24 Aralık 2026'da kontrol edildi.

## 1. LMArena (resim konusu için)

- **Ne ölçüyor?** İnsanlar aynı prompttan çıkan iki görseli modeli bilmeden oyluyor, sıralama bu oylardan çıkıyor.
- **Zayıf yanı:** "Hangisi hoşuna gitti" sorusunu ölçüyor. Prompttaki kurallara (yazı olmasın, 16:9 olsun) uyulup uyulmadığını ayrıca ölçmüyor.
- **Kaynak:** [Text-to-Image sıralaması](https://lmarena.ai/leaderboard/text-to-image) (16 Aralık 2026)

## 2. Artificial Analysis (resim ve metin için)

- **Ne ölçüyor?** Modelleri kalite, fiyat ve hız yönünden karşılaştırıyor. Görselde kör oylama, metinde birçok testin birleşik puanı var.
- **Zayıf yanı:** Metin puanının sürümü değiştikçe sayılar da değişiyor. Aynı model farklı sürümlerde farklı puan alıyor, eski ve yeni puan karşılaştırılamaz.
- **Kaynak:** [Görsel sıralaması](https://benchmarklist.com/arenas/artificial_analysis_text_to_image/) (18 Aralık 2026)

### Görsel modellerimin yeri

| Kullandığım | Artificial Analysis (sıra, puan) | LMArena (sıra, puan) |
| --- | --- | --- |
| ChatGPT | 1. · 1266 (GPT Image 2.6 Sunburst max) | 6. · 1376 (GPT-Image-2.6 Flare) |
| Gemini | 5. · 1213 (Nano Banana 3) | 8. · 1341 (Nano Banana 3) |
| Bing | 19. · 1124 (MAI-Image-2.6-Flash) | 9. · 1329 (MAI-Image-2.6, Flash değil) |
| Qwen | 28. · 1077 (Qwen-Image-3.0) | 18. · 1253 (Qwen-Image-3.0-Pro, Pro sürümü) |
| Mistral | Hangi görsel modeli kullandığı ekranda yazmıyor | Aynı |

ChatGPT ve Gemini hangi görsel sürümünü kullandığını ekranda yazmıyor. Buradaki sürümler, 2026 Aralık'ta bu uygulamalarda sunulduğu yazılan modellerdir.

## 3. BaxBench (listede olmayan, benim eklediğim)

- **Ne ölçüyor?** Yapay zekanın yazdığı sunucu kodunun hem çalışıp çalışmadığını hem de **güvenli** olup olmadığını. 28 senaryo ve 14 framework ile 392 görev var, güvenliği gerçek saldırı denemeleriyle test ediyor.
- **Neden seçtim?** Konularımın çoğu siber güvenlik ve kod üzerine.
- **Zayıf yanı:** Yalnızca sunucu (backend) kodunu ölçüyor, arayüzü, Türkçeyi veya görseli ölçmüyor. İlk makalede 11 model denenmiş, benim kullandığım yeni modellerin sonucunu bulamadım.
- **Önemli bulgusu:** Makaleye göre en güçlü modeller bile nadiren hem doğru hem güvenli kod yazıyor.
- **Kaynak:** [BaxBench makalesi](https://arxiv.org/abs/2502.11844)

## Kendi sonucumla karşılaştırma

Resim konusunda (4 promptun ortalaması, 5 üzerinden):

| Araç | Ölçüt ortalaması | Ölçüt sırası | Artificial Analysis'te bu beş araç arasındaki sırası |
| --- | --- | --- | --- |
| Gemini | 4,5 | 1 | 2 |
| ChatGPT | 4,12 | 2 | 1 |
| Qwen | 3,75 | 3 | 4 |
| Mistral | 3,17 (3 görsel) | 4 | Bilinmiyor |
| Bing | 2,62 | 5 | 3 |

**Ölçütlerim ne kadar farklı?** Ben promptta istenen kurallara (yazı olmasın, 16:9 olsun) uyulup uyulmadığını da puanladım. Bing'in düşük kalmasının ana nedeni bu.

**Neden uyuşuyor ya da uyuşmuyor?**

Ölçüt puanlarında Gemini az farkla önde, ama kişisel olarak en çok ChatGPT'yi beğendim. Yani kendi seçimim benchmark'ın birincisiyle uyuşuyor. ChatGPT'nin resmi daha geniş bir yelpazedendi ve "canlılar" denildiğinde ekstradan hayvan getiren tek model oldu.
