# Pemulihan dan pemecahan masalah

## Cadangan

`./backup.sh` menyimpan dua berkas konfigurasi asli dan `snapshot.json` dalam `${XDG_STATE_HOME:-$HOME/.local/state}/heydear/topbar/backups/<timestamp>/`. JSON memuat inventaris, hash SHA-256 dan data sesi bila tersedia. Cadangan memuat pengaturan privat pengguna. Simpan lokal. Installer otomatis mencadangkan sebelum apply. Lokasi cadangan pertama disimpan di `baseline` agar apply ulang tidak kehilangan pengaturan awal.

## Pemulihan normal

Jalankan di Konsole dalam sesi pengguna yang sama.

```bash
./restore.sh --dry-run
./restore.sh --apply
```

Untuk memilih cadangan, gunakan `./restore.sh --from "/path/ke/folder-backup" --apply`. Snapshot sesi saat HeyDEar aktif dapat memulihkan profil sebelumnya. Untuk kembali ke panel asli, pilih snapshot sebelum pemasangan. Skrip memeriksa hash dan ID panel. Restore normal menonaktifkan kontrol, mengembalikan visibilitas tray, melepas widget HeyDEar dan mengembalikan tinggi panel. Pengaturan lain yang telah diubah pengguna tetap ada. Untuk menghapus paket juga, gunakan `./uninstall.sh --apply`. Hindari menghapus applet langsung dari mode edit sebelum memulihkan pengaturan tray.

## Sudut belakang workspace terlihat kotak

Kode lama dapat menghitung posisi pulau dua kali saat menyusun area blur. Akibatnya area itu terpotong lurus di sisi kanan dan bawah. Perbaikan dalam 1.2.0 memakai koordinat lokal dari isi pulau, lalu menerapkan posisi pulau sekali saja. Bila paket sudah diperbarui tetapi sesi masih memakai kode lama, jalankan dari Konsole di direktori proyek.

```bash
./reload.sh --check
./reload.sh
```

Perintah pertama hanya membaca versi dan cache. Perintah kedua meminta konfirmasi dengan mengetik **ya**. Setelah konfirmasi, skrip mencadangkan konfigurasi dan memulai ulang layanan Plasma Shell pengguna. Desktop, dock, panel dan tray akan menghilang sebentar. Aplikasi biasa tetap berjalan. Tidak ada pemasangan ulang, penghapusan cache atau penulisan pengaturan kaca. Skrip memeriksa kembali keberadaan widget dan penanda mask pada cache Qt. Periksa hasil visualnya di sudut kanan bawah workspace. Jika lebih nyaman, logout dan login kembali setelah menyimpan pekerjaan juga memuat kode baru.

## Klik kanan jam membuka menu panel

Saat paket diperbarui, Plasma dapat tetap memakai kode QML yang lama. Jika klik kanan membuka “Add or Manage Widgets” atau “Show Panel Configuration”, buka editor dari Konsole di sesi desktop yang sama.

```bash
cd ~/project/heydear/heydear-topbar
./glass.sh
```

Editor memakai PySide6 dan membaca pengaturan dari widget aktif. Pengaturan baru dikirim lewat D-Bus saat menekan **Simpan**. Pada sesi yang masih memakai kode lama, biarkan **Samakan pulau** aktif agar opasitas dan blur bersama berlaku langsung. Pilihan terpisah memerlukan kode QML baru. Editor membuat cadangan sebelum menyimpan. Menutup jendela atau menekan **Batal** tidak menulis pengaturan.

Untuk memeriksa versi dan petunjuk dari cache Qt, jalankan `./glass.sh --check`. Penanda ini tidak dapat memastikan isi memori Plasma. Setelah menyimpan pekerjaan, logout lalu login kembali untuk memuat kode panel terbaru. Coba klik kanan jam atau Shift+F10 saat jam mendapat fokus. Tidak perlu menghapus cache, memasang ulang, atau membuat panel baru.

## Jika terjadi masalah

| Gejala | Tindakan |
|---|---|
| D-Bus AccessDenied, Operation not permitted | Jalankan dari Konsole desktop lokal, tanpa sudo. Pastikan `qdbus6 org.kde.plasmashell /PlasmaShell` dapat diakses. Jangan menimpa file aktif |
| Target ambigu atau item asing | Lihat `./install.sh --check`. Installer menolak beberapa panel atas atau susunan tak dikenal |
| Bar lama muncul di mode edit | Normal. Keluar dari mode edit. Cek panel penuh, tidak floating, dan cukup lebar |
| Paket berbeda | Installer tidak menimpa sumber lokal yang berubah. Simpan perubahan itu dan cocokkan dengan versi proyek |
| Background tidak blur | Periksa modul Panel Colorizer dan efek KWin. Klik kanan jam dan periksa sakelar Blur pada tiap pulau. Pilih Reset lalu Simpan untuk kembali ke profil JSON |
| Tidak ada konfirmasi QML | Cek log di bawah. Installer mencoba rollback. Bila gagal gunakan recovery darurat |
| Jam atau logo tidak membuka popup | Periksa bahwa Digital Clock dan Kickoff asli masih ada. Uji saat mode edit sudah ditutup |
| Beberapa indikator hilang | Buka panah tray, periksa plugin aktif dan `visibleTray`. Tidak ada ikon baterai permanen tanpa baterai sistem |

```bash
journalctl --user -b -u plasma-plasmashell.service --no-pager | grep -Ei 'midnight|heyrm|qml|panelcolorizer' | tail -80
```

## Darurat saat integrasi QML tidak dapat dimuat

Simpan pekerjaan, logout dari sesi Plasma dan masuk ke TTY lokal sebagai pengguna yang sama. Ini prosedur manual untuk kondisi gagal. Skrip tidak menghentikan atau me-restart Plasma. Pemulihan offline hanya boleh dilakukan saat sesi grafis sudah berhenti.

```bash
cd ~/project/heydear/heydear-topbar
./restore.sh --offline
./restore.sh --offline --apply
```

Gunakan `--from` bila ingin menunjuk cadangan awal secara eksplisit. Mekanisme ini memeriksa TTY, proses plasmashell, hash cadangan, ID panel dan ID tray. Cadangan baru dibuat sebelum penulisan. Pada struktur Plasma 6.8 yang diperiksa, hanya grup HeyDEar, referensinya dalam urutan widget, lima nilai tampilan tray dan tinggi panel atas yang dipulihkan. Penggantian file bersifat atomik per file, bukan satu transaksi lintas dua file. Login kembali setelah sukses. Paket lokal tetap tersedia dan dapat dihapus dengan uninstall.
