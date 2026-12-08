# MF297D LTE QMAP veri yolu

Bu entegrasyon kullanıcının `qmap-apply.sh` ve beraberindeki
`qmi.sh-qmap.patch` / `qmi.sh.qmap` dosyalarını temel alır.
Watchdog değiştirilmez. Cihaza kendiliğinden komut göndermez.

QMI modem yönetimi korunur: protokol yine `qmi`, kontrol cihazı yine
`/dev/cdc-wdm0` olur. `uqmi`, `luci-proto-qmi` ve `qmi_wwan` kaldırılmaz.
Değişen, USB üzerinden LTE verisinin QMAP paketleri halinde taşınmasıdır.
Çekirdek bu paketleri `qmimux` arayüzünde ayırır; netifd LTE adreslerini,
rotalarını ve DNS bilgisini bu arayüze bağlar. IPv4 ve IPv6 WDS oturumları
aynı mux kimliğine ayrı ayrı bağlanır.

Yeni derleme için eklenen varsayılanlar:

```uci
config interface 'lte'
 option proto 'qmi'
 option autoconnect '1'
 option device '/dev/cdc-wdm0'
 option qmap '1'
 option mux_id '1'
 option dl_max_size '16384'
 option dl_max_count '32'
```

Bu parça mevcut LTE bölümünün tamamının yerine kopyalanmamalıdır.
APN, PIN, açılışta başlatma, güvenlik duvarı ve diğer kullanıcı ayarları korunur.
Genel imajdaki `auto '0'` tercihi değiştirilmez. UCI defaults yalnız eksik QMAP
seçeneklerini ekler; açıkça kaydedilmiş `qmap '0'` değerini değiştirmez.

## Ubuntu'da derleme

```sh
cd ~/MF297D
git pull --ff-only
sh nss/build.sh nand ~/build-mf297d-nand
```

Hem `configure.sh` hem `build.sh` uqmi kaynak yamasını uygular. Varsa
`files/lib/netifd/proto/qmi.sh` kopyası da kontrol edilir; eski bir yedek,
paketteki yeni dosyayı ezemez. Kaynak beklenen sürümle uyuşmuyorsa derleme
dosyaları değiştirmeden durur. Aynı entegrasyon tekrar uygulanabilir.
Uygun kaynak kontrolü, modem/bootloader hash kontrolü değildir.

Yama modemden QMAP kabulünü kontrol eder; reddedilirse düz IP oturumu
başlatmış gibi devam etmez. USB alım tamponu için alt arayüz MTU'su
16385, normal `qmimux` IP MTU'su varsayılan olarak 1500 olur. Büyük alt
arayüz MTU'su internet paketlerinin 16 KB gönderildiği anlamına gelmez.
Bu entegrasyon tek LTE mux kullanımını temel alır; başka yazılımların aynı
modemde oluşturduğu çoklu mux düzeniyle birlikte doğrulanmamıştır.

## Kurulumdan sonra elle doğrulama

Bu komutlar yalnız bilgi okur:

```sh
uci show network.lte
ifstatus lte
ip -d link show wwan0
ip -d link show "$(ifstatus lte | jsonfilter -e '@.l3_device')"
uqmi -s -d /dev/cdc-wdm0 -t 2000 --wda-get-data-format
logread | grep -E 'QMAP|qmimux|netifd.*lte'
```

LTE açıkken `ifstatus lte` içindeki `l3_device` alanında `qmimux…`, modem
formatında ham IP ve QMAP beklenir. QMAP, NSS hızlandırmasının veya belirli
bir indirme hızının garantisi değildir. TTL/NSS politikaları değiştirilmez.

## Geri dönüş

QMAP veri biçimi modem üzerinde kalabildiği için yalnız `ifup` yeterli değildir.
Normal QMI ham IP yoluna dönmek için, bağlantının kesilmesini bekleyerek:

```sh
uci set network.lte.qmap='0'
uci commit network
sync
reboot
```

Verilen scriptteki `divine-talaria restart`, internet erişimi kontrolü ve
otomatik rollback/reboot firmware açılışına eklenmemiştir. Watchdog'a hiçbir
yama uygulanmaz. Scriptte belirtilen QMI reset komutu da kullanılmaz.

## Doğrulama kapsamı

```sh
python3 nss/tests/test_qmap.py
```

Kaynak uygulama/tekrar uygulama, kullanıcı ayarlarının korunması, eski overlay
kontrolü ve taklit modem ile QMAP hata yolları çevrimdışı test edilir.
Bu kaynak güncellemesi yeni firmware Release'i değildir. Yeni imajın gerçek
SIM, yeniden açılış ve hız testleri ayrıca yapılmalıdır.

## LTE kopunca bağlı görünme düzeltmesi — 8 Aralık 2026

Canlı cihazda netifd `up: true` ve eski IP/rotayı tutarken, aynı bağlantının
WDS istemcisi `disconnected` ve `Out of call` döndürüyordu. Yeniden bağlantı
kurulunca IP değişti ve internet geri geldi. İlk şebeke kopuşunun nedeni
eldeki kayıtlardan belirlenemedi; USB reseti görülmedi. Sinyal kalitesi zayıftı.

MF297D QMAP oturumuna netifd tarafından yönetilen `mf297d-qmi-session` görevi
eklendi. Her 10 saniyede yalnız o oturumun WDS durumunu kontrol eder; statik
IPv4 kullanımında modem IP'sini de netifd adresiyle karşılaştırır. Aynı sorun
iki ardışık ölçümde doğrulanırsa görev çıkar; netifd normal kapatma/yeniden
bağlama akışıyla WDS istemcisini temizler, IP/rota/DNS'yi yeniden alır.
Manuel kapatmada görev durdurulur. Eski CID/PDH başka oturuma aitse işlem yapmaz.
QMI zaman aşımı, başarısız ping, VPN veya DNS hatası yeniden bağlanma sebebi değildir.
Bu düzeltme sistem watchdog'unu değiştirmez; cihazı veya modemi yeniden başlatmaz.

IPv4 için `autoconnect '1'` yeni imajın varsayılanıdır. Var olan bir yedekteki
açık `autoconnect '0'` tercihi otomatik değiştirilmez. Canlı test edilen cihazda
bu değer ayrıca `1` yapıldı. Kullanıcı ayarı gerekiyorsa:

```sh
uci set network.lte.autoconnect='1'
uci commit network
```

Doğrulama: gerçek WDS oturumu kontrollü kesildi, görev kopuşu algıladı,
netifd otomatik yeniden bağlandı ve doğrudan HTTPS / Xray SOCKS üzerinden
HTTP 200 alındı. Bu, uzun süreli şebeke kararlılığı veya bütün RF kopuşlarının
giderildiği anlamına gelmez. Sağlıklı bağlantı, geçici kopuş, sorgu zaman aşımı,
IP değişimi, eski oturum, manuel kapatma ve IPv6 kopuş yolları taklit
komutlarla ayrıca sınandı:

```sh
python3 nss/tests/test_qmap.py
SESSION_SCRIPT="$PWD/nss/overlay/files/usr/sbin/mf297d-qmi-session" sh nss/tests/test-qmi-session.sh
```

İkinci test OpenWrt `jsonfilter` gerektirir ve gerçek modeme komut göndermez.
Yeni imajın bütün olarak derleme/açılış testi bu canlı dosya testinden ayrıdır.
