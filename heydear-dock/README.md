# HeyDEar Dock · Midnight Glass 1.0.1

Lapisan kaca untuk dock bawaan Plasma 6.8. Satu widget lokal menghias panel bawah yang sudah ada. Panjang, posisi, mode visibilitas, ketebalan, urutan pin dan pintasan tetap dikendalikan Plasma. Klik grid tetap ditangani HeyDEar Launcher bila sudah dipasang. Kickoff dan Icons-only Task Manager tetap menangani interaksi aslinya.

![Pratinjau pengaturan dock](docs/preview.png)

## Pembaruan dari 1.0.0

Pilih **Dock → Update** di HeyDEar Control Center untuk memperbarui nama widget. Paket lama dan konfigurasi panel dicadangkan terlebih dahulu. Jika paket telah disunting, pembaruan berhenti agar perubahan lokal tetap aman.

## Coba sebelum memasang

Jalankan dari Konsole sebagai pengguna desktop biasa.

```bash
cd ~/project/heydear/heydear-dock
./preview.sh
./install.sh --dry-run
```

Pratinjau hanya menampilkan pin aplikasi dari konfigurasi KDE yang tersimpan. Geser slider atau sorot ikon untuk mencoba tampilannya. Tutup jendela dengan Esc. Ukuran dan spasi ikon adalah perkiraan. Aplikasi berjalan, klik aplikasi dan blur compositor hanya tersedia pada dock aktif. Wallpaper gambar lokal dibaca untuk pratinjau saja. Bila gambar tidak tersedia, latar biru akan muncul.

`./install.sh` tanpa opsi dan `./install.sh --check` juga hanya memeriksa. Saat D-Bus tidak dapat diakses, skrip melaporkan inventaris dari disk. Pemasangan memerlukan satu panel bawah aktif berisi tepat satu Kickoff dan satu Icons-only Task Manager. Widget Panel Colorizer lain pada panel yang sama bisa berebut kendali atas latar, sehingga installer akan berhenti bila mendeteksinya.

## Pasang dan atur

Jika panel target sudah sesuai, keluar dari Edit Mode lalu jalankan

```bash
./install.sh --apply
./glass.sh
```

Installer membuat cadangan, memasang paket lokal `io.github.heyrm.dock`, lalu menambahkan satu widget tersembunyi di panel bawah. Saat dipanggil ulang, installer memeriksa widget yang ada dan melindungi berkas lokal yang telah diubah. Tidak ada restart, logout, proses polling, pemasangan dependensi, atau perubahan tema global. Dalam Edit Mode, huruf D menunjukkan widget dock dan tampilan native dipulihkan sementara.

Di editor, pilih **Simpan** untuk menerapkan perubahan ke dock. **Batal** dan Esc membuang perubahan. **Reset** mengembalikan nilai awal dalam editor dan perlu disimpan. Pengaturan lokal berada di `General/styleJson` pada widget dock. Pengaturan top bar dan launcher terpisah.

| Opsi | Nilai awal | Perilaku |
|---|---|---|
| Opasitas | 62% | Latar #111629, dari 0% hingga 100%. Ikon tetap terang |
| Radius | 16 px | Maksimum setengah tinggi panel atau 32 px |
| Blur | Aktif | Meminta area blur bersudut membulat bila didukung. Kekuatan mengikuti KWin |
| Aksen aktif | Toska #00D4D8 | Garis pendek di bawah aplikasi aktif |
| Pemisah | Aktif | Garis tipis di sebelah tombol aplikasi |
| Indikator jendela | Aktif | Titik untuk jendela terbuka, redup saat diminimalkan, oranye jika perlu perhatian. Nonaktifkan untuk memakai indikator KDE |

## Kembali ke dock semula

```bash
./uninstall.sh
```

Skrip membuat cadangan, melepaskan widget HeyDEar Dock dan menghapus paket pengguna bila isinya masih cocok dengan sumber. Tampilan kembali melalui pelepasan binding QML. Tidak perlu menyalin ulang konfigurasi desktop. Untuk cadangan tambahan, jalankan `./backup.sh`. Simpan direktori privat `${XDG_STATE_HOME:-$HOME/.local/state}/heydear/dock/` karena berisi pengaturan panel.

## Kompatibilitas dan pemecahan masalah

- Target CachyOS, KDE Plasma 6.8.x, Wayland, Qt 6, Kirigami, Plasma Components, Bash, Python 3, pacman, qdbus6 dan kpackagetool6. Editor dan pratinjau memerlukan PySide6. Modul QML opsional `org.kde.plasma.panelcolorizer` digunakan hanya untuk mask blur.
- Jika editor tidak terhubung, keluar dari Edit Mode lalu jalankan `./install.sh --check` dari Konsole pada sesi Plasma yang sama. Bila panel berubah saat editor terbuka, buka kembali editor.
- Jika blur terlihat kotak, matikan **Blur** di editor dan simpan. Efek paksa compositor bisa mengesampingkan permintaan panel. Tanpa modul blur, latar kaca dan indikator masih bisa bekerja.
- Jika indikator bertumpuk, nonaktifkan **Indikator jendela**. Mode beberapa baris otomatis memakai indikator bawaan KDE. Periksa log dengan `journalctl --user -b -u plasma-plasmashell.service | grep -i heyrm`.
- Integrasi memakai struktur internal Plasma 6.8. `main.qml` mencari GridLayout dan containment panel. `Backdrop.qml` memasang binding sementara pada frame dan panelMask. `Tasks.qml` membaca taskList, model jendela dan frame widgets/tasks. Jika frame tidak dikenali, tampilannya tetap milik Plasma. Tidak ada salinan model task maupun penangan klik tambahan untuk aplikasi.
- Skrip menggunakan PlasmaShell.evaluateScript untuk memeriksa panel dan menulis konfigurasi widget sendiri. Jika Plasma tidak mengonfirmasi pemasangan, cek dry-run sebelum mencoba lagi. Bila diperlukan, gunakan `./uninstall.sh`. Sebagai alternatif, lepaskan hanya widget **HeyDEar Dock** lewat Edit Mode.

[Pengujian dan langkah verifikasi](docs/testing.md) · GPL-3.0-or-later
