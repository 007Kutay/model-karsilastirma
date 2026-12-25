# Qwen3.7-Plus · Konu 4 · P2

# Android Wi-Fi & Link Güvenlik Kontrol Uygulaması

Aşağıda istediğin tüm özellikleri içeren minimal bir Android uygulaması var. **Kotlin + ViewBinding** kullanıyor, **ZXing** ile QR okuyor, **WifiManager** ile ağları tarıyor ve dahili bir kara listeye karşı kontrol yapıyor.

---

## 1) Android Studio'da Proje Oluşturma

1. **Android Studio**'yu aç (Ladybug veya daha yeni sürüm).
2. **New Project → Empty Views Activity** seç.
3. Ayarlar:
   - Name: `WifiGuard`
   - Language: **Kotlin**
   - Minimum SDK: **API 24 (Android 7.0)**
   - Build configuration language: **Kotlin DSL** (önerilen)
4. **Finish** de.

---

## 2) `app/build.gradle.kts` — Bağımlılıklar

`dependencies` bloğuna şunları ekle:

```kotlin
dependencies {
    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("com.google.android.material:material:1.12.0")
    implementation("androidx.constraintlayout:constraintlayout:2.1.4")
    implementation("androidx.activity:activity-ktx:1.9.2")

    // QR okuma için ZXing
    implementation("com.journeyapps:zxing-android-embedded:4.3.0")
    implementation("com.google.zxing:core:3.5.3")
}

android {
    // ...
    buildFeatures {
        viewBinding = true
    }
}
```

---

## 3) `AndroidManifest.xml`

`<manifest>` içine izinleri ekle ve `application` içine kamera aktivitesini kaydet:

```xml
<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:tools="http://schemas.android.com/tools">

    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.ACCESS_WIFI_STATE" />
    <uses-permission android:name="android.permission.CHANGE_WIFI_STATE" />
    <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />
    <uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" />
    <uses-permission android:name="android.permission.CAMERA" />

    <uses-feature android:name="android.hardware.camera" android:required="false" />

    <application
        android:allowBackup="true"
        android:label="WifiGuard"
        android:theme="@style/Theme.Material3.DayNight"
        tools:targetApi="31">

        <activity
            android:name=".MainActivity"
            android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>

        <!-- ZXing kamera aktivitesi -->
        <activity
            android:name="com.journeyapps.barcodescanner.CaptureActivity"
            android:screenOrientation="fullSensor"
            tools:replace="screenOrientation" />
    </application>
</manifest>
```

---

## 4) `KaraListeYardimcisi.kt` — Şüpheli ağ/link kontrolü

```kotlin
package com.example.wifiguard

object KaraListeYardimcisi {

    // Örnek kara liste (gerçek projede sunucudan çekilmeli)
    private val kotuDomainler = setOf(
        "evil-phish.com",
        "malware-download.net",
        "fake-bank-login.org",
        "stealer.ru"
    )

    private val kotuWifiIsimleri = setOf(
        "Free_Gift_WiFi",
        "Airport_Free_Virus",
        "HACK_ME",
        "EvilTwin_Starbucks"
    )

    // Şüpheli pattern'ler
    private val kotuPatternler = listOf(
        Regex("free[-_]?wifi", RegexOption.IGNORE_CASE),
        Regex("virus", RegexOption.IGNORE_CASE),
        Regex("hack", RegexOption.IGNORE_CASE),
        Regex("phish", RegexOption.IGNORE_CASE),
        Regex("\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}") // IP adresi şüpheli
    )

    data class Sonuc(val supheli: Boolean, val sebep: String)

    fun linkKontrolEt(url: String): Sonuc {
        if (url.isBlank()) return Sonuc(false, "")

        val host = try {
            val u = if (!url.contains("://")) "http://$url" else url
            java.net.URI(u).host?.lowercase() ?: ""
        } catch (_: Exception) { url.lowercase() }

        if (kotuDomainler.any { host.contains(it) }) {
            return Sonuc(true, "Domain kara listede: $host")
        }
        for (p in kotuPatternler) {
            if (p.containsMatchIn(host)) {
                return Sonuc(true, "Şüpheli desen bulundu: ${p.pattern}")
            }
        }
        return Sonuc(false, "")
    }

    fun wifiKontrolEt(ssid: String): Sonuc {
        if (ssid.isBlank() || ssid == "<unknown ssid>") return Sonuc(false, "")
        val temiz = ssid.replace("\"", "")

        if (kotuWifiIsimleri.any { temiz.equals(it, ignoreCase = true) }) {
            return Sonuc(true, "Wi-Fi adı kara listede: $temiz")
        }
        for (p in kotuPatternler) {
            if (p.containsMatchIn(temiz)) {
                return Sonuc(true, "Wi-Fi adında şüpheli desen: ${p.pattern}")
            }
        }
        return Sonuc(false, "")
    }
}
```

---

## 5) `res/layout/activity_main.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<ScrollView xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:padding="16dp">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="vertical">

        <TextView
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="WifiGuard"
            android:textSize="24sp"
            android:textStyle="bold" />

        <TextView
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="Link veya Wi-Fi kontrol et"
            android:layout_marginTop="4dp"
            android:layout_marginBottom="16dp" />

        <com.google.android.material.textfield.TextInputLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:hint="Link girin">

            <com.google.android.material.textfield.TextInputEditText
                android:id="@+id/etLink"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:inputType="textUri" />
        </com.google.android.material.textfield.TextInputLayout>

        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:orientation="horizontal"
            android:layout_marginTop="8dp">

            <com.google.android.material.button.MaterialButton
                android:id="@+id/btnLinkKontrol"
                android:layout_width="0dp"
                android:layout_weight="1"
                android:layout_height="wrap_content"
                android:text="Linki Kontrol Et" />

            <com.google.android.material.button.MaterialButton
                android:id="@+id/btnQrOku"
                android:layout_width="0dp"
                android:layout_weight="1"
                android:layout_height="wrap_content"
                android:layout_marginStart="8dp"
                android:text="QR Oku" />
        </LinearLayout>

        <View
            android:layout_width="match_parent"
            android:layout_height="1dp"
            android:background="#CCCCCC"
            android:layout_marginVertical="16dp" />

        <com.google.android.material.button.MaterialButton
            android:id="@+id/btnWifiTara"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:text="Çevredeki Wi-Fi Ağlarını Tara" />

        <TextView
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="Bulunan Ağlar:"
            android:layout_marginTop="12dp"
            android:textStyle="bold" />

        <androidx.recyclerview.widget.RecyclerView
            android:id="@+id/rvWifiListesi"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="8dp" />

        <TextView
            android:id="@+id/tvDurum"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="16dp"
            android:textStyle="italic" />
    </LinearLayout>
</ScrollView>
```

`app/build.gradle.kts`'e RecyclerView için:
```kotlin
implementation("androidx.recyclerview:recyclerview:1.3.2")
```

---

## 6) Wi-Fi liste adaptörü — `WifiAdapter.kt`

```kotlin
package com.example.wifiguard

import android.net.wifi.ScanResult
import android.view.LayoutInflater
import android.view.ViewGroup
import androidx.recyclerview.widget.RecyclerView
import com.example.wifiguard.databinding.ItemWifiBinding

class WifiAdapter(
    private val tiklama: (ScanResult) -> Unit
) : RecyclerView.Adapter<WifiAdapter.VH>() {

    private val liste = mutableListOf<ScanResult>()

    fun verileriGuncelle(yeni: List<ScanResult>) {
        liste.clear()
        liste.addAll(yeni)
        notifyDataSetChanged()
    }

    inner class VH(val b: ItemWifiBinding) : RecyclerView.ViewHolder(b.root)

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): VH {
        val b = ItemWifiBinding.inflate(LayoutInflater.from(parent.context), parent, false)
        return VH(b)
    }

    override fun getItemCount() = liste.size

    override fun onBindViewHolder(holder: VH, position: Int) {
        val item = liste[position]
        val ssid = item.SSID.ifBlank { "<gizli>" }
        val supheli = KaraListeYardimcisi.wifiKontrolEt(ssid).supheli

        holder.b.tvSsid.text = if (supheli) "⚠️ $ssid" else ssid
        holder.b.tvDetay.text = "Sinyal: ${item.level} dBm • ${item.capabilities}"
        holder.b.tvDurum.text = if (supheli) "ŞÜPHELİ" else "Güvenli"
        holder.b.tvDurum.setTextColor(
            if (supheli) 0xFFD32F2F.toInt() else 0xFF388E3C.toInt()
        )
        holder.itemView.setOnClickListener { tiklama(item) }
    }
}
```

`res/layout/item_wifi.xml`:

```xml
<?xml version="1.0" encoding="utf-8"?>
<com.google.android.material.card.MaterialCardView
    xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:layout_marginVertical="4dp"
    android:clickable="true"
    android:focusable="true">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="vertical"
        android:padding="12dp">

        <TextView
            android:id="@+id/tvSsid"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:textSize="16sp"
            android:textStyle="bold" />

        <TextView
            android:id="@+id/tvDetay"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:textSize="12sp" />

        <TextView
            android:id="@+id/tvDurum"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:textSize="12sp"
            android:textStyle="bold"
            android:layout_marginTop="4dp" />
    </LinearLayout>
</com.google.android.material.card.MaterialCardView>
```

---

## 7) `MainActivity.kt`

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
import android.os.Build
import android.os.Bundle
import android.widget.Toast
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.ContextCompat
import androidx.recyclerview.widget.LinearLayoutManager
import com.example.wifiguard.databinding.ActivityMainBinding
import com.journeyapps.barcodescanner.ScanContract
import com.journeyapps.barcodescanner.ScanOptions

class MainActivity : AppCompatActivity() {

    private lateinit var b: ActivityMainBinding
    private lateinit var wifiManager: WifiManager
    private lateinit var wifiAdapter: WifiAdapter

    private val wifiScanReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context?, intent: Intent?) {
            if (intent?.action == WifiManager.SCAN_RESULTS_AVAILABLE_ACTION) {
                val sonuclar = wifiManager.scanResults ?: emptyList()
                wifiAdapter.verileriGuncelle(sonuclar)
                b.tvDurum.text = "${sonuclar.size} ağ bulundu."
            }
        }
    }

    // İzin isteme launcher'ları
    private val konumIzinLauncher = registerForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { izinVerildi ->
        if (izinVerildi) wifiTaramasiBaslat()
        else Toast.makeText(this, "Konum izni olmadan Wi-Fi taranamaz.", Toast.LENGTH_LONG).show()
    }

    private val kameraIzinLauncher = registerForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { izinVerildi ->
        if (izinVerildi) qrOku()
        else Toast.makeText(this, "Kamera izni gerekli.", Toast.LENGTH_LONG).show()
    }

    // QR okuma launcher'ı
    private val qrLauncher = registerForActivityResult(ScanContract()) { result ->
        val icerik = result.contents
        if (icerik.isNullOrBlank()) {
            b.tvDurum.text = "QR okunamadı."
            return@registerForActivityResult
        }
        b.etLink.setText(icerik)
        linkKontrolEt(icerik)
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        b = ActivityMainBinding.inflate(layoutInflater)
        setContentView(b.root)

        wifiManager = applicationContext.getSystemService(WIFI_SERVICE) as WifiManager

        wifiAdapter = WifiAdapter { scanResult ->
            val ssid = scanResult.SSID.replace("\"", "")
            wifiAginaBaglan(ssid, scanResult)
        }
        b.rvWifiListesi.layoutManager = LinearLayoutManager(this)
        b.rvWifiListesi.adapter = wifiAdapter

        b.btnLinkKontrol.setOnClickListener {
            val link = b.etLink.text.toString().trim()
            if (link.isEmpty()) Toast.makeText(this, "Link girin.", Toast.LENGTH_SHORT).show()
            else linkKontrolEt(link)
        }

        b.btnQrOku.setOnClickListener {
            if (kameraIzniKontrolEt()) qrOku()
            else kameraIzinLauncher.launch(Manifest.permission.CAMERA)
        }

        b.btnWifiTara.setOnClickListener {
            if (konumIzniKontrolEt()) wifiTaramasiBaslat()
            else konumIzinLauncher.launch(Manifest.permission.ACCESS_FINE_LOCATION)
        }

        registerReceiver(wifiScanReceiver, IntentFilter(WifiManager.SCAN_RESULTS_AVAILABLE_ACTION))
    }

    override fun onDestroy() {
        super.onDestroy()
        unregisterReceiver(wifiScanReceiver)
    }

    // ---------- Link kontrolü ----------
    private fun linkKontrolEt(link: String) {
        val sonuc = KaraListeYardimcisi.linkKontrolEt(link)
        if (sonuc.supheli) {
            uyariGoster(
                baslik = "Kötü amaçlı yazılım olabilir",
                mesaj = "Bu link şüpheli bulundu.\nSebep: ${sonuc.sebep}\n\nYine de açmak istiyor musun?",
                link = link
            )
        } else {
            b.tvDurum.text = "✅ Link güvenli görünüyor: $link"
        }
    }

    // ---------- Wi-Fi kontrolü ----------
    private fun wifiAginaBaglan(ssid: String, scanResult: ScanResult) {
        val sonuc = KaraListeYardimcisi.wifiKontrolEt(ssid)
        if (sonuc.supheli) {
            uyariGoster(
                baslik = "Kötü amaçlı yazılım olabilir",
                mesaj = "Bu Wi-Fi ağı şüpheli.\nSebep: ${sonuc.sebep}\n\nYine de bağlanmak istiyor musun?",
                ssid = ssid
            )
        } else {
            b.tvDurum.text = "✅ Güvenli ağ seçildi: $ssid"
            // Gerçek bağlantı için NetworkRequest/ConnectivityManager gerekir (Android 10+).
            // Basitlik için burada sadece bilgilendirme yapıyoruz.
        }
    }

    // ---------- Ortak uyarı dialogu ----------
    private fun uyariGoster(baslik: String, mesaj: String, link: String? = null, ssid: String? = null) {
        AlertDialog.Builder(this)
            .setTitle(baslik)
            .setMessage(mesaj)
            .setCancelable(false)
            .setPositiveButton("Emin misin? Yine de devam et") { _, _ ->
                b.tvDurum.text = "⚠️ Kullanıcı riski kabul etti." +
                        (link?.let { " Link: $it" } ?: ssid?.let { " Ağ: $it" } ?: "")
            }
            .setNegativeButton("İptal", null)
            .setIcon(android.R.drawable.ic_dialog_alert)
            .show()
    }

    // ---------- QR ----------
    private fun qrOku() {
        val opts = ScanOptions().apply {
            setDesiredBarcodeFormats(ScanOptions.QR_CODE)
            setPrompt("QR kodu çerçeveye yerleştir")
            setBeepEnabled(true)
            setOrientationLocked(false)
        }
        qrLauncher.launch(opts)
    }

    // ---------- Wi-Fi tarama ----------
    @Suppress("DEPRECATION")
    private fun wifiTaramasiBaslat() {
        if (!wifiManager.isWifiEnabled) {
            wifiManager.isWifiEnabled = true
        }
        val basarili = wifiManager.startScan()
        b.tvDurum.text = if (basarili) "Taranıyor..." else "Tarama başlatılamadı."
        // Sonuçlar broadcast ile gelecek; yine de mevcutları hemen göster
        wifiAdapter.verileriGuncelle(wifiManager.scanResults)
    }

    // ---------- İzin kontrolleri ----------
    private fun konumIzniKontrolEt(): Boolean =
        ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION) ==
                PackageManager.PERMISSION_GRANTED

    private fun kameraIzniKontrolEt(): Boolean =
        ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA) ==
                PackageManager.PERMISSION_GRANTED
}
```

---

## 8) Çalıştırma Adımları

1. Yukarıdaki dosyaları ilgili konumlara yapıştır:
   - `app/src/main/java/com/example/wifiguard/MainActivity.kt`
   - `app/src/main/java/com/example/wifiguard/KaraListeYardimcisi.kt`
   - `app/src/main/java/com/example/wifiguard/WifiAdapter.kt`
   - `app/src/main/res/layout/activity_main.xml`
   - `app/src/main/res/layout/item_wifi.xml`
   - `app/src/main/AndroidManifest.xml`
   - `app/build.gradle.kts` (bağımlılıklar)
2. **Gradle Sync** yap (sağ üstteki fil ikonu).
3. Fiziksel bir Android cihazı **USB Hata Ayıklama** modunda bağla (emülatörde Wi-Fi taraması sınırlıdır — cihaz önerilir).
4. **Run ▶** ile derle ve yükle.
5. İlk açılışta **konum** ve **kamera** izinlerini kabul et.
6. Test:
   - Link alanına `http://evil-phish.com/login` yaz → **"Kötü amaçlı yazılım olabilir"** uyarısı çıkar.
   - **QR Oku** → bir QR kodu okut → aynı kontrol yapılır.
   - **Wi-Fi Tara** → çevredeki ağlar listelenir, kara listedekilerin başında ⚠️ işareti ve "ŞÜPHELİ" etiketi görünür; birine tıklayınca yine aynı uyarı dialogu çıkar.

---

## 9) Önemli Notlar

- **Android 10+**'da 3. parti uygulamalar doğrudan Wi-Fi'a bağlanamaz; bunun için `WifiNetworkSpecifier` / `ConnectivityManager.requestNetwork()` gerekir. Bu örnekte bağlantı kurma kısmı bilerek basit tutuldu — istersen ekleyebilirim.
- **Kara liste** şu an kodun içinde sabit. Gerçek bir uygulamada Firebase/Cloud Functions veya kendi sunucundan JSON olarak çekilmeli.
- **Google Play**'e koyarsan Wi-Fi taraması için konum izninin gerektiğini privacy policy'de açıklamalısın.
- `startScan()` Android 9+ itibarıyla throttle ediliyor; çok sık çağrma.

İstersen bir sonraki adımda **gerçek Wi-Fi bağlantı kodunu** (Android 10+ `WifiNetworkSpecifier`) veya **kara listeyi sunucudan çekme** kısmını da ekleyebilirim.
