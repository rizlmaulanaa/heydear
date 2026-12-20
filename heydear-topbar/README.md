# HeyDEar Top Bar • Midnight Glass

Top bar untuk CachyOS, Plasma 6.8.x dan Wayland. Acuan visualnya bar kedua dalam gambar. Tiga pulau berada di satu panel atas. Jam menampilkan ikon, tanggal sesuai bahasa HeyDEar dan waktu 24 jam. Isikan string kosong pada `dateFormat` untuk tampilan jam saja seperti gambar.

**Status** — kode dan pengujian terisolasi selesai. Integrasi dalam sesi Wayland pengguna masih perlu diuji. [Hasil dan daftar uji](docs/TESTING.md).

## Versi 1.6.3

Pengaturan bahasa dibaca dari `heydear.ini` sejak 1.6.2. Integrasi NetSpeed kini mencari sumber data saat widget terhubung dan melepaskan binding lama sebelum beralih ke widget lain. Pengujian menggunakan daftar string yang sesuai dengan tipe `connectedSources` milik Plasma.

## Versi 1.6.1

Nama widget berubah menjadi **HeyDEar Midnight Glass**. ID dan preferensi tetap sama.

## Versi 1.6.0

Logo di kiri atas membuka menu HeyDEar Launcher 1.4.0 di bawah logo bila kedua modul aktif pada layar yang sama. Shift+klik membuka Kickoff. Perbarui kedua modul di Control Center dan muat ulang Plasma satu kali setelah keduanya selesai, atau masuk kembali nanti. Modul Dock tidak perlu diperbarui.

## Versi 1.5.0

Bahasa awal adalah Inggris. Pilih **Bahasa Indonesia** di Control Center untuk mengubah tanggal dan editor kaca. Klik kanan jam, ubah satu nilai, lalu klik area panel lain atau pindah jendela. Popup akan menutup dan nilai sebelumnya kembali. Pengaturan permanen tetap memerlukan **Save** atau **Simpan**. Editor yang sama tersedia di halaman Top Bar dalam Control Center.

## Versi 1.4.0 • Opasitas popup kalender dan tray

Di **Opasitas popup**, atur **Kalender** dan **Tray** secara terpisah. Keduanya mulai dari **88%** agar teks tetap terbaca di atas jendela terang. Ketiga pulau mempertahankan opasitas yang sudah disimpan. Blur kalender mengikuti sakelar **Jam**. Blur **Status and Notifications** mengikuti sakelar **Tray**. Pengaturan popup tray berlaku juga untuk volume, jaringan dan riwayat notifikasi di jendela yang sama. Banner notifikasi, tooltip, menu klik kanan serta popup aplikasi lain tetap dikelola oleh KDE. Tombol, navigasi dan isi popup tetap milik KDE.

Untuk memperbarui instalasi yang sudah aktif tanpa logout, jalankan dari Konsole setelah keluar dari Edit Mode.

```bash
cd ~/project/heydear/heydear-topbar
./update.sh --dry-run
./update.sh --apply
```

Perintah kedua membuat cadangan lalu memperbarui paket pengguna dengan pengaturan panel yang ada. Sesudah itu `reload.sh` meminta persetujuan. Ketik **ya** untuk memulai ulang Plasma Shell. Panel, desktop, tray dan dock menghilang sebentar. Aplikasi biasa tetap berjalan. Jika menolak, versi baru sudah terpasang dan dapat dimuat dengan `./reload.sh` nanti atau saat login berikutnya.

## Pengaturan kaca

**Klik kanan jam** untuk membuka pengaturan. Klik kiri tetap membuka kalender. Jika jam sedang mendapat fokus keyboard, gunakan Shift+F10.

Jika klik kanan malah membuka menu panel, jalankan `./glass.sh` dari direktori proyek. Editor ini memakai PySide6 dan hanya berjalan saat jendelanya dibuka. Tidak perlu menginstal paket ulang. Lihat [solusi menu panel](docs/RECOVERY.md#klik-kanan-jam-membuka-menu-panel).

![Popup kaca yang dirender dengan Qt offscreen](docs/pengaturan-kaca.png)

Geser opasitas ke kiri untuk latar yang lebih bening. Nonaktifkan **Samakan pulau** untuk mengatur workspace, jam, dan tray secara terpisah. Tombol **Simpan** menyimpan perubahan. **Batal**, Escape atau klik di luar mengembalikan tampilan sebelumnya. Lihat [pengaturan kaca](docs/CONFIG.md#tampilan-kaca) untuk detail.

## Jalankan

Gunakan Konsole sebagai pengguna desktop biasa, dari folder proyek ini. Tutup mode edit panel. Perintah tanpa argumen hanya memeriksa. Tidak perlu sudo.

```bash
cd ~/project/heydear/heydear-topbar
./install.sh --check
./install.sh --dry-run
```

Periksa panel target, tinggi, daftar widget dan ketersediaan D-Bus. Setelah menyetujui perubahan, jalankan perintah berikut di sesi Plasma aktif.

```bash
./install.sh --apply
```

Installer mencadangkan konfigurasi sebelum pemasangan, memasang paket lokal lewat KPackage, mengubah tinggi panel atas, dan menambahkan satu pengendali QML. Menjalankan ulang memperbarui konfigurasi widget yang sama. Tidak ada panel baru, layanan tambahan, restart Plasma, instalasi dependensi atau perubahan pintasan.

Kickoff, jam digital, tray dan spacer tetap memiliki ID asli. Logo membuka Kickoff atas jika HeyDEar Launcher tidak terhubung. Jam membuka kalender dari Digital Clock yang sama. Tampilan lama cuaca dan kecepatan jaringan disembunyikan di luar mode edit. Widget cuaca yang sudah diaktifkan di tray tetap bisa diakses. Bluetooth, clipboard, media dan manajemen daya tetap bisa dibuka lewat tray. Aplikasi tray yang baru dapat muncul sesuai status dari Plasma.

Panel atas selalu terlihat dan mencadangkan 42 piksel logis. Dibanding pengaturan awal 20 piksel, area kerja jendela maksimal berkurang 22 piksel di atas. Dock bawah, launcher yang ada, Dolphin, wallpaper, tema sistem, KWin dan layar login tidak ditulis oleh installer.

## Persyaratan

- Satu panel atas Plasma 6.8.x, horizontal, selebar layar, Always Visible, tidak floating. Satu Kickoff, System Tray dan Digital Clock. Spacer, cuaca dan Netspeed yang terdeteksi didukung. Installer menolak target ambigu atau widget asing agar tidak menutupinya.
- CachyOS dengan Python 3, pacman, qdbus6, kpackagetool6, plasma-workspace, plasma-desktop, KWin, Qt 6 Declarative, Kirigami, Qt SVG, Plasma NM dan plasma-pa. Diperlukan akses ke `org.kde.plasmashell` dan `org.kde.KWin` di bus sesi. Pemeriksaan dari disk tetap berfungsi tanpa bus.
- Helper popup memakai Qt6Quick, KF6WindowSystem dan libPlasma. Skrip `scripts/build-popup.sh` membangun modul dari `native/popupeffects.cpp` bila perlu, memakai g++, pkg-config, moc Qt 6 serta header pengembangan KConfig, KCoreAddons, Kirigami dan Plasma dari CachyOS.
- Panel Colorizer 8.3 opsional untuk mask blur. Compositor menentukan apakah blur benar-benar tampil. Jika modul hilang, latar transparan dan warna kaca tetap dipakai. Inter opsional. Fontconfig memilih pengganti. Logo lokal diambil dari `/usr/share/icons/cachyos.svg` bila tersedia.
- Tes pengembang memakai Node.js, Python dengan PySide6, qmllint Qt 6 dan diff. Pemulihan darurat membutuhkan pgrep.

## Konfigurasi dan pemulihan

- [Pengaturan dan API](docs/CONFIG.md) menjelaskan seluruh kunci dalam [config/midnight.json](config/midnight.json).
- [Pemulihan dan pemecahan masalah](docs/RECOVERY.md) mencakup cadangan manual, uninstall, kegagalan D-Bus dan mode darurat.
- [Pengujian](docs/TESTING.md) membedakan pengujian yang sudah dilakukan dari uji dalam sesi desktop.

```bash
./backup.sh
./restore.sh --dry-run
./restore.sh --apply
./uninstall.sh --apply
```

Pilih restore untuk mengembalikan tampilan awal dengan paket tetap tersedia, atau uninstall untuk turut menghapus paket yang masih identik dengan sumber. Cadangan dipertahankan. Versi 1.6.3 mengenali paket asli 1.0.0, 1.1.0, 1.2.0, 1.3.0, 1.4.0, 1.5.0, 1.6.0, 1.6.1 dan 1.6.2. Gunakan `./update.sh --apply` agar konfigurasi pengguna dipertahankan. Installer mencadangkan paket lama dan menolak menimpa hasil modifikasi lokal. Opasitas profil baru diterapkan melalui konfigurasi Plasma. Bila Plasma masih menyimpan kode QML lama, popup baru akan tersedia pada login berikutnya. Jumlah desktop mengikuti KDE dan tidak diubah oleh installer.

## Struktur

- `plasmoids/io.github.heyrm.midnight/` berisi paket Plasma, konfigurasi KConfig, ikon jam dan komponen QML.
- `scripts/topbar.py` menangani validasi, cadangan, pemasangan dan verifikasi. `scripts/plasma.js` dijalankan oleh Plasma pada bus sesi.
- `scripts/recovery.py` menangani pemulihan darurat terbatas pada panel atas.
- `presets/` berisi palet Panel Colorizer opsional. `tests/run.sh` menjalankan pengujian terisolasi.

Lisensi GPL-3.0-or-later. Preset alternatif menggunakan struktur Default dari Panel Colorizer karya Luis Bocanegra, GPL-3.0. Logo CachyOS dibaca dari sistem dan tidak didistribusikan ulang.
