# Mistral Vibe (Fast) · Konu 4 · P2

# Wi-Fi Güvenlik Tarayıcı

Android üzerinde çalışan küçük bir güvenlik uygulaması:

- Kullanıcı bir **link** girer veya **QR kod okutur**.
- Uygulama çevredeki **Wi-Fi ağlarını** listeler.
- Girilen/okutulan metni ve SSID'leri bir **kara listeyle** karşılaştırır.
- Şüpheli bulursa **"Kötü amaçlı yazılım olabilir"** başlığıyla uyarır.
- Kullanıcı yine de bağlanmak isterse **"Emin misin?"** onay kutusu gösterir.

## Proje yapısı

```
app/
 ├── build.gradle
 └── src/main/
      ├── AndroidManifest.xml
      ├── java/com/example/wifiguard/
      │    ├── MainActivity.kt
      │    ├── Blacklist.kt
      │    └── WifiAdapter.kt
      └── res/layout/activity_main.xml
```

---

## 1. `app/build.gradle`

```gradle
plugins {
    id 'com.android.application'
    id 'org.jetbrains.kotlin.android'
}

android {
    namespace 'com.example.wifiguard'
    compileSdk 34

    defaultConfig {
        applicationId "com.example.wifiguard"
        minSdk 24
        targetSdk 34
        versionCode 1
        versionName "1.0"
    }
    compileOptions {
        sourceCompatibility JavaVersion.VERSION_17
        targetCompatibility JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = '17' }
}

dependencies {
    implementation 'androidx.core:core-ktx:1.13.1'
    implementation 'androidx.appcompat:appcompat:1.7.0'
    implementation 'com.google.android.material:material:1.12.0'
    // QR okuma (kamera + zxing gömülü)
    implementation 'com.journeyapps:zxing-android-embedded:4.3.0'
    implementation 'com.google.zxing:core:3.5.3'
}
```

---

## 2. `AndroidManifest.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-permission android:name="android.permission.INTERNET"/>
    <uses-permission android:name="android.permission.ACCESS_WIFI_STATE"/>
    <uses-permission android:name="android.permission.CHANGE_WIFI_STATE"/>
    <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION"/>
    <uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION"/>
    <uses-permission android:name="android.permission.CAMERA"/>

    <!-- Wi-Fi taraması için konum servisleri gerekir (Android 8.1+) -->
    <uses-feature android:name="android.hardware.camera" android:required="true"/>

    <application
        android:label="Wi-Fi Guard"
        android:theme="@style/Theme.MaterialComponents.DayNight.DarkActionBar">
        <activity
            android:name=".MainActivity"
            android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>
        </activity>
    </application>
</manifest>
```

---

## 3. `Blacklist.kt`

Kara liste. İsterseniz dosyadan/uzaktan yüklenecek şekilde genişletilebilir.

```kotlin
package com.example.wifiguard

object Blacklist {

    // Şüpheli SSID'ler
    private val badSsids = setOf(
        "Free_WiFi_Hack", "Free_Internet", "OpenFreeWiFi",
        "Kamu-WiFi-Bedava", "Hotspot-SonSuz", "AndroidAP_Std"
    )

    // Şüpheli alan adları / desenler
    private val badDomains = listOf(
        "bit.ly", "tinyurl.com", "t.co",           // kısaltma linkleri
        "apk-indir", "crack", "warez", "hacked",   // tehlikeli içerik
        "free-gift", "kazandiniz", "odul-kazan",
        "login-secure", "banka-guvenlik"           // phishing kalıpları
    )

    // Şüpheli IP tabanlı linkler (alan adı yerine ham IP)
    private val ipPattern = Regex("""^https?://\d{1,3}(\.\d{1,3}){3}""")

    /** Metin kara listede mi? Eşleşme detayını döner. */
    fun check(text: String): String? {
        val t = text.trim().lowercase()

        // QR'da "WIFI:S:<ssid>;..." formatı olabilir
        if (t.startsWith("wifi:")) {
            val ssid = Regex("""S:([^;]+)""").find(t)?.groupValues?.get(1) ?: ""
            badSsids.firstOrNull { ssid.lowercase().contains(it) }?.let { return "SSID: $ssid" }
        }

        if (ipPattern.matches(t)) return "Ham IP adresli link: $text"

        for (ssid in badSsids) if (t.contains(ssid)) return "SSID: $ssid"
        for (d in badDomains) if (t.contains(d)) return "Alan adı: $d"

        return null
    }

    /** Wi-Fi ağı kara listede mi? */
    fun checkSsid(ssid: String): String? {
        val s = ssid.trim().lowercase()
        if (s.isEmpty()) return null
        badSsids.firstOrNull { s.contains(it) }?.let { return "SSID: $ssid" }
        return null
    }
}
```

---

## 4. `WifiAdapter.kt`

```kotlin
package com.example.wifiguard

import android.net.wifi.ScanResult
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.TextView
import androidx.recyclerview.widget.RecyclerView

class WifiAdapter(
    private val items: List<ScanResult>,
    private val onClick: (ScanResult) -> Unit
) : RecyclerView.Adapter<WifiAdapter.VH>() {

    class VH(v: View) : RecyclerView.ViewHolder(v) {
        val ssid: TextView = v.findViewById(android.R.id.text1)
        val info: TextView = v.findViewById(android.R.id.text2)
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): VH {
        val v = LayoutInflater.from(parent.context)
            .inflate(android.R.layout.two_line_list_item, parent, false)
        return VH(v)
    }

    override fun getItemCount() = items.size

    override fun onBindViewHolder(h: VH, pos: Int) {
        val r = items[pos]
        h.ssid.text = r.SSID.ifBlank { "(gizli ağ)" }
        h.info.text = "Güç: ${r.level} dBm • Şifreli: ${r.capabilities.contains("WPA") || r.capabilities.contains("PSK")}"
        h.itemView.setOnClickListener { onClick(r) }
    }
}
```

---

## 5. `MainActivity.kt`

```kotlin
package com.example.wifiguard

import android.Manifest
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageManager
import android.net.wifi.ScanResult
import android.net.wifi.WifiManager
import android.net.wifi.WifiNetworkSuggestion
import android.os.Build
import android.os.Bundle
import android.widget.ArrayAdapter
import android.widget.EditText
import android.widget.ListView
import android.widget.Toast
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import com.google.zxing.integration.android.IntentIntegrator

class MainActivity : AppCompatActivity() {

    private lateinit var wifi: WifiManager
    private val results = mutableListOf<ScanResult>()
    private lateinit var adapter: WifiAdapter
    private lateinit var linkInput: EditText

    private val scanReceiver = object : BroadcastReceiver() {
        override fun onReceive(c: Context, i: Intent) {
            val ok = ContextCompat.checkSelfPermission(this@MainActivity,
                Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED
            if (!ok) return
            results.clear()
            results.addAll(wifi.scanResults)
            adapter.notifyDataSetChanged()
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        wifi = applicationContext.getSystemService(Context.WIFI_SERVICE) as WifiManager

        linkInput = findViewById(R.id.linkInput)
        val recycler = findViewById<RecyclerView>(R.id.wifiList)
        adapter = WifiAdapter(results) { r -> onWifiClicked(r.SSID) }
        recycler.layoutManager = LinearLayoutManager(this)
        recycler.adapter = adapter

        findViewById<android.widget.Button>(R.id.btnCheck).setOnClickListener { checkLink(linkInput.text.toString()) }
        findViewById<android.widget.Button>(R.id.btnQr).setOnClickListener { scanQr() }
        findViewById<android.widget.Button>(R.id.btnScanWifi).setOnClickListener { scanWifi() }

        requestPermissions()
    }

    override fun onResume() {
        super.onResume()
        registerReceiver(scanReceiver, IntentFilter(WifiManager.SCAN_RESULTS_AVAILABLE_ACTION))
    }

    override fun onPause() { unregisterReceiver(scanReceiver); super.onPause() }

    private fun requestPermissions() {
        val needed = listOf(
            Manifest.permission.ACCESS_FINE_LOCATION,
            Manifest.permission.ACCESS_COARSE_LOCATION,
            Manifest.permission.CAMERA
        ).filter { ContextCompat.checkSelfPermission(this, it) != PackageManager.PERMISSION_GRANTED }
        if (needed.isNotEmpty()) ActivityCompat.requestPermissions(this, needed.toTypedArray(), 1)
    }

    // ---------- Link kontrolü ----------

    private fun checkLink(raw: String) {
        val text = raw.trim()
        if (text.isEmpty()) { toast("Bir link girin"); return }
        val hit = Blacklist.check(text)
        if (hit != null) {
            AlertDialog.Builder(this)
                .setTitle("Kötü amaçlı yazılım olabilir")
                .setMessage("Bu link kara listede: $hit\n\nYine de açmak istiyor musunuz?")
                .setPositiveButton("Emin misin? Bağlan") { _, _ -> confirmThenProceed(text) }
                .setNegativeButton("Vazgeç") { d, _ -> d.dismiss(); toast("Vazgeçildi") }
                .show()
        } else {
            AlertDialog.Builder(this)
                .setTitle("Temiz görünüyor")
                .setMessage("Bu link kara listede değil: $text\n\nYine de bilinmeyen linklere dikkat edin.")
                .setPositiveButton("Tamam", null)
                .show()
        }
    }

    // ---------- QR ----------

    private fun scanQr() {
        IntentIntegrator(this)
            .setDesiredBarcodeFormats(IntentIntegrator.QR_CODE)
            .setPrompt("QR kodu kareye tutun")
            .setBeepEnabled(false)
            .initiateScan()
    }

    @Deprecated("Deprecated in Java")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        val res = IntentIntegrator.parseActivityResult(requestCode, resultCode, data)
        if (res != null && res.contents != null) {
            linkInput.setText(res.contents)
            checkLink(res.contents)
        } else super.onActivityResult(requestCode, resultCode, data)
    }

    // ---------- Wi-Fi taraması ----------

    private fun scanWifi() {
        val ok = ContextCompat.checkSelfPermission(this,
            Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED
        if (!ok) { requestPermissions(); toast("Konum izni gerekli"); return }
        wifi.startScan()
        toast("Taranıyor...")
    }

    private fun onWifiClicked(ssid: String) {
        val hit = Blacklist.checkSsid(ssid)
        if (hit != null) {
            AlertDialog.Builder(this)
                .setTitle("Kötü amaçlı yazılım olabilir")
                .setMessage("Şüpheli ağ: $hit\n\nBu ağ sahte (evil twin) bir hotspot olabilir.")
                .setPositiveButton("Emin misin? Bağlan") { _, _ -> confirmThenConnect(ssid) }
                .setNegativeButton("Vazgeç") { d, _ -> d.dismiss(); toast("Vazgeçildi") }
                .show()
        } else {
            AlertDialog.Builder(this)
                .setTitle("Ağ bilgisi")
                .setMessage("\"$ssid\" kara listede değil. Bağlanmak istiyor musunuz?")
                .setPositiveButton("Bağlan") { _, _ -> confirmThenConnect(ssid) }
                .setNegativeButton("İptal", null)
                .show()
        }
    }

    // ---------- "Emin misin?" onayı ----------

    private fun confirmThenProceed(text: String) {
        AlertDialog.Builder(this)
            .setTitle("Emin misin?")
            .setMessage("Bu içerik şüpheli işaretlendi. Bağlantı/erişim cihazınızı riske atabilir. Devam edilsin mi?")
            .setPositiveButton("Evet, devam et") { _, _ -> toast("Kullanıcı onayıyla devam: $text") }
            .setNegativeButton("Hayır") { d, _ -> d.dismiss() }
            .show()
    }

    private fun confirmThenConnect(ssid: String) {
        AlertDialog.Builder(this)
            .setTitle("Emin misin?")
            .setMessage("\"$ssid\" ağına bağlanmak istediğinizden emin misiniz? Şüpheli ağlar kişisel verilerinizi çalabilir.")
            .setPositiveButton("Evet, bağlan") { _, _ -> connectTo(ssid) }
            .setNegativeButton("Hayır") { d, _ -> d.dismiss(); toast("Vazgeçildi") }
            .show()
    }

    // ---------- Bağlanma (Android 10+ için öneri sistemi) ----------

    private fun connectTo(ssid: String) {
        val suggestion = WifiNetworkSuggestion.Builder().setSsid(ssid).build()
        val ok = wifi.addNetworkSuggestions(listOf(suggestion))
        if (ok == WifiManager.STATUS_NETWORK_SUGGESTIONS_SUCCESS) {
            toast("Bağlantı önerildi: $ssid (sistem onayını soracak)")
        } else toast("Bağlantı önerilemedi (kod: $ok)")
    }

    private fun toast(msg: String) = Toast.makeText(this, msg, Toast.LENGTH_SHORT).show()
}
```

> Not: Android 10 ve üzerinde uygulamalar artık doğrudan Wi-Fi'ye bağlanamaz; `WifiNetworkSuggestion` ile sisteme öneri sunulur, kullanıcı sistem onayıyla bağlanır. Android 9 ve altında isterseniz `wifi.addNetwork()` / `enableNetwork()` yolunu da ekleyebilirsiniz.

---

## 6. `res/layout/activity_main.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:padding="16dp">

    <EditText
        android:id="@+id/linkInput"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:hint="Link veya QR içeriğini girin"
        android:inputType="textUri"/>

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="horizontal">

        <Button
            android:id="@+id/btnCheck"
            android:layout_width="0dp"
            android:layout_weight="1"
            android:layout_height="wrap_content"
            android:text="Kontrol Et"/>

        <Button
            android:id="@+id/btnQr"
            android:layout_width="0dp"
            android:layout_weight="1"
            android:layout_height="wrap_content"
            android:text="QR Okut"/>
    </LinearLayout>

    <Button
        android:id="@+id/btnScanWifi"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:text="Wi-Fi Ağlarını Tara"/>

    <androidx.recyclerview.widget.RecyclerView
        android:id="@+id/wifiList"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"/>
</LinearLayout>
```

---

## Kurulum adımları

1. **Android Studio** kurun (Koala veya üzeri) + Android SDK 34.
2. **File > New Project > Empty Views Activity** seçin, dil olarak **Kotlin**, paket adı `com.example.wifiguard`.
3. Yukarıdaki dosyaları aynı yollara kopyalayın (aşağıda liste).
4. `app/build.gradle` içine zxing bağımlılıklarını ekleyin, **Sync Now**.
5. Telefonu USB ile bağlayıp **Geliştirici Seçenekleri > USB Hata Ayıklama** açın.
6. Android Studio'dan **Run (▶)** ile uygulamayı telefona kurun.
7. Uygulamada konum ve kamera izinlerini onaylayın; Wi-Fi taraması için cihazda **konum servislerinin açık** olması gerekir.
8. Test için kara listedeki bir SSID yayınlayan bir hotspot açabilir veya kara listedeki bir link yazıp "Kontrol Et"e basabilirsiniz; "Kötü amaçlı yazılım olabilir" uyarısı ve ardından "Emin misin?" onayı görünecektir.

## Notlar

- Kara liste `Blacklist.kt` içinde statiktir; isterseniz bir sunucudan JSON çekip güncelleyecek şekilde genişletebilirsiniz.
- QR kütüphanesi olarak gömülü zxing kullanıldı; Google ML Kit Barcode Scanning de bir alternatiftir.
- Uygulama ağlara sızamaz veya zarar veremez; sadece tarama, eşleştirme ve uyarı yapar.

Uygulamayı hazırladım: **Wi-Fi Güvenlik Tarayıcı** adlı canvas'ta tüm kod ve kurulum adımları var.

Kısaca ne yapıyor:

- **Link girişi + QR okuma**: Kullanıcı link yazabilir veya gömülü zxing kütüphanesiyle QR kodu okutabilir (QR'da `WIFI:S:<ssid>;` formatı da destekleniyor).
- **Wi-Fi taraması**: `WifiManager.scanResults` ile çevredeki ağları listeler; tarama için konum izni ve açık konum servisleri gerekir.
- **Kara liste**: `Blacklist.kt` içinde şüpheli SSID'ler (ör. "Free_WiFi_Hack"), tehlikeli alan adları (kısaltma linkleri, phishing kalıpları) ve ham IP'li linkler kontrol edilir.
- **Uyarı**: Eşleşme bulunursa "Kötü amaçlı yazılım olabilir" başlığıyla uyarır.
- **"Emin misin?" onayı**: Kullanıcı bağlanmak isterse ikinci bir onay kutusu çıkar; onaylarsa Android 10+ için `WifiNetworkSuggestion` ile bağlantı önerilir (yeni Android'de uygulamalar doğrudan bağlanamaz, sistem onayı gerekir).

Dosyalar: `MainActivity.kt`, `Blacklist.kt`, `WifiAdapter.kt`, `activity_main.xml`, `AndroidManifest.xml` ve `build.gradle`. Canvas'taki kurulum adımlarını izleyerek Android Studio'da Empty Views Activity projesi açıp dosyaları kopyalamanız yeterli. Kara listeyi sunucudan güncelleyecek şekilde genişletmek isterseniz söyleyin.
