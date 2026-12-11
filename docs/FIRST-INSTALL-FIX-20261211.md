# İlk kurulum: yarım kalan NAND aşaması ve dnsmasq düzeltmesi

## Doğrulanan sorunlar

Bir B16 cihazda kurtarma kurulmuştu ve ENV zaten `mf297d_sysupgrade=fit-v1`
taşıyordu. Ancak UBI'de yalnız eski `kernel`, `ubi_rootfs`, radyo firmware'leri
ve `owrt_recovery` vardı. `owrt_kernel`, `owrt_rootfs`, `rootfs_data` oluşmamıştı.
NAND aşamasının SSH kaydı `ubiattach` sonrasında kesilmişti; kurucu `-1` SSH
çıkışını tamamlanma kanıtı olmadan kabul ediyordu. LuCI'nin kurtarmada açılması
normal NAND kurulumu gibi yorumlanabiliyordu. Force Flash bu aşamanın yerine geçmez.

Ayrı olarak [issue #4](https://github.com/ozgunokan/ZTE-MF297D-OpenWRT/issues/4)
ilk kurulum rootfs'inde dnsmasq kullanıcı/grubunun eksik olduğunu bildirdi.
Yayımlanan imaj okunarak bu eksiklik doğrulandı. Eski 20 Kasım NAND paketi de
yeni kurucunun FIT v1/sysupgrade özellikli paketiyle aynı dosya değildir.

## Değişiklikler

- SSH kopması başarı sayılmaz; aşamaya ait tam doğrulama mesajı gereklidir.
- NAND yazıcısı SSH oturumundan ayrı, tek çalıştırmalık kilitle başlar.
- Yazıcı kendi kendine reboot etmez. İstemci son logu ve çıkış kodunu kontrol
  ettikten sonra reboot gönderir.
- Başarı, normal NAND açılışı, FIT v1, kernel/rootfs/kurtarma hash'leri,
  korunan MTD'ler ve dnsmasq çalışması doğrulandıktan sonra bildirilir.
- `python3 stock/first_install.py status` kurtarma RAM'i ile normal NAND'ı ayırır.
- İlk kurulum rootfs'ine dnsmasq UID/GID 453 eklenir. Çakışan hesaplar reddedilir;
  mevcut root hesabı/parolası korunur.

B16'daki önceki kopuş tanı denemesinde tekrar üretilemedi. Aynı cihazda UBI
bağlama ve beş hacmin hash okuması geçti. Tamamlanmış silme adımı tekrarlanmadan,
aynı cihaza bağlı kayıt ve hash'lerle doğrulanan noktadan devam edildi. Genel
kurucunun rastgele yarım kalmış bir kurulumu otomatik tekrar denemesi eklenmedi.

## Testler

Profil/ABI, aktarım, kesilen SSH, servis hesabı, durum ayrımı ve FIT v1 ENV
üretimi için 28 test geçti. Aynı B16 cihazın kesilmiş NAND aşaması tamamlandı;
normal NAND açılışı, FIT v1, dnsmasq ve tüm kernel/rootfs/kurtarma hash'leri
doğrulandı. Ardından DivineWRT v5 normal, zorlamasız sysupgrade ile kuruldu:
hedef rootfs hash'i, iki CPU, FIT v1, dnsmasq, kurtarma ve fabrika bölümlerinin
korunması doğrulandı. Yeni ZIP ile stoktan sıfırdan tam tur tekrar edilmedi;
bu, önceden hazırlanmış aynı cihaza bağlı dosyalarla tamamlanan kurulumdur.

Yeni `MF297D-Ilk-Kurulum.zip` NAND rootfs'i değiştirilmiştir. Stok RAM EXE'si,
RAM çekirdeği ve kurtarma şablonu bu düzeltmede değiştirilmedi. Eski ZIP'i
üstüne kopyalamak yerine yeni klasöre çıkarın. Kesilmiş aşama kaydı varsa
ikinci NAND yazıcısını başlatmadan mevcut hacimler ve kayıtlar incelenmelidir.
