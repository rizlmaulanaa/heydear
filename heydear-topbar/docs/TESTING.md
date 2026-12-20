# Status pengujian

Diuji pada 19 Desember 2026 di CachyOS. Plasma Workspace dan Desktop 6.8.4, KWin 6.8.4, Qt 6.12.1, libplasma 6.8.4, Frameworks 6.33 dan Panel Colorizer 8.3.0. Lingkungan proses menunjukkan KDE di Wayland. Konfigurasi layar tersimpan memuat 1920×1080 dan antara lain skala 1,1. Tidak ada pembacaan langsung layar aktif.

## Yang sudah diperiksa

Jalankan dari direktori proyek.

```bash
./install.sh --check
./install.sh --dry-run
./tests/run.sh
```

| Pengujian | Hasil |
|---|---|
| Penemuan panel dari dua berkas KConfig asli | Panel awal 20 px menjadi 48 px setelah pengguna mengaktifkan versi 1.0.0. Versi aktif 1.1.0 sudah 42 px. Dry-run 1.2.0 mempertahankan tinggi tersebut. Dock bawah tetap 42 px |
| Validitas paket dan QML | kpackagetool6 mengenali metadata. qmllint lulus. QQmlEngine dapat mengompilasi semua komponen |
| Render komponen terisolasi | Tiga elemen Glass dibuat di Qt offscreen, helper Panel Colorizer menghasilkan region. Tidak membuktikan blur oleh KWin |
| Geometri dan alignment | Lulus 864 kombinasi lebar, jumlah desktop, gaya, tray dan Netspeed. Pusat selalu setengah lebar. Pengujian mencakup lebar logis 1745 dan 1920 |
| Rentang workspace | Uji 0–3 tombol, perpindahan ke desktop 4, 5 dan 12 serta pengurangan jumlah desktop lulus. Input berupa indeks untuk uji logika |
| Upgrade 1.0.0 ke 1.1.0 | Paket asli disalin ke XDG sementara. Backup, upgrade, apply ulang dan penolakan menimpa modifikasi lokal lulus |
| Upgrade 1.1.0 ke 1.2.0 | Lulus pada salinan paket yang terpasang, termasuk backup, apply ulang dan penolakan modifikasi lokal |
| Popup kaca di Qt offscreen | QTest memeriksa klik kiri kalender, klik kanan, slider bersama dan terpisah, 0% dan 100%, preset, sakelar blur, Simpan, Batal, Escape, buka ulang dan Reset. Sinyal kalender diperiksa tanpa membuka kalender sesi nyata |
| Editor mandiri | QtTest menguji pembukaan jendela, preset 22%, Simpan, Batal, buka ulang dan Reset. Pengujian logika memeriksa opasitas bersama untuk versi lama. Kontrak JS memeriksa bahwa aksi kaca tidak mengubah panel lain. Penyimpanan melalui bus sesi pengguna belum diuji |
| Mask blur | Memeriksa titik di ketiga pulau dan sela, posisi vertikal, tinggi, penonaktifan sebagian, semua mati dan aktif kembali. Posisi ganda dari versi lama diperbaiki dengan memakai persegi isi lokal sebagai sumber mask |
| Preferensi kaca | Kontrak skrip mempertahankan pilihan saat apply ulang dan dapat memulihkan pengaturan dari snapshot. Persistensi setelah login perlu diverifikasi pada sesi pengguna |
| Jam Indonesia | Plasma Clock aktual menghasilkan singkatan hari dan bulan Indonesia serta HH:mm. Tidak menggunakan jam contoh |
| Pengembalian posisi | Binding untuk slot native dipasang lalu dilepas. Posisi uji kembali dari 1500 ke 500 |
| Daftar tray | Fungsi visibilitas diuji untuk kondisi dengan dan tanpa baterai. Perangkat lokal mempunyai BAT1. Tidak ada uji cabut daya |
| Kontrak Plasma JS | Node menjalankan skrip pada salinan inventaris panel dengan adaptor uji. Apply dua kali menghasilkan satu pengendali. Penolakan target bawah, perubahan inventaris dan restore diperiksa |
| Cadangan dan rollback | Dua snapshot berbeda, salinan byte, checksum rusak, konfigurasi tidak valid, serta pemulihan darurat pada salinan konfigurasi asli diuji. Hasil KConfig sama dengan awal termasuk dock |
| Instal dan hapus paket | Sukses di XDG_DATA_HOME sementara dengan pengecekan isi paket. Tidak memasang paket di profil desktop pengguna |

Saat pengembangan, pemanggilan desktopNames di backend Qt offscreen memicu crash dalam libtaskmanager karena tidak ada klien Wayland. Kode sekarang hanya memuat model pada plugin Wayland dan membaca nama setelah ada desktop. Tes offscreen lulus setelah perbaikan. Binding Qt juga memerlukan pelepasan eksplisit saat komponen dihancurkan. Tes regresi mencakup pengembalian posisi.

## Regresi sudut workspace

Pada Qt offscreen skala 110% dan opasitas 13%, paket 1.0.0 menghasilkan area blur mulai dari (24, 12) berukuran 158 × 26 pada pulau dengan lebar 170. Mask tersebut memotong sudut kanan dan bawah. Salinan paket 1.2.0 yang terpasang menghasilkan area (12, 6) berukuran 158 × 32 pada pulau dengan lebar 158. Tes memeriksa keempat sudut di luar area blur dan bagian tengah tiap tepi di dalamnya. Pemeriksaan cache dan pembatalan `reload.sh` diuji tanpa me-restart sesi.

## Integrasi dengan Launcher

Setelah membangun plugin Top Bar dan Launcher, jalankan `python3 -B control-center/tests/launcher_panels.py` dari akar proyek. Ulangi dengan `QT_SCALE_FACTOR=1.1`. Pengujian Qt offscreen memakai dua mesin QML dan jendela panel terpisah. Tes memeriksa posisi popup, pencarian, All apps, pergantian tombol, Shift+klik, Enter, Esc, serta akses Kickoff saat Launcher tidak aktif.

## Belum terverifikasi di desktop aktif

Akses D-Bus sesi ditolak oleh sandbox dan bus privat tidak dapat membuat soket. Tidak ada restart shell atau perubahan panel aktif. Uji integrasi berikut memerlukan persetujuan pengguna dan sesi Plasma nyata. Semua kotak masih terbuka.

- [ ] Jalankan apply dari Konsole. Pastikan konfirmasi QML dan verifikasi inventaris muncul. Periksa tiga pulau, tepi 12 px, atas 6 px, tinggi 32 dalam panel 42, transparansi sela dan blur.
- [ ] Ukur pusat jam terhadap layar, lalu perluas jumlah ikon kanan. Coba skala pecahan dan perubahan resolusi. Periksa fallback pada lebar sempit.
- [ ] Klik logo dan grid dock bergantian. Periksa posisi menu HeyDEar, akses Kickoff dengan Shift+klik atau saat Launcher nonaktif, dan pintasan Meta. Pastikan hanya satu menu terbuka.
- [ ] Klik workspace, gunakan scroll dan pintasan lama. Periksa warna aktif, tambah lalu kurangi desktop dari System Settings. Uji navigasi keyboard dari fokus panel.
- [ ] Buka kalender, pindah bulan, tutup dengan Escape. Periksa pergantian menit, zona waktu dan tanggal Indonesia.
- [ ] Klik volume, mute, gulir dan buka menu klik kanan. Periksa popup jaringan, ikon koneksi terputus saat tersedia dan riwayat notifikasi.
- [ ] Buka tray tersembunyi. Uji aplikasi tray, clipboard, Bluetooth, kontrol media, profil daya dan status pengisian. Uji konfigurasi tanpa baterai pada perangkat yang sesuai.
- [ ] Klik kanan jam, atur tiap pulau secara terpisah dan simpan. Periksa opasitas, mask blur aktual KWin dan persistensi setelah login. Uji Reset lalu Simpan. Periksa tidak ada duplikasi panel dan indikator. Coba Netspeed opsional.
- [ ] Maksimalkan jendela. Pastikan batas atas mengikuti panel. Coba fullscreen dan keluar. Cek posisi, ukuran, pinned apps serta perilaku dock bawah.
- [ ] Setelah pekerjaan disimpan, uji logout/login. Uji restart Plasma hanya dengan persetujuan terpisah karena panel, desktop dan tray akan hilang sementara. Instalasi tidak memerlukannya.
- [ ] Uji restore atau uninstall di sesi nyata. Cocokkan tampilan, daftar widget, pengaturan tray dan tinggi panel awal.

## Versi 1.3.0 • 19 Desember 2026

`tests/check_popups.py` membuat tiga PlasmaCore.AppletPopup sungguhan dengan PlasmoidHeading di Qt offscreen. Konten uji memakai tombol, bukan sesi kalender atau tray desktop aktif. Pada 100% dan 110%, dua popup target mengikuti opasitas terpisah 22% dan 78% lalu 13% bersama. Tes mengukur alfa piksel latar dan header, empat sudut mask blur, klik kontrol, perubahan ukuran, buka ulang, pemulihan margin dan bingkai asli. Popup ketiga tetap memakai tema asli. Uji KPackage dengan salinan instalasi 1.2.0 pada direktori XDG sementara memeriksa cadangan, pembaruan ke 1.3.0 dan penerapan ulang. Penolakan restart juga diuji. Plasma Shell aktif tidak direstart dari lingkungan pengembangan.

## Versi 1.4.0 • 19 Desember 2026

Uji Qt offscreen pada skala 100% dan 110% lulus. Profil lama dengan tiga pulau 13% menghasilkan dua popup 88%. Pengujian juga mencakup kalender 72% dan tray 95%, perubahan slider, preset, Simpan, Batal, Reset, buka ulang, klik kontrol dan sudut mask blur. Dengan warna latar hasil render yang dikomposisikan di atas putih dalam sRGB, rasio kontras perkiraan untuk teks `#F1F5FF` naik dari 1,20∶1 (13%) menjadi 11,64∶1 (88%). Ini perkiraan untuk warna teks utama. Warna teks bawaan Plasma dan hasil compositor KWin bisa berbeda.

Pembaruan salinan paket 1.3.0 ke 1.4.0, pemeriksaan cadangan dan penerapan ulang lulus dalam direktori XDG sementara. Dry-run mendeteksi kedua panel dari disk. Akses D-Bus ke sesi aktif dibatasi sehingga pembaruan dan uji visual Wayland pada desktop aktif belum dilakukan.

Verifikasi di Wayland sesudah pembaruan dengan membuka kalender, daftar tray, jaringan dan riwayat notifikasi. Coba navigasi bulan dan pin kalender. Cek latar di atas wallpaper serta jendela terang. Di `glass.sh`, ubah **Opasitas popup → Tray** lalu periksa bahwa hanya popup tray yang berubah. Ulangi dengan **Kalender**. Periksa bahwa pulau tetap bening. Pastikan tidak ada kotak blur di luar sudut dan dock maupun launcher tetap berfungsi.
