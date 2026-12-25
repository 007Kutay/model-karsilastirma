# Puanlama

Her ölçüt 0, 0,5 veya 1 puan. Toplam 5 üzerinden. Testleri ve ilk puan önerilerini Claude hazırladı.

**Test yöntemi:** Konu 1 kodları, biri iyi biri kötü ayarlanmış iki yerel deneme sitesinde çalıştırıldı. Konu 4 programlarına örnek adresler ve benzetimle hazırlanmış bir Wi-Fi listesi verildi. Konu 4 P2'deki Android uygulamaları derlenmedi, yalnızca kodları okundu. Bu yüzden beşi de "Çalışıyor" ölçütünden 0,5 aldı.

**Sınır:** Wi-Fi testi İngilizce Windows çıktısına göre yapıldı. Türkçe Windows'ta alan adları farklı olduğu için bazı programlar şifresiz ağı tanımayabilir.

Maliyet, o konudaki 4 promptun toplamıdır ve token fiyatından hesaplandı (1 sent = 0,01 $). * işaretlilerde model veya fiyat varsayımdır, ayrıntısı `maliyet.md` dosyasında. Süreler yaklaşıktır. Puanlara tıklayınca çıktı açılır.

## Konu 1: Site güvenlik kontrolü (kod)

Ölçütler: Çalışıyor · İsteğe uyuyor · Sonuçlar gerçek · Anlaşılır · Düzeltmesiz kullanılır

| Model | P0 | P1 | P2 | P3 | Ortalama | Maliyet | Süre | En iyi olduğu iş |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ChatGPT | [2](outputs/konu1/chatgpt-p0.md) | [5](outputs/konu1/chatgpt-p1.md) | [5](outputs/konu1/chatgpt-p2.md) | [5](outputs/konu1/chatgpt-p3.md) | 4,25 | 0,46 sent* | ~20 sn - 1 dk | Dürüst ve temkinli kontrol aracı |
| Gemini | [2,5](outputs/konu1/gemini-p0.md) | [5](outputs/konu1/gemini-p1.md) | [5](outputs/konu1/gemini-p2.md) | [5](outputs/konu1/gemini-p3.md) | 4,38 | 16,95 sent | ~20 sn | Eksiksiz, hemen çalışan sayfa |
| Qwen | [2,5](outputs/konu1/qwen-p0.md) | [4](outputs/konu1/qwen-p1.md) | [3,5](outputs/konu1/qwen-p2.md) | [5](outputs/konu1/qwen-p3.md) | 3,75 | 2,80 sent | ~20 sn - 1 dk+ | Kuralları net verilen kod (P3) |
| Mistral | [1,5](outputs/konu1/mistral-p0.md) | [3,5](outputs/konu1/mistral-p1.md) | [4](outputs/konu1/mistral-p2.md) | [4,5](outputs/konu1/mistral-p3.md) | 3,38 | 3,62 sent* | ~30 sn | Kuralları net verilen kod (P3) |
| DeepSeek | [2](outputs/konu1/deepseek-p0.md) | [3](outputs/konu1/deepseek-p1.md) | [4](outputs/konu1/deepseek-p2.md) | [4](outputs/konu1/deepseek-p3.md) | 3,25 | 0,86 sent | ~20 sn | Ucuz ilk taslak, denetim şart |

## Konu 2: 2036'da dünya (resim)

Ölçütler: İsteğe uyuyor · 2036 ve yapay zeka anlaşılıyor · Gerçekçi, hatasız · Özgün · Düzeltmesiz kullanılır

| Model | P0 | P1 | P2 | P3 | Ortalama | Maliyet | Süre | En iyi olduğu iş |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ChatGPT | [3](outputs/konu2/chatgpt-p0.jpg) | [4,5](outputs/konu2/chatgpt-p1.jpg) | [4,5](outputs/konu2/chatgpt-p2.jpg) | [4,5](outputs/konu2/chatgpt-p3.jpg) | 4,12 | 10 - 84 sent* | ölçülmedi | Sinematik, atmosferli sahne |
| Gemini | [4](outputs/konu2/gemini-p0.jpg) | [4,5](outputs/konu2/gemini-p1.jpg) | [4,5](outputs/konu2/gemini-p2.jpg) | [5](outputs/konu2/gemini-p3.jpg) | 4,5 | 13,4 sent* | ölçülmedi | Kurala uyan, gerçekçi sahne |
| Qwen | [4](outputs/konu2/qwen-p0.jpg) | [3](outputs/konu2/qwen-p1.jpg) | [4](outputs/konu2/qwen-p2.jpg) | [4](outputs/konu2/qwen-p3.jpg) | 3,75 | 12 sent | 1-2 dk | Farklı, özgün atmosfer |
| Mistral | [3](outputs/konu2/mistral-p0.jpg) | [3,5](outputs/konu2/mistral-p1.jpg) | eksik | [3](outputs/konu2/mistral-p3.jpg) | 3,17 | bilinmiyor | ~20-30 sn | Manzara ve ışık |
| Bing | [2,5](outputs/konu2/bing-p0.jpg) | [3](outputs/konu2/bing-p1.jpg) | [3](outputs/konu2/bing-p2.jpg) | [2](outputs/konu2/bing-p3.jpg) | 2,62 | 31 sent (16 görsel) | ~30 sn | Yazılı afiş |

## Konu 3: KareKontrol açılış yazıları (ürün)

Ölçütler: İsteğe uyuyor · Türkçesi doğal · Kısa ve net · Abartılı söz yok · Düzeltmesiz kullanılır

| Model | P0 | P1 | P2 | P3 | Ortalama | Maliyet | Süre | En iyi olduğu iş |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ChatGPT | [4](outputs/konu3/chatgpt-p0.md) | [4,5](outputs/konu3/chatgpt-p1.md) | [4,5](outputs/konu3/chatgpt-p2.md) | [4,5](outputs/konu3/chatgpt-p3.md) | 4,38 | 0,06 sent* | ~20 sn | Kısa, abartısız metin |
| Gemini | [3](outputs/konu3/gemini-p0.md) | [3](outputs/konu3/gemini-p1.md) | [3,5](outputs/konu3/gemini-p2.md) | [5](outputs/konu3/gemini-p3.md) | 3,62 | 1,31 sent | ~20 sn | Kural verilince en iyi metin (P3) |
| Qwen | [1,5](outputs/konu3/qwen-p0.md) | [2,5](outputs/konu3/qwen-p1.md) | [3](outputs/konu3/qwen-p2.md) | [4,5](outputs/konu3/qwen-p3.md) | 2,88 | 0,49 sent | ~20 sn - 1 dk+ | Fikir ve seçenek üretmek |
| Mistral | [2,5](outputs/konu3/mistral-p0.md) | [3](outputs/konu3/mistral-p1.md) | [3,5](outputs/konu3/mistral-p2.md) | [4](outputs/konu3/mistral-p3.md) | 3,25 | 0,30 sent* | ~30 sn | Kısa tablo metni (P3) |
| DeepSeek | [2,5](outputs/konu3/deepseek-p0.md) | [3,5](outputs/konu3/deepseek-p1.md) | [2,5](outputs/konu3/deepseek-p2.md) | [4](outputs/konu3/deepseek-p3.md) | 3,12 | 0,09 sent | ~20 sn | Samimi, kısa metin |

## Konu 4: Link ve Wi-Fi uyarı programı (proje)

Ölçütler: Çalışıyor · İsteğe uyuyor · Şüpheliyi yakalıyor · Yanlış alarm az · Düzeltmesiz kullanılır

| Model | P0 | P1 | P2 | P3 | Ortalama | Maliyet | Süre | En iyi olduğu iş |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ChatGPT | [0](outputs/konu4/chatgpt-p0.md) | [4](outputs/konu4/chatgpt-p1.md) | [3,5](outputs/konu4/chatgpt-p2.md) | [4,5](outputs/konu4/chatgpt-p3.md) | 3 | 0,50 sent* | ~30 sn - 1,5 dk | Dengeli uyarı: yakalıyor, yanlış alarm az |
| Gemini | [4](outputs/konu4/gemini-p0.md) | [3,5](outputs/konu4/gemini-p1.md) | [3,5](outputs/konu4/gemini-p2.md) | [3,5](outputs/konu4/gemini-p3.md) | 3,62 | 6,97 sent | ~20 sn | Eksik istekten bile çalışan program |
| Qwen | [1,5](outputs/konu4/qwen-p0.md) | [4](outputs/konu4/qwen-p1.md) | [3](outputs/konu4/qwen-p2.md) | [4](outputs/konu4/qwen-p3.md) | 3,12 | 1,61 sent | ~20 sn - 1 dk+ | Sade komut satırı aracı |
| Mistral | [0](outputs/konu4/mistral-p0.md) | [4](outputs/konu4/mistral-p1.md) | [3](outputs/konu4/mistral-p2.md) | [3](outputs/konu4/mistral-p3.md) | 2,5 | 2,96 sent* | ~30 sn | Link analizi (Wi-Fi değil) |
| DeepSeek | [2](outputs/konu4/deepseek-p0.md) | [2,5](outputs/konu4/deepseek-p1.md) | [3](outputs/konu4/deepseek-p2.md) | [3,5](outputs/konu4/deepseek-p3.md) | 2,75 | 0,75 sent | ~20 sn | Ayrıntılı açıklama |

## Prompt yöntemlerinin ortalaması

| Model | P0 | P1 | P2 | P3 |
| --- | --- | --- | --- | --- |
| ChatGPT | 2,25 | 4,5 | 4,38 | 4,62 |
| Gemini | 3,38 | 4 | 4,12 | 4,62 |
| Qwen | 2,38 | 3,38 | 3,38 | 4,38 |
| Mistral | 1,75 | 3,5 | 3,5 | 3,62 |
| DeepSeek | 2,17 | 3 | 3,17 | 3,83 |
| Bing | 2,5 | 3 | 3 | 2 |
| **Hepsi** | **2,4** | **3,67** | **3,71** | **4,12** |

DeepSeek'in ortalaması görsel konusunu, Bing'inki diğer üç konuyu içermez.

## Hangi prompt yöntemi hangi modelde işe yaradı?

Resimlerde genel olarak çok bir fark görmedim. Sadece bazı modeller biraz daha kuş bakışı görseller ve yazı gibi ekranı dolduracak, karışıklığa yol açacak şeyler eklemiş.
