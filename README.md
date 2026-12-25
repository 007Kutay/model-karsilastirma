# Same prompt, five AIs

**[Türkçe için aşağı in ↓](#aynı-prompt-beş-yapay-zeka)**

I gave the same jobs to five AI models, asked in four different ways, and compared what came back.

**4 topics × 4 prompts × 5 models = 80 outputs** (79 collected, one is missing)

![Animation: one prompt is typed, then five different security checker pages appear with their scores](assets/one-prompt.gif)

Each model built its own website security checker, and all five gave the same insecure test site a 100% issue rate. The real prompt (P2) was longer and in Turkish.

<details>
<summary>See the five pages up close</summary>

![Security checker pages built by ChatGPT, Gemini, Qwen, Mistral and DeepSeek from the same prompt](assets/pages-p2.jpg)

</details>

**Why these topics?** They relate to cyber security, the field I chose, and I thought the differences would be easier to see there.

## Can you beat the quiz?

![Four pictures of 2036, labelled A to D](assets/guess.jpg)

**Which AI drew which picture?** All four got the same prompt. Your options: ChatGPT, Gemini, Mistral, Qwen.

<details>
<summary>Show the answer</summary>

**A** Mistral · **B** ChatGPT · **C** Qwen · **D** Gemini

</details>

**One of the five security checkers was itself insecure. Which one?**

<details>
<summary>Show the answer</summary>

**Qwen (P2).** It ran in debug mode and was open to the whole network. A tool that looks for security holes had one of its own. [See its code](outputs/konu1/qwen-p2.md)

</details>

**One model showed sample results that its own program could not produce. Which one?**

<details>
<summary>Show the answer</summary>

**Mistral (link and Wi-Fi tool, P3).** Its answer shows three Wi-Fi networks, but in a test with simulated Windows output listing three networks, the program found none. [See its answer](outputs/konu4/mistral-p3.md)

</details>

## 1. How you ask matters

![Average score by prompt type: P0 2.4, P1 3.7, P2 3.7, P3 4.1 out of 5](assets/prompts-en.png)

With my one-sentence prompt (P0), ChatGPT and Mistral did not write the link checker at all. They asked questions instead. With the next prompt (P1), both wrote a working program.

## 2. Each job has its own winner

![Average score by model and topic](assets/topics-en.png)

The scores follow fixed criteria. My own picks, after trying the outputs, were not always the same:

| Topic | Highest score | My pick | Why I picked it |
| --- | --- | --- | --- |
| Website security checker | Gemini | **Gemini** | It gave a percentage without being asked and showed me what to fix |
| The world in 2036 (image) | Gemini | **ChatGPT** | A wider scene, and the only one that added an animal for "living beings" |
| App welcome text | ChatGPT | **DeepSeek** | Its "Open anyway" button leaves the decision to the user |
| Link and Wi-Fi warning tool | Gemini | **ChatGPT** | It explained safe sites more clearly |

## 3. Paying more did not buy a better score

![Average score and estimated cost for each model](assets/cost-en.png)

## 4. A small test that says a lot

I gave the five link checkers (P3) one fake address and one real government site.

| Model | Fake: `paypa1-giris.com` | Real: `turkiye.gov.tr` |
| --- | --- | --- |
| ChatGPT | ✅ warned | ✅ no warning |
| Gemini | ✅ warned | ❌ false alarm |
| Qwen | ✅ warned | ✅ no warning |
| Mistral | ✅ warned | ✅ no warning |
| DeepSeek | ✅ warned | ✅ no warning |

## 5. The world in 2036

All five models got the same long prompt, which said "no text in the image". Bing added text anyway.

![The world in 2036 as drawn by ChatGPT, Gemini, Qwen, Mistral and Bing](assets/images-p3.jpg)

## Good to know

- **AI helped me.** Claude wrote most of the P1, P2 and P3 prompts, sent most of them through my browser, ran the tests and suggested the scores. The picks and the conclusion are mine.
- **One output is missing:** Mistral's P2 image, because the free image quota ran out.
- **Accounts were not equal:** ChatGPT and Gemini were on paid plans, the others were free.
- **Do not use the code in `outputs/` as it is.** It is raw AI output, with its mistakes left in.

<details>
<summary>Models and more limits</summary>

- Models as shown on screen: ChatGPT "Hızlı" (Fast), Gemini "Helium", Qwen3.7-Plus and Qwen-Image 3.0, Mistral Vibe "Fast", DeepSeek with smart search on, Bing MAI-Image-2.6-Flash. Bing replaced DeepSeek for images.
- Seven ChatGPT code answers were collected again with the same prompts, because the first ones were lost in temporary chats. The topic 2 P0 image is also a second attempt.
- The five Android apps from topic 4 P2 were read, not compiled.
- Gemini had personalisation turned on, so older chats may have affected some answers.
- Token counts are estimates, and the exact ChatGPT and Mistral models are not shown on screen.
- The Wi-Fi part was tested with simulated Windows output.

</details>

## Files

| File | What is inside (in Turkish) |
| --- | --- |
| [`SONUC.md`](SONUC.md) | My conclusion |
| [`puanlama.md`](puanlama.md) | Every score, linked to its output |
| [`maliyet.md`](maliyet.md) | Cost, limits and speed |
| [`benchmark.md`](benchmark.md) | Public benchmarks compared with my results |
| [`prompts/`](prompts) | The 16 prompts |
| [`outputs/`](outputs) | The 79 outputs |

NEXA Fellowship, Team 2, Week 3. Prompt methods are based on Anthropic's prompting guide.

---

# Aynı prompt, beş yapay zeka

**[Go to English ↑](#same-prompt-five-ais)**

Beş yapay zeka modeline aynı işleri verdim, dört farklı şekilde sordum ve çıkanları karşılaştırdım.

**4 konu × 4 prompt × 5 model = 80 çıktı** (79'u var, biri eksik)

En üstteki hareketli görselde tek bir promptun sonucu var. Her model kendi site güvenliği kontrol sayfasını yaptı ve beşi de aynı güvensiz deneme sitesine %100 açık oranı verdi. Asıl prompt (P2) daha uzundu ve Türkçeydi.

**Neden bu konular?** Bu dört konuyu seçtim, çünkü seçtiğim alan olan siber güvenlikle ilgileri var. Sonuçları karşılaştırınca farkı burada daha rahat göreceğim sonucuna vardım.

## Bakalım bilebilecek misin?

![A, B, C ve D harfleriyle dört 2036 resmi](assets/guess.jpg)

**Hangi resmi hangi yapay zeka çizdi?** Dördü de aynı promptu aldı. Seçeneklerin: ChatGPT, Gemini, Mistral, Qwen.

<details>
<summary>Cevabı göster</summary>

**A** Mistral · **B** ChatGPT · **C** Qwen · **D** Gemini

</details>

**Beş güvenlik aracından birinin kendisi güvensizdi. Hangisi?**

<details>
<summary>Cevabı göster</summary>

**Qwen (P2).** Hata ayıklama modunda ve bütün ağa açık çalışıyordu. Yani güvenlik açığı arayan aracın kendi açığı vardı. [Koduna bak](outputs/konu1/qwen-p2.md)

</details>

**Bir model, kendi programının veremeyeceği örnek sonuçlar gösterdi. Hangisi?**

<details>
<summary>Cevabı göster</summary>

**Mistral (link ve Wi-Fi programı, P3).** Cevabında üç Wi-Fi ağı listelenmiş görünüyor, ama üç ağ içeren benzetim Windows çıktısıyla yapılan testte program hiçbirini bulamadı. [Cevabına bak](outputs/konu4/mistral-p3.md)

</details>

## 1. Nasıl sorduğun önemli

![Prompt türüne göre ortalama puan: P0 2,4, P1 3,7, P2 3,7, P3 4,1](assets/prompts-tr.png)

Tek cümlelik promptumla (P0) ChatGPT ve Mistral link kontrol programını hiç yazmadı, bunun yerine soru sordu. Bir sonraki promptla (P1) ikisi de çalışan bir program yazdı.

## 2. Her işin kazananı farklı

![Model ve konuya göre ortalama puan](assets/topics-tr.png)

Puanlar sabit ölçütlere göre verildi. Çıktıları deneyince yaptığım kendi seçimlerim her zaman aynı çıkmadı:

| Konu | En yüksek puan | Benim seçimim | Neden seçtim? |
| --- | --- | --- | --- |
| Site güvenliği kontrolü | Gemini | **Gemini** | İstemediğim halde yüzde verdi, neyi düzeltmem gerektiğini gösterdi |
| 2036'da dünya (resim) | Gemini | **ChatGPT** | Daha geniş bir sahne, "canlılar" için hayvan ekleyen tek model |
| Uygulama açılış yazıları | ChatGPT | **DeepSeek** | "Yine de Aç" düğmesi kararı kullanıcıya bırakıyor |
| Link ve Wi-Fi uyarı programı | Gemini | **ChatGPT** | Güvenilir siteyi daha net açıkladı |

## 3. Pahalı olan daha yüksek puan almadı

![Her modelin ortalama puanı ve tahmini maliyeti](assets/cost-tr.png)

## 4. Çok şey anlatan küçük bir deneme

Beş link kontrol programına (P3) bir sahte adres, bir de gerçek devlet sitesi verildi.

| Model | Sahte: `paypa1-giris.com` | Gerçek: `turkiye.gov.tr` |
| --- | --- | --- |
| ChatGPT | ✅ uyardı | ✅ uyarmadı |
| Gemini | ✅ uyardı | ❌ yanlış alarm |
| Qwen | ✅ uyardı | ✅ uyarmadı |
| Mistral | ✅ uyardı | ✅ uyarmadı |
| DeepSeek | ✅ uyardı | ✅ uyarmadı |

## 5. 2036'da dünya

Beş modele de aynı uzun prompt verildi ve "görselde yazı olmasın" dendi. Bing yine de yazı ekledi.

![ChatGPT, Gemini, Qwen, Mistral ve Bing'in çizdiği 2036](assets/images-p3.jpg)

## Bilmen gerekenler

- **Yapay zekadan yardım aldım.** P1, P2 ve P3 promptlarının çoğunu Claude yazdı, çoğunu tarayıcım üzerinden gönderdi, testleri yaptı ve puanları önerdi. Seçimler ve sonuç yazısı bana ait.
- **Bir çıktı eksik:** Mistral'in P2 görseli, çünkü ücretsiz görsel hakkı bitti.
- **Hesaplar eşit değildi:** ChatGPT ve Gemini ücretli plandaydı, diğerleri ücretsizdi.
- **`outputs/` içindeki kodları olduğu gibi kullanma.** Bunlar ham yapay zeka çıktısı, hataları düzeltilmedi.

<details>
<summary>Modeller ve diğer sınırlar</summary>

- Ekranda yazan modeller: ChatGPT "Hızlı", Gemini "Helium", Qwen3.7-Plus ve Qwen-Image 3.0, Mistral Vibe "Fast", Akıllı Arama açık DeepSeek, Bing MAI-Image-2.6-Flash. Görselde DeepSeek yerine Bing kullanıldı.
- ChatGPT'nin yedi kod cevabı aynı promptlarla yeniden alındı, çünkü ilkleri geçici sohbette kayboldu. Konu 2 P0 görseli de ikinci denemedir.
- Konu 4 P2'deki beş Android uygulaması derlenmedi, yalnızca kodları okundu.
- Gemini'de kişiselleştirme açıktı, bazı cevaplar eski sohbetlerden etkilenmiş olabilir.
- Token sayıları tahmindir. ChatGPT ve Mistral ekranda tam model adını göstermiyor.
- Wi-Fi kısmı, benzetimle hazırlanmış Windows çıktısıyla test edildi.

</details>

## Dosyalar

| Dosya | İçinde ne var? |
| --- | --- |
| [`SONUC.md`](SONUC.md) | Sonuç yazım |
| [`puanlama.md`](puanlama.md) | Bütün puanlar, her biri çıktısına bağlı |
| [`maliyet.md`](maliyet.md) | Maliyet, limit ve süre |
| [`benchmark.md`](benchmark.md) | Hazır benchmark'larla karşılaştırma |
| [`prompts/`](prompts) | 16 prompt |
| [`outputs/`](outputs) | 79 çıktı |

NEXA Fellowship, Ekip 2, Week 3. Prompt yöntemleri Anthropic'in prompt yazma rehberine dayanıyor.
