# ChatGPT (Hızlı) · Konu 4 · P2

# **Kotlin ile Android Wi-Fi ve Link Güvenlik Uygulaması**

Uygulamanın adını **SafeConnect** olarak belirleyelim. Android Studio ile geliştirilecek, internet üzerindeki bir sunucuya ihtiyaç duymadan yerel kara liste üzerinden kontrol yapabilecek.

Uygulamanın özellikleri:

- Kullanıcının girdiği bağlantıyı (URL) kontrol etme.
- Kamera ile QR kod okutma.
- Çevredeki Wi-Fi ağlarını listeleme.
- URL, alan adı, Wi-Fi adı (SSID) ve BSSID kara liste kontrolü.
- Şüpheli bağlantılarda **“Kötü amaçlı yazılım olabilir”** uyarısı.
- Devam etmek isteyen kullanıcıya ikinci kez **“Emin misin?”** onayı.
- Onay sonrasında tarayıcıya veya Android Wi-Fi bağlantı ekranına yönlendirme.

## **1. Uygulamanın arayüzü**

# **SafeConnect**

Bağlantı ve Wi-Fi güvenlik kontrolü

[https://ornek-site.com](https://ornek-site.com?utm_source=chatgpt.com)

Bağlantıyı kontrol et

QR kod okut

### **Çevredeki Wi-Fi ağları**

Ev_WiFi

Kara listede yok

Free_WiFi_Test

Şüpheli ağ

Ofis_WiFi

Kara listede yok

Tasarlanan ana ekranın örnek görünümü

Etkileşimli uyarı demosu

## **Kötü amaçlı yazılım olabilir**

Bu bağlantı veya Wi-Fi ağı kara listede bulunuyor. Devam etmek riskli olabilir.

VazgeçYine de devam et

**Önemli:** Kara liste kontrolü bir antivirüs taraması değildir. Bir adresin kara listede bulunmaması güvenli olduğunu kanıtlamaz. Android'in güvenlik kısıtlamaları nedeniyle Wi-Fi bağlantısını sistem ekranı üzerinden kullanıcı gerçekleştirecektir.

## **2. Android Studio projesini oluşturma**

[Android Studio'yu indir](https://developer.android.com/studio?utm_source=chatgpt.com) ve aşağıdaki ayarlarla yeni proje oluştur.

| Ayar                | Değer                   |
| ------------------- | ----------------------- |
| Project Template    | Empty Views Activity    |
| Name                | SafeConnect             |
| Package name        | com.example.safeconnect |
| Language            | Kotlin                  |
| Minimum SDK         | API 26 – Android 8.0    |
| Build configuration | Kotlin DSL              |

Projenin temel dosya yapısı şöyle olacak:

```plaintext
SafeConnect/
└── app/
    ├── build.gradle.kts
    └── src/main/
        ├── AndroidManifest.xml
        ├── assets/
        │   └── blacklist.json
        └── java/com/example/safeconnect/
            └── MainActivity.kt
```

Arayüzü doğrudan Kotlin ile oluşturacağımız için ayrıca XML tasarımı yazman gerekmiyor.

## **3. Gerekli kütüphaneler**

`app/build.gradle.kts` dosyasını aç. Mevcut `dependencies` bölümüne aşağıdaki kütüphaneleri ekle.

```kotlin
dependencies {
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("androidx.core:core-ktx:1.13.1")
    implementation("com.journeyapps:zxing-android-embedded:4.3.0")
}
```

ZXing kütüphanesi QR kod okutmak için kullanılacak. Ekledikten sonra Android Studio'da **Sync Now** seçeneğine bas.

## **4. Android izinleri**

`app/src/main/AndroidManifest.xml` dosyasının içeriğini aşağıdaki şekilde düzenle.

```xml
<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.ACCESS_WIFI_STATE" />
    <uses-permission android:name="android.permission.CHANGE_WIFI_STATE" />
    <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />
    <uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" />
    <uses-permission android:name="android.permission.CAMERA" />

    <uses-feature
        android:name="android.hardware.camera"
        android:required="false" />

    <application
        android:allowBackup="false"
        android:label="SafeConnect"
        android:theme="@style/Theme.AppCompat.DayNight.NoActionBar">

        <activity
            android:name=".MainActivity"
            android:exported="true">

            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>

        </activity>
    </application>

</manifest>
```

Android, çevredeki Wi-Fi ağlarının taranabilmesi için hassas konum izni ve konum hizmetinin açık olmasını gerektirebilir. Kamera izni ise QR okutmak için kullanılacak.

## **5. Kara liste dosyası (blacklist.json)**

`app/src/main/` altında `assets` isimli bir klasör oluştur. İçerisine `blacklist.json` dosyasını ekle.

```json
{
  "domains": [
    "malware-test.example",
    "phishing-test.example",
    "fake-login.example"
  ],
  "urls": [
    "https://blocked.example/login"
  ],
  "wifi_ssids": [
    "Free_WiFi_Test",
    "Fake_Hotspot_Test",
    "Suspicious_WiFi"
  ],
  "wifi_bssids": [
    "02:00:00:00:00:01",
    "02:00:00:00:00:02"
  ]
}
```

| Alan        | Görevi                               |
| ----------- | ------------------------------------ |
| domains     | Engellenen alan adları               |
| urls        | Engellenen tam bağlantılar           |
| wifi_ssids  | Şüpheli Wi-Fi isimleri               |
| wifi_bssids | Şüpheli erişim noktası MAC adresleri |

Buradaki değerler güvenli test amacıyla oluşturulmuş örneklerdir. Gerçek tehdit istihbaratı içermez.

## **6. Ana Kotlin kodu (MainActivity.kt)**

Aşağıdaki kod uygulamanın arayüzünü, QR okuyucusunu, Wi-Fi taramasını, kara liste sorgulamasını ve çift aşamalı güvenlik onayını içerir.

```kotlin
package com.example.safeconnect

import android.Manifest
import android.annotation.SuppressLint
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageManager
import android.graphics.Color
import android.net.Uri
import android.net.wifi.WifiManager
import android.os.Bundle
import android.provider.Settings
import android.view.ViewGroup
import android.widget.*
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.ContextCompat
import com.journeyapps.barcodescanner.ScanContract
import com.journeyapps.barcodescanner.ScanOptions
import org.json.JSONObject
import java.net.URI
import java.net.IDN
import java.util.Locale

class MainActivity : AppCompatActivity() {

    private lateinit var urlInput: EditText
    private lateinit var wifiList: LinearLayout
    private lateinit var status: TextView
    private lateinit var wifiManager: WifiManager

    private var blockedDomains = emptySet<String>()
    private var blockedUrls = emptySet<String>()
    private var blockedSSIDs = emptySet<String>()
    private var blockedBSSIDs = emptySet<String>()
    private var blacklistReady = false

    // QR kod okuyucu
    private val qrLauncher =
        registerForActivityResult(ScanContract()) { result ->
            result.contents?.let { content ->
                urlInput.setText(content)
                checkUrl(content)
            }
        }

    // Wi-Fi tarama sonuçlarını dinle
    private val wifiReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context, intent: Intent) {
            val updated = intent.getBooleanExtra(
                WifiManager.EXTRA_RESULTS_UPDATED, false
            )
            showWifiNetworks(updated)
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        wifiManager = applicationContext
            .getSystemService(Context.WIFI_SERVICE) as WifiManager

        createInterface()
        loadBlacklist()
    }

    override fun onStart() {
        super.onStart()

        ContextCompat.registerReceiver(
            this,
            wifiReceiver,
            IntentFilter(WifiManager.SCAN_RESULTS_AVAILABLE_ACTION),
            ContextCompat.RECEIVER_EXPORTED
        )
    }

    override fun onStop() {
        unregisterReceiver(wifiReceiver)
        super.onStop()
    }

    private fun dp(value: Int): Int {
        return (value * resources.displayMetrics.density).toInt()
    }

    // Kullanıcı arayüzü
    private fun createInterface() {
        val scroll = ScrollView(this)

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(24), dp(20), dp(24))
            setBackgroundColor(Color.parseColor("#101827"))
        }

        scroll.addView(root)

        root.addView(TextView(this).apply {
            text = "🛡 SafeConnect"
            textSize = 30f
            setTextColor(Color.WHITE)
        })

        root.addView(TextView(this).apply {
            text = "Link ve Wi-Fi güvenlik kontrolü"
            textSize = 15f
            setTextColor(Color.LTGRAY)
            setPadding(0, dp(8), 0, dp(20))
        })

        urlInput = EditText(this).apply {
            hint = "https://ornek-site.com"
            setTextColor(Color.WHITE)
            setHintTextColor(Color.LTGRAY)
            inputType = android.text.InputType.TYPE_CLASS_TEXT or
                android.text.InputType.TYPE_TEXT_VARIATION_URI
            setSingleLine(true)
        }

        root.addView(urlInput)

        root.addView(Button(this).apply {
            text = "Bağlantıyı kontrol et"
            setOnClickListener {
                checkUrl(urlInput.text.toString())
            }
        })

        root.addView(Button(this).apply {
            text = "QR kod okut"
            setOnClickListener { scanQR() }
        })

        root.addView(TextView(this).apply {
            text = "Çevredeki Wi-Fi ağları"
            textSize = 22f
            setTextColor(Color.WHITE)
            setPadding(0, dp(24), 0, dp(8))
        })

        root.addView(Button(this).apply {
            text = "Wi-Fi ağlarını tara"
            setOnClickListener { scanWifi() }
        })

        status = TextView(this).apply {
            text = "Tarama bekleniyor..."
            setTextColor(Color.LTGRAY)
            setPadding(0, dp(10), 0, dp(10))
        }

        root.addView(status)

        wifiList = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
        }

        root.addView(wifiList)
        setContentView(scroll)
    }

    // JSON kara listesini yükle
    private fun loadBlacklist() {
        try {
            val raw = assets.open("blacklist.json")
                .bufferedReader().use { it.readText() }

            val json = JSONObject(raw)

            fun readSet(key: String): Set<String> {
                val array = json.getJSONArray(key)

                return (0 until array.length()).map {
                    array.getString(it)
                }.toSet()
            }

            blockedDomains = readSet("domains").map {
                it.lowercase(Locale.ROOT).trimEnd('.')
            }.toSet()

            blockedUrls = readSet("urls")
            blockedSSIDs = readSet("wifi_ssids")

            blockedBSSIDs = readSet("wifi_bssids").map {
                it.lowercase(Locale.ROOT)
            }.toSet()

            blacklistReady = true

        } catch (e: Exception) {
            blacklistReady = false
            status.text = "Kara liste yüklenemedi!"

            toast("Kara liste dosyasını kontrol edin.")
        }
    }

    // URL kontrolü
    private fun checkUrl(input: String) {

        if (!blacklistReady) {
            toast("Kara liste kullanılamıyor.")
            return
        }

        val raw = input.trim()

        if (raw.isEmpty()) {
            toast("Lütfen bir bağlantı girin.")
            return
        }

        val url = if (
            Regex("^[a-zA-Z][a-zA-Z0-9+.-]*:")
                .containsMatchIn(raw)
        ) raw else "https://$raw"

        val uri = try {
            URI(url)
        } catch (e: Exception) {
            toast("Geçersiz bağlantı.")
            return
        }

        val scheme = uri.scheme?.lowercase(Locale.ROOT)

        // HTTP ve HTTPS dışındaki bağlantıları açma
        if (scheme !in listOf("http", "https") ||
            uri.host == null ||
            uri.rawUserInfo != null
        ) {
            toast("Yalnızca geçerli HTTP/HTTPS adresleri desteklenir.")
            return
        }

        val host = try {
            IDN.toASCII(uri.host)
                .lowercase(Locale.ROOT)
                .trimEnd('.')
        } catch (e: Exception) {
            toast("Geçersiz alan adı.")
            return
        }

        // Alan adı ve alt alan adı kontrolü
        val domainBlocked = blockedDomains.any { domain ->
            host == domain || host.endsWith(".$domain")
        }

        val urlBlocked = url in blockedUrls

        val suspicious = domainBlocked || urlBlocked

        if (suspicious) {
            showWarning(
                "Bu bağlantı kara listede bulunuyor:\n\n$url"
            ) {
                openUrl(url)
            }
        } else {
            AlertDialog.Builder(this)
                .setTitle("Kara listede bulunamadı")
                .setMessage(
                    "$url\n\nBu sonuç bağlantının güvenli " +
                    "olduğunu garanti etmez."
                )
                .setNegativeButton("Kapat", null)
                .setPositiveButton("Bağlantıyı aç") { _, _ ->
                    openUrl(url)
                }
                .show()
        }
    }

    // QR kod okutma
    private fun scanQR() {
        val options = ScanOptions().apply {
            setDesiredBarcodeFormats(ScanOptions.QR_CODE)
            setPrompt("QR kodu kameraya gösterin")
            setBeepEnabled(true)
            setOrientationLocked(false)
        }

        qrLauncher.launch(options)
    }

    // Konum izni kontrolü
    private fun hasLocationPermission(): Boolean {
        return ContextCompat.checkSelfPermission(
            this,
            Manifest.permission.ACCESS_FINE_LOCATION
        ) == PackageManager.PERMISSION_GRANTED
    }

    // Wi-Fi ağlarını tara
    @SuppressLint("MissingPermission")
    @Suppress("DEPRECATION")
    private fun scanWifi() {

        if (!blacklistReady) {
            toast("Kara liste kullanılamıyor.")
            return
        }

        if (!hasLocationPermission()) {
            requestPermissions(
                arrayOf(
                    Manifest.permission.ACCESS_FINE_LOCATION,
                    Manifest.permission.ACCESS_COARSE_LOCATION
                ),
                100
            )
            return
        }

        if (!wifiManager.isWifiEnabled) {
            toast("Önce Wi-Fi özelliğini açın.")
            openWifiSettings()
            return
        }

        status.text = "Wi-Fi ağları taranıyor..."

        try {
            val started = wifiManager.startScan()

            if (!started) {
                showWifiNetworks(false)
            }
        } catch (e: SecurityException) {
            status.text = "Tarama izni bulunmuyor."
        }
    }

    // Wi-Fi sonuçlarını listele
    @SuppressLint("MissingPermission")
    @Suppress("DEPRECATION")
    private fun showWifiNetworks(updated: Boolean) {

        if (!hasLocationPermission() || !blacklistReady) {
            return
        }

        wifiList.removeAllViews()

        val networks = try {
            wifiManager.scanResults.sortedByDescending { it.level }
        } catch (e: SecurityException) {
            status.text = "Wi-Fi sonuçları okunamadı."
            return
        }

        status.text = if (updated) {
            "${networks.size} erişim noktası bulundu."
        } else {
            "Yeni tarama alınamadı. " +
            "${networks.size} önbellek sonucu gösteriliyor."
        }

        for (network in networks) {

            val ssid = network.SSID.orEmpty()
            val bssid = network.BSSID.orEmpty()

            val suspicious =
                ssid in blockedSSIDs ||
                bssid.lowercase(Locale.ROOT) in blockedBSSIDs

            val name = ssid.ifBlank { "Gizli ağ" }

            val securityStatus = if (suspicious) {
                "⚠ Şüpheli ağ"
            } else {
                "Kara listede yok"
            }

            val item = TextView(this).apply {
                text = "📶 $name\n" +
                    "BSSID: $bssid\n" +
                    "Sinyal: ${network.level} dBm\n" +
                    securityStatus

                textSize = 15f

                setTextColor(
                    if (suspicious)
                        Color.parseColor("#FF7777")
                    else Color.parseColor("#DDFFDD")
                )

                setBackgroundColor(
                    Color.parseColor("#202C3E")
                )

                setPadding(dp(14), dp(14), dp(14), dp(14))

                layoutParams = LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT,
                    ViewGroup.LayoutParams.WRAP_CONTENT
                ).apply {
                    bottomMargin = dp(8)
                }

                setOnClickListener {
                    if (suspicious) {
                        showWarning(
                            "$name ağı kara listede bulunuyor."
                        ) {
                            openWifiSettings()
                        }
                    } else {
                        AlertDialog.Builder(this@MainActivity)
                            .setTitle(name)
                            .setMessage(
                                "Ağ kara listede bulunamadı.\n" +
                                "Bu, güvenli olduğunu garanti etmez."
                            )
                            .setNegativeButton("İptal", null)
                            .setPositiveButton("Wi-Fi ayarlarını aç") {
                                _, _ -> openWifiSettings()
                            }
                            .show()
                    }
                }
            }

            wifiList.addView(item)
        }
    }

    // Birinci güvenlik uyarısı
    private fun showWarning(
        message: String,
        onContinue: () -> Unit
    ) {
        AlertDialog.Builder(this)
            .setTitle("Kötü amaçlı yazılım olabilir")
            .setMessage(
                "$message\n\nDevam etmek riskli olabilir."
            )
            .setNegativeButton("Vazgeç", null)
            .setPositiveButton("Yine de devam et") { _, _ ->
                confirmAgain(onContinue)
            }
            .show()
    }

    // İkinci güvenlik onayı
    private fun confirmAgain(onContinue: () -> Unit) {
        AlertDialog.Builder(this)
            .setTitle("Emin misin?")
            .setMessage(
                "Güvenlik uyarısına rağmen devam " +
                "etmek istiyor musun?"
            )
            .setNegativeButton("Hayır", null)
            .setPositiveButton("Evet, devam et") { _, _ ->
                onContinue()
            }
            .show()
    }

    // Bağlantıyı tarayıcıda aç
    private fun openUrl(url: String) {
        try {
            startActivity(
                Intent(Intent.ACTION_VIEW, Uri.parse(url))
            )
        } catch (e: Exception) {
            toast("Bağlantı açılamadı.")
        }
    }

    // Android Wi-Fi ayarlarını aç
    private fun openWifiSettings() {
        startActivity(Intent(Settings.ACTION_WIFI_SETTINGS))
    }

    // İzin sonucunu işle
    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<out String>,
        grantResults: IntArray
    ) {
        super.onRequestPermissionsResult(
            requestCode, permissions, grantResults
        )

        if (requestCode == 100) {
            if (hasLocationPermission()) {
                scanWifi()
            } else {
                toast("Wi-Fi taraması için hassas konum izni gerekli.")
            }
        }
    }

    private fun toast(message: String) {
        Toast.makeText(
            this, message, Toast.LENGTH_LONG
        ).show()
    }
}
```

## **7. Uygulamanın çalışma algoritması**

## **8. Telefona kurulum ve APK oluşturma**

### **Kurulum kontrol listesi**

0/10 tamamlandı

Android Studio'da projeyi oluştur.

Gradle kütüphanelerini ekle ve Sync Now yap.

AndroidManifest.xml dosyasını düzenle.

blacklist.json dosyasını assets klasörüne ekle.

MainActivity.kt kodunu yapıştır.

Telefonun Ayarlar bölümünden geliştirici seçeneklerini etkinleştir.

USB hata ayıklama özelliğini aç.

Telefonu USB kablosuyla bilgisayara bağla.

Android Studio'da telefonu seç ve Run (▶) düğmesine bas.

Uygulamanın istediği kamera ve hassas konum izinlerini ver.

### **APK dosyası oluşturmak**

Android Studio'nun Terminal bölümünde Windows için:

```bash
gradlew.bat assembleDebug
```

Linux veya macOS için:

```bash
./gradlew assembleDebug
```

İşlem başarılı olduğunda APK dosyası şu konumda oluşur:

```plaintext
app/build/outputs/apk/debug/app-debug.apk
```

Bu dosyayı Android telefonuna göndererek de kurabilirsin. Telefon, ilgili kaynaktan uygulama yükleme izni isteyebilir.

## **9. Uygulamayı test etme**

Aşağıdaki örneklerle uygulamanın doğru çalışıp çalışmadığını kontrol edebilirsin.

| Test girdisi                       | Beklenen sonuç          |
| ---------------------------------- | ----------------------- |
| `https://google.com`               | Kara listede bulunamadı |
| `https://malware-test.example`     | Güvenlik uyarısı        |
| `https://sub.malware-test.example` | Güvenlik uyarısı        |
| `https://blocked.example/login`    | Güvenlik uyarısı        |
| `Free_WiFi_Test` isimli ağ         | Şüpheli ağ              |
| `javascript:alert(1)`              | Bağlantı reddedilir     |
| Uyarıda Vazgeç seçilmesi           | İşlem iptal edilir      |
| Uyarıda devam seçilmesi            | Emin misin? sorusu      |

### **QR kod ile test**

iframe

Test adresini kopyala

## **10. İleride eklenebilecek özellikler**

| Özellik                          | Açıklama                               |
| -------------------------------- | -------------------------------------- |
| Google Safe Browsing API         | Güncel zararlı URL sorgulaması         |
| VirusTotal API                   | Şüpheli URL analizleri                 |
| Room Database                    | Kalıcı kara liste yönetimi             |
| Tarama geçmişi                   | Önceki kontrolleri kaydetme            |
| Wi-Fi şifreleme analizi          | Açık ve şifreli ağları ayırt etme      |
| Otomatik kara liste güncellemesi | Güncel tehdit verilerini indirme       |
| Güvenlik risk puanı              | Bağlantıların risk seviyesini gösterme |

## **11. Mevcut sürümün sınırları**

Bu sürümü küçük, çevrimdışı çalışan ve API anahtarı gerektirmeyen bir başlangıç uygulaması olarak tasarladım.

- Kara liste yereldir ve otomatik güncellenmez.
- QR okuyucu yalnızca HTTP/HTTPS bağlantılarını işleme alır.
- Wi-Fi isimleri ve BSSID adresleri taklit edilebilir.
- URL yönlendirmeleri ve web sayfasının içeriği analiz edilmez.
- Tam URL eşleşmesi birebir yapılır.
- Android'in Wi-Fi tarama sıklığı kısıtlamaları geçerlidir.
- Uygulama telefonun diğer uygulamalarındaki bağlantıları engellemez.
- Wi-Fi bağlantısı doğrudan değil, Android sistem ayarları üzerinden gerçekleştirilir.

Kodu burada gerçek bir Android cihazda derleyip çalıştırarak doğrulamadım ve hazır APK üretmedim. Android Studio üzerinden derleme ve cihaz testlerini gerçekleştirmen gerekiyor.
