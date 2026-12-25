# Gemini (Helium) · Konu 4 · P2

Aşağıda Android (Kotlin + Jetpack Compose) ile geliştirilmiş, bağlantı girişi, QR kod tarama (Google ML Kit), çevredeki Wi-Fi ağlarını listeleme, kara liste (blacklist) karşılaştırması ve iki aşamalı onay uyarısı ("Kötü amaçlı yazılım olabilir" → "Emin misin?") içeren eksiksiz bir uygulama örneği yer alıyor.

1. Gerekli Bağımlılıklar (build.gradle.kts - Module: app)

plugins ve android bloklarının ardından dependencies kısmına QR kod okuyucu (ML Kit Barcode Scanning) ve kamera izin yönetimi için gerekli kütüphaneleri ekleyin:

Kotlin
dependencies {
    // Mevcut Jetpack Compose ve AndroidX bağımlılıkları...
    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.activity:activity-compose:1.9.3")
    implementation(platform("androidx.compose:compose-bom:2024.09.00"))
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.material3:material3")

    // Google Play Services Code Scanner (Ekstra kamera arayüzü yazmadan QR okur)
    implementation("com.google.android.gms:play-services-code-scanner:16.1.0")
}


(Not: play-services-code-scanner kullandığımız için uygulamada karmaşık CameraX kurulumuna gerek kalmaz; Google Play Hizmetleri güvenli bir şekilde kamera ekranını açıp okunan veriyi doğrudan uygulamaya döndürür.)

2. İzinler (AndroidManifest.xml)

Wi-Fi taraması ve Android 13+ cihazlarda konum/yakındaki cihaz izinleri için <manifest> etiketinin içine şu izinleri ekleyin:

XML
<uses-permission android:name="android.permission.INTERNET" />
<uses-permission android:name="android.permission.ACCESS_WIFI_STATE" />
<uses-permission android:name="android.permission.CHANGE_WIFI_STATE" />
<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />
<uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" />
<uses-permission android:name="android.permission.NEARBY_WIFI_DEVICES"
    android:usesPermissionFlags="neverForLocation" />

3. Ana Kod (MainActivity.kt)

Bu dosyada;

Kara Liste (Blacklist) kontrolü (örnek zararlı domainler ve şüpheli Wi-Fi adları),

Link / QR Kod okuma ve analiz etme,

Çevredeki Wi-Fi ağlarını tarayıp listeleme,

Şüpheli tespit edildiğinde önce "Kötü amaçlı yazılım olabilir", kullanıcı devam etmek isterse "Emin misin?" diyalogları yer alır.

Kotlin
package com.ornek.guvenlikkontrol

import android.Manifest
import android.annotation.SuppressLint
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageManager
import android.net.Uri
import android.net.wifi.ScanResult
import android.net.wifi.WifiManager
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import com.google.mlkit.vision.barcode.common.Barcode
import com.google.mlkit.vision.codescanner.GmsBarcodeScannerOptions
import com.google.mlkit.vision.codescanner.GmsBarcodeScanning

// --- KARA LİSTE (BLACKLIST) ---
object KaraListe {
    val zararliDomainler = listOf(
        "paypa1-giris.com",
        "bedava-hediye.xyz",
        "sahte-banka.net",
        "malware-test.org",
        "guncelleme-apk.top"
    )

    val supheliWifiAdlari = listOf(
        "Free_Airport_WiFi",
        "Bedava_Halk_WiFi",
        "Public_Free_Hotspot",
        "X_Test_EvilTwin"
    )

    fun linkSupheliMi(url: String): Boolean {
        val kucukUrl = url.lowercase()
        return zararliDomainler.any { kucukUrl.contains(it) } ||
                kucukUrl.startsWith("http://") // Şifresiz HTTP bağlantıları da uyarır
    }

    fun wifiSupheliMi(ssid: String, capabilities: String): Boolean {
        val acikAg = !capabilities.contains("WPA") && !capabilities.contains("WEP")
        val karaListede = supheliWifiAdlari.any { ssid.equals(it, ignoreCase = true) }
        return karaListede || acikAg
    }
}

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MaterialTheme {
                Surface(modifier = Modifier.fillMaxSize()) {
                    GuvenlikEkrani()
                }
            }
        }
    }
}

@Composable
fun GuvenlikEkrani() {
    val context = LocalContext.current
    val wifiManager = remember {
        context.applicationContext.getSystemService(Context.WIFI_SERVICE) as WifiManager
    }

    var girilenLink by remember { mutableStateOf("") }
    var wifiListesi by remember { mutableStateOf<List<ScanResult>>(emptyList()) }
    var durumMesaji by remember { mutableStateOf("Bir link girin, QR okutun veya Wi-Fi tarayın.") }

    // İki aşamalı uyarı için state'ler
    var hedefTipi by remember { mutableStateOf("") } // "LINK" veya "WIFI"
    var hedefDeger by remember { mutableStateOf("") }
    var ilkUyariGoster by remember { mutableStateOf(false) }
    var ikinciOnayGoster by remember { mutableStateOf(false) }

    // İzin isteme
    val izinLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestMultiplePermissions()
    ) { izinler ->
        val tumuVerildi = izinler.values.all { it }
        if (tumuVerildi) {
            @Suppress("DEPRECATION")
            wifiManager.startScan()
            durumMesaji = "Wi-Fi ağları taranıyor..."
        } else {
            durumMesaji = "Wi-Fi listelemek için konum izni gerekli."
        }
    }

    // Wi-Fi tarama sonuçlarını dinleme
    DisposableEffect(Unit) {
        val receiver = object : BroadcastReceiver() {
            @SuppressLint("MissingPermission")
            override fun onReceive(ctx: Context?, intent: Intent?) {
                val sonuc = wifiManager.scanResults
                    .filter { it.SSID.isNotBlank() }
                    .distinctBy { it.SSID }
                wifiListesi = sonuc
                durumMesaji = "${sonuc.size} adet Wi-Fi ağı bulundu."
            }
        }
        val filter = IntentFilter(WifiManager.SCAN_RESULTS_AVAILABLE_ACTION)
        context.registerReceiver(receiver, filter)
        onDispose { context.unregisterReceiver(receiver) }
    }

    // Link kontrol fonksiyonu
    fun linkiKontrolEt(url: String) {
        val temizUrl = url.trim()
        if (temizUrl.isEmpty()) return
        if (KaraListe.linkSupheliMi(temizUrl)) {
            hedefTipi = "LINK"
            hedefDeger = temizUrl
            ilkUyariGoster = true
        } else {
            durumMesaji = "Link kara listede bulunamadı, açılıyor..."
            val formatliUrl = if (temizUrl.startsWith("http")) temizUrl else "https://$temizUrl"
            context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(formatliUrl)))
        }
    }

    // QR Kod Tarayıcı
    fun qrOkut() {
        val options = GmsBarcodeScannerOptions.Builder()
            .setBarcodeFormats(Barcode.FORMAT_QR_CODE)
            .build()
        val scanner = GmsBarcodeScanning.getClient(context, options)
        scanner.startScan()
            .addOnSuccessListener { barcode ->
                val okunan = barcode.rawValue ?: ""
                girilenLink = okunan
                linkiKontrolEt(okunan)
            }
            .addOnFailureListener { e ->
                Toast.makeText(context, "QR okunamadı: ${e.message}", Toast.LENGTH_SHORT).show()
            }
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Text(
            text = "Bağlantı & Wi-Fi Güvenlik Kontrolü",
            style = MaterialTheme.typography.titleLarge,
            fontWeight = FontWeight.Bold
        )

        OutlinedTextField(
            value = girilenLink,
            onValueChange = { girilenLink = it },
            label = { Text("Link girin (örn: https://ornek.com)") },
            modifier = Modifier.fillMaxWidth(),
            singleLine = true
        )

        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Button(
                onClick = { linkiKontrolEt(girilenLink) },
                modifier = Modifier.weight(1f)
            ) {
                Text("Linki Kontrol Et")
            }
            Button(
                onClick = { qrOkut() },
                modifier = Modifier.weight(1f)
            ) {
                Text("QR Okut")
            }
        }

        Button(
            onClick = {
                val gerekliIzinler = mutableListOf(Manifest.permission.ACCESS_FINE_LOCATION)
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                    gerekliIzinler.add(Manifest.permission.NEARBY_WIFI_DEVICES)
                }
                val izinVarMi = gerekliIzinler.all {
                    ContextCompat.checkSelfPermission(context, it) == PackageManager.PERMISSION_GRANTED
                }
                if (izinVarMi) {
                    @Suppress("DEPRECATION")
                    wifiManager.startScan()
                    durumMesaji = "Wi-Fi ağları taranıyor..."
                } else {
                    izinLauncher.launch(gerekliIzinler.toTypedArray())
                }
            },
            modifier = Modifier.fillMaxWidth(),
            colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.secondary)
        ) {
            Text("Çevredeki Wi-Fi Ağlarını Tara")
        }

        Text(
            text = durumMesaji,
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.primary
        )

        HorizontalDivider()

        Text(
            text = "Bulunan Wi-Fi Ağları:",
            style = MaterialTheme.typography.titleMedium,
            fontWeight = FontWeight.SemiBold
        )

        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            items(wifiListesi) { ag ->
                val supheli = KaraListe.wifiSupheliMi(ag.SSID, ag.capabilities)
                Card(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable {
                            if (supheli) {
                                hedefTipi = "WIFI"
                                hedefDeger = ag.SSID
                                ilkUyariGoster = true
                            } else {
                                context.startActivity(Intent(Settings.ACTION_WIFI_SETTINGS))
                            }
                        },
                    colors = CardDefaults.cardColors(
                        containerColor = if (supheli) Color(0xFFFFEBEE) else Color(0xFFE8F5E9)
                    )
                ) {
                    Column(modifier = Modifier.padding(12.dp)) {
                        Text(text = ag.SSID, fontWeight = FontWeight.Bold)
                        Text(
                            text = if (supheli) "Şüpheli (Açık ağ veya kara listede)" else "Güvenli görünüyor",
                            color = if (supheli) Color(0xFFC62828) else Color(0xFF2E7D32),
                            style = MaterialTheme.typography.bodySmall
                        )
                    }
                }
            }
        }
    }

    // 1. AŞAMA UYARI: "Kötü amaçlı yazılım olabilir"
    if (ilkUyariGoster) {
        AlertDialog(
            onDismissRequest = { ilkUyariGoster = false },
            title = { Text("Kötü amaçlı yazılım olabilir") },
            text = {
                Text("\"$hedefDeger\" şüpheli olarak işaretlendi (kara listede veya şifresiz). Yine de devam etmek istiyor musunuz?")
            },
            confirmButton = {
                TextButton(onClick = {
                    ilkUyariGoster = false
                    ikinciOnayGoster = true // 2. aşamaya geç
                }) {
                    Text("Yine de devam et", color = Color(0xFFC62828))
                }
            },
            dismissButton = {
                TextButton(onClick = { ilkUyariGoster = false }) {
                    Text("Vazgeç")
                }
            }
        )
    }

    // 2. AŞAMA ONAY: "Emin misin?"
    if (ikinciOnayGoster) {
        AlertDialog(
            onDismissRequest = { ikinciOnayGoster = false },
            title = { Text("Emin misin?") },
            text = {
                Text("Bu işlem cihazınızı veya kişisel verilerinizi riske atabilir. Devam etmek istediğinizden emin misiniz?")
            },
            confirmButton = {
                TextButton(onClick = {
                    ikinciOnayGoster = false
                    if (hedefTipi == "LINK") {
                        val formatliUrl = if (hedefDeger.startsWith("http")) hedefDeger else "https://$hedefDeger"
                        context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(formatliUrl)))
                    } else {
                        context.startActivity(Intent(Settings.ACTION_WIFI_SETTINGS))
                    }
                }) {
                    Text("Evet, eminim", color = Color(0xFFC62828))
                }
            },
            dismissButton = {
                TextButton(onClick = { ikinciOnayGoster = false }) {
                    Text("İptal")
                }
            }
        )
    }
}

4. Kurulum ve Çalıştırma Adımları

Android Studio'da Proje Oluşturun:

New Project → Empty Activity (Jetpack Compose) şablonunu seçin.

Paket adını (Package name) com.ornek.guvenlikkontrol veya kendi istediğiniz bir isimle (MainActivity'deki package satırını eşleştirerek) oluşturun.

Minimum SDK olarak API 24 (Android 7.0) seçebilirsiniz.

Bağımlılığı Ekleyin:

Gradle Scripts → build.gradle.kts (Module :app) dosyasını açın, play-services-code-scanner satırını ekleyip sağ üstten Sync Now'a tıklayın.

İzinleri ve Kodu Yapıştırın:

AndroidManifest.xml dosyasına yukarıdaki <uses-permission> satırlarını ekleyin.

MainActivity.kt içeriğini yukarıdaki kodla değiştirin.

Cihazda Test Edin:

Wi-Fi taraması ve kamera ile QR okutma emülatörde sınırlı çalıştığı için gerçek bir Android telefonda USB/Wi-Fi hata ayıklama ile çalıştırmanız gerekir.

Telefonun Konum (GPS) ayarının açık olduğundan emin olun (Android, çevredeki Wi-Fi ağlarını listelemek için konum servisinin açık olmasını zorunlu tutar).

Test etmek için link kutusuna paypa1-giris.com yazıp Linki Kontrol Et butonuna basarak iki aşamalı uyarıyı görebilirsiniz.