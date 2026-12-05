# MF297D güç profili: 5 Aralık 2026 istemci karşılaştırması

Bu belge önceki 24 hedefli / TR karşılaştırmasını kaydeder. Sonraki kullanıcı
isteğiyle değişen PA / 30–26 proje varsayılanları için
[güncel hedef profillerine](RF2G-TARGET-PROFILES.md) bakın.

## 2,4 GHz: ölçüm var, tekrarlanabilir hız kazancı yok

Aynı konumda bırakılan Wi-Fi 6 telefonla yerel HTTP indirme testi yapıldı.
Her aşamada üç adet 10 saniyelik ölçüm alındı. Kanal 6 / HE20 / TR / 20 dBm
sabit tutuldu. NSS RPS her aşamada açık, hash bitmap 3 idi. Telefonun gerçekten
2,4 GHz istasyonu olduğu sunucuda doğrulandı; kablolu PC sonuçları kabul edilmedi.
İnternet, LTE ve VPN hızları bu tablodaki ölçüm değildir.

| Aşama | Üç indirme ölçümü (Mbps) | Medyan (Mbps) | Telefonun beacon RSSI medyanı |
| --- | --- | --- | --- |
| A1: +5 dB hedef profili açık | 124,30 / 137,19 / 161,05 | 137,19 | −19,5 dBm |
| B: stok hedef tablosu | 138,19 / 146,63 / 138,43 | 138,43 | −17,0 dBm |
| A2: hedef profili yeniden açık | 80,83 / 91,79 / 128,59 | 91,79 | −13,5 dBm |

Profil geçişlerinde normal yeniden başlatma yapıldı. B'de stok, A1/A2'de
değiştirilmiş board/cihaza özel kalibrasyon hash'leri doğrulandı. A1 daha uzun
çalışmış cihazda; B ve A2 açılıştan en az 180 saniye sonra ölçüldü. B ve A2'de
5 GHz DFS beklemesi sürüyordu. HTTP sunucusu, tarayıcı, telefon ve anlık kanal
koşulları da hızı etkiler; bu, yalnız RF vericisinin kapasite testi değildir.

RSSI, telefonun 802.11k beacon raporundaki `RCPI / 2 − 110` hesabıdır. Her
aşamadaki ilk rapor çıkarılıp kalan üç raporun medyanı kullanıldı; TSF değerleri
ilerliyordu. Bu değer HE veri paketlerinin gücü veya kalibre EIRP/EVM değildir.
A2'de B'ye göre beacon daha güçlü raporlandı, ancak A1 aynı sonucu tekrarlamadı.
A2 kanal gürültüsü −94, B −99 dBm raporlandı; koşullar tamamen sabit değildi.

**Sonuç:** bu konumda 2,4 GHz profiliyle tekrarlanabilir sinyal/hız artışı
kanıtlanmadı. Son seride hız daha düşüktü. Bu aşamadaki kaynaklarda `two_g=0`
varsayılanı korunmuştu; profil deneysel ve isteğe bağlıydı. +5 dB hedef değişikliği, fiziksel
olarak +5 dB çıkış veya daha yüksek hız garantisi değildir. Kullanıcının cihazında
isteği doğrultusunda profil açık bırakıldı; geri almak için `two_g=0`, commit ve
normal reboot gerekir. Uzun süreli kararlılık ve EVM ölçülmedi.

## Kanal kapsamı

Yama tek kanal numarasına bağlı değildir: doğrulanan bant hedef tablolarını
değiştirir. 2,4 GHz'te yalnız OFDM/HE alanı değişir, CCK ve CTL korunur. Bu,
bütün kanalların ve hız modlarının aynı gerçek güç artışını vereceği anlamına
gelmez. Ülke, kanal, bant genişliği, kalibrasyon ve firmware sınırları geçerlidir.

Canlı olarak kontrol edilen temsilî kanallar:

| Bant | Kanal | Genişlik | `iw` gücü | Firmware kanal gücü |
| --- | --- | --- | --- | --- |
| 2,4 GHz | 1, 6, 11, 13 | 20 MHz | 20 dBm | 40 yarım-dBm = 20 dBm |
| 5 GHz | 36 | 80 MHz | 23 dBm | 46 yarım-dBm = 23 dBm |
| 5 GHz | 116 | 80 MHz | 26 dBm | 52 yarım-dBm = 26 dBm |

Kanal 36'da 26 dBm isteği varken çıkış 23 dBm'e sınırlandı. 2,4 GHz desteklenen
1–13 kanallarının sürücü ilanı 20 dBm; diğer tüm kanallarda ayrı istemci/RF testi
yapılmadı. Devre dışı kanallar açılmadı, ülke TR olarak kaldı.

Test sonunda 2,4 GHz otomatik kanal / HE40 isteği geri getirildi. Çevredeki
ağlarla birlikte çalışma nedeniyle gerçek genişlik 20 MHz olabilir. 5 GHz kanal
116 / HE80 / 26 dBm ayarı geri getirildi; DFS radar beklemesi korunur. ART, NAND
ve ENV bu deneyde yazılmadı.
