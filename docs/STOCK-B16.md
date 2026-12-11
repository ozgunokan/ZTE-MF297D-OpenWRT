# MF297D Turkcell B16 RAM yükleyici profili

11 Aralık 2026 tarihinde stok `CR_TKCTURMF297DV1.0.0B16` cihazdan
Telnet üzerinden yalnız bilgi okundu. Model `MF297D`, mimari `armv7l`,
çekirdek `4.4.60` olarak doğrulandı.

`bootconfig.ko` SHA256 değeri B18 ile birebir aynı:

```
a6b9a54ab0516636f789e18bb90bdaf4b7a70944172239271013283774f7c72b
```

RAM geçişindeki dokuz çekirdek sembolünün adresleri ve NSS/watchdog/USB
device-tree register alanları mevcut B18 profiliyle aynı. Yeni sürüm,
`MF297D-Turkey-B16-4.4.60` profilini seçer; mevcut ARM32 geçiş modülleri,
kernel, DTB ve initramfs değiştirilmedi. Bilinmeyen sürüm, farklı kernel,
model, modül özeti, sembol adresi veya donanım kimliği hâlâ reddedilir.

Yeni paket formatı `MF297D-STOCK-RAM-2`, desteklenen firmware listesini
manifestte açıkça taşır. Eski `MF297D-B18-STOCK-RAM-1` paketi B18'e özgü
kalmaya devam eder. Bu nedenle yalnız EXE'yi eski klasöre kopyalamayın.

Yeni Windows EXE'sinin gerçek B16 cihazdaki `--check` sonucu başarılıdır.
Paket SHA256 doğrulaması ve Windows dinleyici açma kontrolü de geçti.
B16/B18 profili, bilinmeyen sürümler ve ABI/hardware hata yolları ile
mevcut aktarım regresyonlarında 15 test geçti.

İlk profil kontrolünde yalnız `--check` canlı test edildi. Sonrasında aynı B16
cihazdaki yarım kalmış NAND aşaması tamamlandı; normal açılış, FIT v1 ve
DivineWRT v5 sysupgrade doğrulandı. [NAND aşaması düzeltmesi ve kapsamı](FIRST-INSTALL-FIX-20261211.md).
Yeni ZIP ile stoktan RAM geçişinden başlayarak tam tur yeniden yapılmadı;
`--check` sonucu tek başına bu aşamaların geçtiği anlamına gelmez.

```powershell
.\MF297D-Stok-RAM.exe --check
```

Yeni ZIP'i ayrı klasöre çıkarın; dosyaları eski paketle karıştırmayın.
Tam paket ve kullanım açıklamaları aynı ilk kurulum Release'inde bulunur.
