# MF297D 5 GHz hedef güç profili

5 Aralık 2026 testinde TR / kanal 116 / HE80 ile 26 dBm runtime sınırı
çalıştı. Telefonun 802.11k raporunda 18 dBm sınırında medyan -73 dBm,
26 dBm sınırında -63 dBm ölçüldü. Bu alıcı sinyal raporudur; kalibre RF/EVM
ölçümü veya hız artışı kanıtı değildir. 26 dBm bütün kanallarda kullanılabilir
ya da bütün cihazlar için azami güvenli güç olarak sunulmuyor.

`nss/build.sh` açılış yardımcısını firmware'e ekler. Başlangıçta, NSS radyoyu
yüklemeden önce, doğrulanmış b60 dosyasının hedef tablosuna +8 dB uygulanır.
Her cihazın kendi kalibrasyonu kullanılır. Değişiklik yalnız `/tmp` kopyalarına
yapılır ve RAM'den bağlanır; ART/MTD/bootloader/ENV yazılmaz. Firmware içindeki
orijinaller korunur. Bilinmeyen BDF veya uyuşmayan kalibrasyonda orijinal profil
bırakılır ve sistem günlüğüne neden yazılır. Her açılışta orijinalden üretildiği
için artış üst üste eklenmez.

Ülke kodu, CTL, DFS, NSS ve RPS değiştirilmez. Kanalın ülke/güç sınırı geçerlidir.
LuCI'de istenen güç, sürücünün/FW'nin bildirdiği güç ve anten dahil gerçek EIRP
aynı ölçümler değildir. Anten kazancı ve fiziksel RF ölçümü olmadan uygunluk veya
donanım güvenliği doğrulanmış sayılmaz. DFS kanalında açılış beklemesi olabilir.

Etkinleştirme ayarı: `/etc/config/mf297d-rf`, `general.enabled=1`.
Bu derlemede profil varsayılan olarak açıktır. Devre dışı bırakıp fabrika hedef
tablosuna dönmek için cihazın SSH terminalinde:

```sh
uci set mf297d-rf.general.enabled='0'
uci commit mf297d-rf
reboot
```

Yeniden açmak için aynı ayarı `1` yapıp yeniden başlatın. Sürücüyü canlı
boşaltıp yüklemeyin. Sonucu kontrol etmek için:

```sh
logread -e mf297d-rf
iw dev
```

Test sırasında sıcaklık 62–65 °C idi; kısa gözlemde yeni firmware çökmesi
görülmedi. Uzun süreli yük, tüm Wi-Fi 6 istemciler, EVM ve hız kazanımı henüz
doğrulanmadı. Cihaza özel kalibrasyon veya özel ayar dosyaları bu depoya eklenmez.
