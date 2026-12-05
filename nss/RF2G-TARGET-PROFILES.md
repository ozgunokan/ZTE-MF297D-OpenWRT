# 2,4 GHz deneysel hedef profilleri

`two_g=1` ile açılan profil `two_g_target` üzerinden seçilir. Seçim belirtilmezse
önceki 24 hedefli profil kullanılır. Güncel proje yapılandırması açık olarak
`two_g=1`, `two_g_target=30` ve Wi-Fi şablonunda PA seçer. Profil adları kalibre
çıkış gücü ölçümü değildir. Eski `files/etc/config/mf297d-rf` yapılandırmaları
derleme sırasında korunduğundan mevcut alanlarda değerleri kontrol edin.

| Seçim | OFDM/HE hedef değişimi | CCK hedef baytları |
| --- | --- | --- |
| 24 | +20 çeyrek adım (+5 dB) | Orijinal `0x54` korunur |
| 26 | +28 çeyrek adım (+7 dB) | `0x5c` |
| 30 | +44 çeyrek adım (+11 dB) | `0x6c` |

Bu dönüşüm yalnız doğrulanan orijinal b24 tablosuna uygulanır. CCK alanı yedi,
OFDM/HE alanı 190 bayttır. 26/30 seçiminde yalnız bu 197 hedef baytı ve checksum
değişir. MAC, ölçülmüş kalibrasyon alanları, CTL ve 5 GHz hedef tablosu korunur.
Board ve cihazın kendi kalibrasyonu eşleşmezse işlem durur. Dosyalar RAM'den
bağlanır; ART/MTD/ENV yazılmaz. Yama birikimli uygulanmaz.

30 seçimi yalnız açık PA ülke seçimiyle denenir. Ülke/firmware sınırları ayrıca
geçerlidir; yanlış ülke seçimi bulunduğunuz yerin kanal/güç kurallarını değiştirir.
Paylaşılan rehber başka bir cihazın 28 hedefinde hız düşüşü bildirmektedir.
Daha yüksek hedef değerleri doğrusal güç artışı veya daha iyi bağlantı anlamına
gelmez; EVM, gerçek EIRP ve uzun süreli RF kararlılığı bu yardımcıyla ölçülmez.

Seçilen hedefi değiştirdikten sonra normal reboot gerekir. `wifi reload`, BDF
dosyasını yeniden yüklemez; ath11k/Q6 sürücülerini canlı boşaltıp yüklemeyin.

```sh
uci set mf297d-rf.general.two_g_target='24'
uci commit mf297d-rf
reboot
```

Bu komut önceki deneysel profile döner. Tam stok hedefleri için `two_g=0`
kaydedilip normal reboot yapılır. Canlı seçim `/tmp/mf297d-rf2g-profile/target`
dosyasından, bildirilen kanal gücü `iw` ve firmware PDEV istatistiğinden okunur.

## 5 Aralık 2026 sınırlı açılış kontrolü

30 hedefi kullanıcının isteğiyle kendi cihazında PA altında denendi. Normal
reboot sonrasında 2,4 GHz kanal 1 / HE20 için `iw` 30 dBm, firmware PDEV
`Channel TX power=60` bildirdi. 5 GHz aynı 80 MHz blokta 26 dBm / PDEV 52 kaldı.
Etkin board ve cihaz kalibrasyonunun SHA256 değerleri ARM64 yardımcı çıktısıyla
eşleşti. RPS, NSS, LTE QMAP, VPN HTTP 200 ve NFC kontrolleri geçti; telefona
20 adet 1200 bayt pingte kayıp yoktu (ortalama 4,827 ms).

Bu kontrol 30 hedefinin yüklendiğini ve temel bağlantının çalıştığını gösterir.
Gerçek 30 dBm RF/EIRP, EVM, yüksek yük verimi veya daha iyi kapsama doğrulanmadı.
Önceki 24 profiliyle karşılaştırmalı hız kazancı iddiası yoktur. Kullanıcının
özel derlemesinde seçim 30 olarak kaydedildi. Sonraki kullanıcı isteğiyle proje
varsayılanı da PA / 30 hedefli 2,4 GHz ve 26 dBm istekli 5 GHz olarak güncellendi.
