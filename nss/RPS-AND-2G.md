# MF297D: NSS RPS ve 2,4 GHz incelemesi

Güncel proje varsayılanı kullanıcı isteğiyle PA / 2,4 GHz 30 hedefi / 5 GHz 26 dBm
isteğidir. Aşağıdaki TR/20 ölçümleri önceki karşılaştırma aşamasını anlatır.
[Güncel seçimler ve geri dönüş](RF2G-TARGET-PROFILES.md).

## NSS RPS

5 Aralık 2026'da kendi cihazımızda `nss.general.enable_rps=0` ve
`dev.nss.rps.enable=0` doğrulandı. `nss_queue0` CPU0'da yaklaşık 19,8 milyon
kesme saymışken `nss_queue1` sıfırdı. `enable_rps=1` kaydedilip mevcut
`nss-irq-affinity` yardımcısı çalıştırılınca queue1 CPU1'de artmaya başladı;
izleyen kayıtta 164 binin üzerine çıktı. VPN bağlantısı açık kaldı.

Sorun ek bir sysctl dosyası eksikliği değil, MF297D varsayılanının yardımcının
erken çıkmasına neden olmasıydı. NSS sürücüsü ve radyo kesmeleri hazır olduktan
sonra yardımcıyı çağıran `nss-dwmac-up` zaten mevcuttu. Bu sıra korunuyor.

- Yeni MF297D varsayılanı `enable_rps=1`.
- Eski ayarlar Keep Settings ile korunduğunda da bir defalık UCI migration
  RPS'yi açar ve `mf297d_rps_migrated=1` kaydeder. Sonraki kullanıcı kapatma
  tercihleri tekrar zorla açılmaz.
- `hash_bitmap=3`, iki ARM CPU'sunun kullanılabilmesini ifade eder; her akışın
  iki CPU'ya eşit bölüneceği veya VPN hızının ikiye katlanacağı anlamına gelmez.
- Mevcut yardımcı modemli iki çekirdekli cihazda N2H önceliklerini CPU1'e
  yönlendirir; USB/modem kesmesi CPU0'da kalır. Bunlar ikinci bir NSS donanım
  çekirdeği değil, host ARM CPU'larıdır.
- Watchdog değiştirilmez; periyodik izleme döngüsü eklenmez.

Kontrol:

```sh
uci get nss.general.enable_rps
sysctl dev.nss.rps.enable dev.nss.rps.hash_bitmap
grep -E 'nss_queue[01]' /proc/interrupts
```

## 2,4 GHz rehberindeki doğrulanan ve doğrulanmayan noktalar

Kendi `bdwlan.b24` dosyamız 131073 bayt ve son baytı sıfır; kalibrasyon 131072
bayt. İlk 131072 baytın XOR16 sonucu her ikisinde de `ffff`. Rehberde belirtilen
CCK alanındaki yedi bayt `0x54`; OFDM/HE alanındaki 190 bayt `0x2c..0x40`
aralığında. Board ile cihazın kalibrasyonundaki hedef tablolar eşleşiyor.

Bu ilk karşılaştırmada rehberin `PA` ülke kodu ve 24/26/28 dBm çıkış adımları
uygulanmadı; cihaz TR'de kaldı. [Linux wireless-regdb TR kaydı](https://kernel.googlesource.com/pub/scm/linux/kernel/git/wens/wireless-regdb/+/refs/heads/master/db.txt)
2,4 GHz için 20 dBm sınırı tanımlar. `iw` veya firmware'in bildirdiği değer,
anten dahil kalibre EIRP ya da tüm HE modlarının gerçek çıkış gücü ölçümü değildir.

Rehberdeki her moda sabit +3 dB ekleyen MIMO hesabı, checksum doğruluğu ve tek
istemcinin MCS/RSSI sonuçları, evrensel PA doyum/EVM sınırını kanıtlamaz.
Bu cihazda 24/26/28 dBm fiziksel güç veya EVM ölçümü yapılmadı.

## Sınırlı OFDM/HE denemesi

Kaynaklara ayrı bir `two_g` profili eklendi. İlk 24 hedefli seçimde doğrulanmış b24 dosyasında yalnız
`0x45c8..0x4685` içindeki 190 hedef bayta rehberin +5 dB hedef adımı uygulanır.
CCK, CTL, 5 GHz alanları ve MAC/ölçülmüş kalibrasyon baytları korunur. Checksum
yenilenir; 131073 baytlık board uzunluğu ve son sıfır bayt korunur. Bilinmeyen
BDF, hatalı checksum veya uyuşmayan hedef tablosunda profil uygulanmaz.
Çıktılar yalnız RAM'den bağlanır; ART/MTD/ENV yazılmaz.

Sonradan eklenen [26/30 deneysel hedef seçimleri](RF2G-TARGET-PROFILES.md)
CCK hedeflerini de değiştirir. Bu isimler gerçek RF çıkışı veya EVM ölçümü değildir.
Yardımcıya seçim verilmezse 24 kullanılır; güncel proje yapılandırması açıkça 30 seçer.

**Bu karşılaştırmanın yapıldığı sürümde profil genel varsayılanda kapalıydı.**
İstemci karşılaştırmasında tekrarlanabilir hız kazancı görülmedi ve EVM ölçülmedi.
Sonraki 30 hedefli açılış kontrolü bu hız ölçümlerinden ayrıdır. İlk profil +5 dB gerçek RF
kazancı veya 24/26 dBm yayın garantisi vermez; TR/20 dBm sınırı korunur.

Desteklenen kendi cihazında denemek için:

```sh
uci set wireless.radio0.country='TR'
uci set wireless.radio0.txpower='20'
uci set mf297d-rf.general.two_g='1'
uci commit wireless
uci commit mf297d-rf
reboot
```

Sadece `wifi reload` BDF'yi yeniden yüklemek için yeterli değildir; NSS/Q6
sürücüsünü canlı boşaltıp yüklemeyin. Kapatmak için `two_g=0` kaydedip yeniden
başlatın. 5 GHz profili ayrı `general.enabled` ayarıyla yönetilmeye devam eder.

Kendi cihazımızdaki açılış kontrolünde profil etkinleşti; `iw` 20 dBm,
firmware `Channel TX power=40` bildirdi. Etkin dosyaların hash'leri native/ARM64
yardımcı doğrulamasıyla eşleşti. RPS yeniden başlatma sonrası kendiliğinden
açıldı ve CPU1 kuyruğu trafik taşımaya devam etti. Sonradan tamamlanan
[üç aşamalı istemci karşılaştırmasında](RF-CLIENT-TEST-20261205.md) hız medyanları
profil açık / stok / tekrar açık için 137,19 / 138,43 / 91,79 Mbps oldu.
Tekrarlanabilir sinyal/hız artışı ve uzun süreli RF kararlılığı doğrulanmış değildir.
