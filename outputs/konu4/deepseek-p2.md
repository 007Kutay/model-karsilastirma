# DeepSeek (Akıllı Arama açık) · Konu 4 · P2

Aşağıda, belirttiğiniz gereksinimleri karşılayan eksiksiz bir Android uygulaması bulunmaktadır. Uygulama, kullanıcının manuel olarak bağlantı girmesini veya QR kod taramasını destekler, aynı anda çevredeki Wi-Fi ağlarını listeler ve kara liste eşleştirmesi yapar. Şüpheli içerik tespit edildiğinde "Kötü amaçlı yazılım olabilir" uyarısı gösterir, kullanıcı yine de devam etmek isterse ikincil bir onay penceresi açar.

Proje Yapısı Genel Bakış
text
Kopyala
İndir
MalwareAlertApp/
├── app/
│   ├── build.gradle.kts
│   └── src/main/
│       ├── AndroidManifest.xml
│       └── java/com/example/malwarealert/
│           ├── MainActivity.kt
│           ├── QrScannerActivity.kt
│           └── BlacklistManager.kt
1. Bağımlılık Yapılandırması (app/build.gradle.kts)
kotlin
Kopyala
İndir
plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.example.malwarealert"
    compileSdk = 34

    defaultConfig {
        applicationId = "com.example.malwarealert"
        minSdk = 24
        targetSdk = 34
        versionCode = 1
        versionName = "1.0"
    }

    buildFeatures {
        viewBinding = true
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
}

dependencies {
    // ML Kit QR kod taraması (paketlenmiş model)
    implementation("com.google.mlkit:barcode-scanning:17.3.0")
    // CameraX
    implementation("androidx.camera:camera-camera2:1.3.4")
    implementation("androidx.camera:camera-lifecycle:1.3.4")
    implementation("androidx.camera:camera-view:1.3.4")
    // Temel AndroidX
    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("com.google.android.material:material:1.12.0")
    implementation("androidx.constraintlayout:constraintlayout:2.1.4")
}
2. İzin Beyanı (AndroidManifest.xml)
xml
Kopyala
İndir
Çalıştır
<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <!-- Wi-Fi tarama izinleri -->
    <uses-permission android:name="android.permission.ACCESS_WIFI_STATE" />
    <uses-permission android:name="android.permission.CHANGE_WIFI_STATE" />
    <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />
    <uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" />

    <!-- Kamera izni (QR tarama) -->
    <uses-permission android:name="android.permission.CAMERA" />
    <uses-feature android:name="android.hardware.camera" android:required="false" />

    <application
        android:allowBackup="true"
        android:label="Kötü Amaçlı Yazılım Uyarı"
        android:theme="@style/Theme.Material3.DayNight.NoActionBar">
        <activity android:name=".MainActivity" android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
        <activity android:name=".QrScannerActivity" android:exported="false" />
    </application>
</manifest>
3. Kara Liste Yöneticisi (BlacklistManager.kt)
kotlin
Kopyala
İndir
package com.example.malwarealert

object BlacklistManager {
    // Basit kara liste: şüpheli alan adları / Wi-Fi SSID'leri
    private val blacklist = listOf(
        "malware-site.com",
        "phishing-login.net",
        "free-wifi-hack",
        "evil-twin",
        "fake-hotspot",
        "steal-data",
        "bad-gateway"
    )

    /**
     * Girdi (URL veya SSID) kara listede eşleşiyor mu?
     * Alt dize eşleştirmesi kullanır, böylece tam URL veya SSID eşleşmese bile yakalanır.
     */
    fun isSuspicious(input: String): Boolean {
        val lower = input.lowercase()
        return blacklist.any { lower.contains(it) }
    }
}
4. Ana Aktivite (MainActivity.kt)
kotlin
Kopyala
İndir
package com.example.malwarealert

import android.Manifest
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageManager
import android.net.wifi.WifiManager
import android.os.Build
import android.os.Bundle
import android.widget.Button
import android.widget.EditText
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView

class MainActivity : AppCompatActivity() {

    private lateinit var wifiManager: WifiManager
    private lateinit var wifiListAdapter: WifiListAdapter
    private lateinit var statusText: TextView
    private lateinit var urlInput: EditText

    private val wifiScanReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context, intent: Intent) {
            val success = intent.getBooleanExtra(WifiManager.EXTRA_RESULTS_UPDATED, false)
            if (success) {
                updateWifiList()
            }
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        wifiManager = applicationContext.getSystemService(Context.WIFI_SERVICE) as WifiManager
        statusText = findViewById(R.id.statusText)
        urlInput = findViewById(R.id.urlInput)

        // Wi-Fi listesi RecyclerView
        val recyclerView = findViewById<RecyclerView>(R.id.wifiRecyclerView)
        wifiListAdapter = WifiListAdapter { ssid ->
            checkAndWarn(ssid, isWifi = true)
        }
        recyclerView.layoutManager = LinearLayoutManager(this)
        recyclerView.adapter = wifiListAdapter

        // Manuel bağlantı kontrolü
        findViewById<Button>(R.id.checkUrlButton).setOnClickListener {
            val input = urlInput.text.toString().trim()
            if (input.isNotEmpty()) {
                checkAndWarn(input, isWifi = false)
            }
        }

        // QR tarama başlat
        findViewById<Button>(R.id.scanQrButton).setOnClickListener {
            if (ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA)
                == PackageManager.PERMISSION_GRANTED
            ) {
                startActivity(Intent(this, QrScannerActivity::class.java))
            } else {
                ActivityCompat.requestPermissions(
                    this, arrayOf(Manifest.permission.CAMERA), REQUEST_CAMERA
                )
            }
        }

        // Wi-Fi tarama izinleri
        requestWifiPermissions()
    }

    override fun onResume() {
        super.onResume()
        val filter = IntentFilter(WifiManager.SCAN_RESULTS_AVAILABLE_ACTION)
        registerReceiver(wifiScanReceiver, filter)
        startWifiScan()
    }

    override fun onPause() {
        super.onPause()
        unregisterReceiver(wifiScanReceiver)
    }

    private fun requestWifiPermissions() {
        val permissions = mutableListOf<String>()
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION)
            != PackageManager.PERMISSION_GRANTED
        ) {
            permissions.add(Manifest.permission.ACCESS_FINE_LOCATION)
        }
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_WIFI_STATE)
            != PackageManager.PERMISSION_GRANTED
        ) {
            permissions.add(Manifest.permission.ACCESS_WIFI_STATE)
        }
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.CHANGE_WIFI_STATE)
            != PackageManager.PERMISSION_GRANTED
        ) {
            permissions.add(Manifest.permission.CHANGE_WIFI_STATE)
        }
        if (permissions.isNotEmpty()) {
            ActivityCompat.requestPermissions(this, permissions.toTypedArray(), REQUEST_WIFI)
        }
    }

    private fun startWifiScan() {
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION)
            == PackageManager.PERMISSION_GRANTED
        ) {
            val success = wifiManager.startScan()
            if (!success) {
                statusText.text = "Wi-Fi tarama başlatılamadı (sık sık tarama kısıtlaması olabilir)"
            }
        } else {
            statusText.text = "Wi-Fi tarama için konum izni gerekli"
        }
    }

    private fun updateWifiList() {
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION)
            != PackageManager.PERMISSION_GRANTED
        ) {
            return
        }
        val results = wifiManager.scanResults
        val ssids = results.map { it.SSID }.filter { it.isNotEmpty() }.distinct()
        wifiListAdapter.submitList(ssids)
        statusText.text = "${ssids.size} Wi-Fi ağı bulundu"
    }

    /**
     * Girdiyi kara liste ile karşılaştır, şüpheliyse uyarı göster.
     */
    private fun checkAndWarn(input: String, isWifi: Boolean) {
        if (BlacklistManager.isSuspicious(input)) {
            showMalwareWarning(input, isWifi)
        } else {
            Toast.makeText(this, "Güvenli görünüyor: $input", Toast.LENGTH_SHORT).show()
        }
    }

    private fun showMalwareWarning(target: String, isWifi: Boolean) {
        val typeLabel = if (isWifi) "Wi-Fi ağı" else "Bağlantı"
        AlertDialog.Builder(this)
            .setTitle("Kötü amaçlı yazılım olabilir")
            .setMessage("$typeLabel \"$target\" kara listede eşleşti.\n\nBu içerik kötü amaçlı yazılım, kimlik avı veya sahte erişim noktası içerebilir.")
            .setPositiveButton("Yine de devam et") { _, _ ->
                confirmAgain(target, isWifi)
            }
            .setNegativeButton("İptal") { _, _ ->
                Toast.makeText(this, "İşlem iptal edildi", Toast.LENGTH_SHORT).show()
            }
            .setIcon(android.R.drawable.ic_dialog_alert)
            .show()
    }

    private fun confirmAgain(target: String, isWifi: Boolean) {
        AlertDialog.Builder(this)
            .setTitle("Emin misin?")
            .setMessage("\"$target\" ile devam etmek istediğinden emin misin?\n\nBu işlem cihazınızı riske atabilir.")
            .setPositiveButton("Evet, devam et") { _, _ ->
                Toast.makeText(this, "Devam ediliyor: $target", Toast.LENGTH_LONG).show()
                // Gerçek bağlantı mantığı buraya eklenebilir
            }
            .setNegativeButton("Vazgeç") { _, _ ->
                Toast.makeText(this, "Vazgeçildi", Toast.LENGTH_SHORT).show()
            }
            .setIcon(android.R.drawable.ic_dialog_alert)
            .show()
    }

    companion object {
        private const val REQUEST_WIFI = 100
        private const val REQUEST_CAMERA = 101
    }
}
5. Wi-Fi Liste Adaptörü (WifiListAdapter.kt)
kotlin
Kopyala
İndir
package com.example.malwarealert

import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.TextView
import androidx.recyclerview.widget.RecyclerView

class WifiListAdapter(
    private val onItemClick: (String) -> Unit
) : RecyclerView.Adapter<WifiListAdapter.ViewHolder>() {

    private var items: List<String> = emptyList()

    fun submitList(newItems: List<String>) {
        items = newItems
        notifyDataSetChanged()
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): ViewHolder {
        val view = LayoutInflater.from(parent.context)
            .inflate(android.R.layout.simple_list_item_1, parent, false)
        return ViewHolder(view)
    }

    override fun onBindViewHolder(holder: ViewHolder, position: Int) {
        val ssid = items[position]
        holder.textView.text = ssid
        holder.itemView.setOnClickListener { onItemClick(ssid) }
    }

    override fun getItemCount() = items.size

    class ViewHolder(view: View) : RecyclerView.ViewHolder(view) {
        val textView: TextView = view.findViewById(android.R.id.text1)
    }
}
6. QR Tarama Aktivitesi (QrScannerActivity.kt)
kotlin
Kopyala
İndir
package com.example.malwarealert

import android.os.Bundle
import android.widget.Toast
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.camera.core.CameraSelector
import androidx.camera.core.ImageAnalysis
import androidx.camera.core.Preview
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.camera.view.PreviewView
import androidx.core.content.ContextCompat
import com.google.mlkit.vision.barcode.BarcodeScannerOptions
import com.google.mlkit.vision.barcode.BarcodeScanning
import com.google.mlkit.vision.barcode.common.Barcode
import com.google.mlkit.vision.common.InputImage
import java.util.concurrent.Executors

class QrScannerActivity : AppCompatActivity() {

    private lateinit var previewView: PreviewView
    private val executor = Executors.newSingleThreadExecutor()
    private var scanned = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        previewView = PreviewView(this)
        setContentView(previewView)
        startCamera()
    }

    private fun startCamera() {
        val cameraProviderFuture = ProcessCameraProvider.getInstance(this)
        cameraProviderFuture.addListener({
            val cameraProvider = cameraProviderFuture.get()

            val preview = Preview.Builder().build().also {
                it.setSurfaceProvider(previewView.surfaceProvider)
            }

            val options = BarcodeScannerOptions.Builder()
                .setBarcodeFormats(Barcode.FORMAT_QR_CODE)
                .build()
            val scanner = BarcodeScanning.getClient(options)

            val analysis = ImageAnalysis.Builder()
                .setBackpressureStrategy(ImageAnalysis.STRATEGY_KEEP_ONLY_LATEST)
                .build()
                .also { imageAnalysis ->
                    imageAnalysis.setAnalyzer(executor) { imageProxy ->
                        val mediaImage = imageProxy.image
                        if (mediaImage != null && !scanned) {
                            val image = InputImage.fromMediaImage(
                                mediaImage,
                                imageProxy.imageInfo.rotationDegrees
                            )
                            scanner.process(image)
                                .addOnSuccessListener { barcodes ->
                                    barcodes.firstOrNull()?.rawValue?.let { value ->
                                        if (!scanned) {
                                            scanned = true
                                            runOnUiThread {
                                                handleQrResult(value)
                                            }
                                        }
                                    }
                                }
                                .addOnCompleteListener {
                                    imageProxy.close()
                                }
                        } else {
                            imageProxy.close()
                        }
                    }
                }

            cameraProvider.unbindAll()
            cameraProvider.bindToLifecycle(
                this,
                CameraSelector.DEFAULT_BACK_CAMERA,
                preview,
                analysis
            )
        }, ContextCompat.getMainExecutor(this))
    }

    private fun handleQrResult(value: String) {
        if (BlacklistManager.isSuspicious(value)) {
            AlertDialog.Builder(this)
                .setTitle("Kötü amaçlı yazılım olabilir")
                .setMessage("QR kod içeriği kara listede eşleşti:\n\n$value")
                .setPositiveButton("Yine de devam et") { _, _ ->
                    confirmAgain(value)
                }
                .setNegativeButton("İptal") { _, _ ->
                    finish()
                }
                .setIcon(android.R.drawable.ic_dialog_alert)
                .show()
        } else {
            Toast.makeText(this, "QR kod güvenli: $value", Toast.LENGTH_LONG).show()
            finish()
        }
    }

    private fun confirmAgain(value: String) {
        AlertDialog.Builder(this)
            .setTitle("Emin misin?")
            .setMessage("\"$value\" ile devam etmek istediğinden emin misin?")
            .setPositiveButton("Evet") { _, _ ->
                Toast.makeText(this, "Devam ediliyor", Toast.LENGTH_SHORT).show()
                finish()
            }
            .setNegativeButton("Vazgeç") { _, _ ->
                finish()
            }
            .show()
    }

    override fun onDestroy() {
        super.onDestroy()
        executor.shutdown()
    }
}
7. Düzen Dosyası (activity_main.xml)
xml
Kopyala
İndir
Çalıştır
<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:padding="16dp">

    <EditText
        android:id="@+id/urlInput"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:hint="Bağlantı girin (URL)"
        android:inputType="textUri" />

    <Button
        android:id="@+id/checkUrlButton"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="8dp"
        android:text="Bağlantıyı Kontrol Et" />

    <Button
        android:id="@+id/scanQrButton"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="8dp"
        android:text="QR Kod Tara" />

    <TextView
        android:id="@+id/statusText"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="16dp"
        android:text="Wi-Fi taranıyor..."
        android:textStyle="bold" />

    <androidx.recyclerview.widget.RecyclerView
        android:id="@+id/wifiRecyclerView"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_marginTop="8dp"
        android:layout_weight="1" />

</LinearLayout>
Kurulum Adımları

Android Studio'da yeni proje oluşturun: "Empty Views Activity" seçin, dil olarak Kotlin, minimum SDK 24.

Bağımlılıkları ekleyin: Yukarıdaki build.gradle.kts içeriğini app/build.gradle.kts ile değiştirin, ardından Gradle Sync yapın.

İzinleri yapılandırın: AndroidManifest.xml içeriğini yukarıdakiyle değiştirin.

Kaynak dosyaları oluşturun: MainActivity.kt, QrScannerActivity.kt, BlacklistManager.kt, WifiListAdapter.kt dosyalarını com.example.malwarealert paketine ekleyin.

Düzen dosyasını oluşturun: res/layout/activity_main.xml dosyasını yukarıdaki içerikle değiştirin.

Derleyin ve çalıştırın: Gerçek bir cihazda veya emülatörde çalıştırın (emülatör Wi-Fi taramasını simüle edemez, gerçek cihaz önerilir).

Önemli Notlar

Wi-Fi tarama kısıtlamaları: Android 9+ arka planda tarama sıklığını sınırlar, ön planda 2 dakikada en fazla 4 tarama yapılabilir. Uygulama onResume içinde tarama başlatır, SCAN_RESULTS_AVAILABLE_ACTION yayınını dinleyerek sonuçları alır.

Konum izni zorunluluğu: Android 10+ cihazlarda Wi-Fi tarama sonuçları almak için ACCESS_FINE_LOCATION izni ve konum hizmetinin açık olması gerekir.

QR tarama: ML Kit'in paketlenmiş modeli kullanılır, ilk kullanımda indirme gerekmez. Kamera izni çalışma zamanında istenir.-
3

Kara liste: BlacklistManager içinde sabit kodlanmıştır, gerçek kullanımda uzaktan güncellenebilir veya daha kapsamlı hale getirilebilir.