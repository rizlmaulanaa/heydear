# HeyDEar Control Center

HeyDEar dikembangkan menuju lingkungan desktop dengan satu tempat untuk mengatur setiap komponen. Saat ini HeyDEar berjalan di KDE Plasma 6 dan menyediakan pengaturan modular untuk [Top Bar](heydear-topbar/README.md), [Launcher](heydear-launcher/README.md) dan [Dock](heydear-dock/README.md). Setiap modul memiliki paket, pengaturan dan installer sendiri.

![HeyDEar dengan ketiga modul aktif di CachyOS](control-center/docs/heydear.png)

[English](README.md) · [Dependensi dan instalasi](README.md#installation)

## Instalasi

HeyDEar memerlukan panel KDE yang sudah ada. Ikuti [persyaratan panel](README.md#requirements) dan [langkah instalasi](README.md#installation) untuk CachyOS dengan Plasma 6.8.x dan Wayland. Keluar dari Edit Mode sebelum memasang modul.

## Peralihan dari HeyrmOS

Jika kamu menggunakan HeyrmOS, jalankan perintah berikut dari direktori proyek sebelum membuka HeyDEar.

```bash
python3 -B control-center/migrate.py --check
python3 -B control-center/migrate.py --apply
python3 -B control-center/menu.py install
```

Skrip memindahkan bahasa ke `~/.config/heydear.ini` dan preferensi serta cadangan ke `~/.local/state/heydear/`. Direktori XDG khusus tetap dihormati. Saat data lama ditemukan, skrip membuat salinan privat di `$XDG_STATE_HOME/heydear-data-<waktu>-<kode>/` dan tautan kompatibilitas. Jika berkas lama dan baru sudah ada secara terpisah, skrip berhenti sebelum menimpa salah satunya. Menjalankan ulang migrasi yang sudah selesai tidak mengubah apa pun.

Paket menggunakan direktori `heydear-topbar/`, `heydear-launcher/` dan `heydear-dock/`. ID KDE tetap `io.github.heyrm.*` agar panel, pin dan favorit tetap terhubung. Gunakan jalur HeyDEar untuk pintasan dan skrip lokal. Setelah tautan kompatibilitas dilepas, HeyDEar tetap berjalan dan pemeriksaan migrasi tidak membuat ulang tautan tersebut. Gunakan **Update** untuk paket lama yang terdeteksi lalu muat ulang Plasma satu kali saat siap. Tanpa muat ulang manual, Plasma memuat kode baru pada login berikutnya.

Lihat [hasil uji migrasi dan langkah pemulihan](control-center/docs/migration.md).

## Memilih modul

Control Center bisa dijalankan dengan satu modul saja. Untuk Launcher, salin `heydear`, folder `control-center/`, dan folder `heydear-launcher/` ke direktori yang sama. Pertahankan izin eksekusi skrip. Tambahkan `heydear-topbar/` atau `heydear-dock/` bila diperlukan. Launcher tetap membutuhkan panel bawah KDE dengan Kickoff dan Icons-only Task Manager.

Buka ulang Control Center setelah menambah atau memindahkan folder modul. **Refresh** memeriksa sesi Plasma. Folder yang tidak lengkap dilaporkan di Overview. Jika sumber sebuah modul hilang, kembalikan foldernya agar Control Center bisa mengelolanya lagi. Memindahkan sumber tidak mencopot widget yang sudah terpasang.

Lihat [arsitektur dan pengujian modul](control-center/docs/architecture.md).

## Membuka aplikasi

Cari **HeyDEar Control Center** di menu KDE. Untuk menjalankannya dari direktori proyek, gunakan `./heydear`. Aplikasi memakai Python 3 dan PySide6 QtWidgets, QtSvg, QtQuick dan QtQuickWidgets untuk editor terintegrasi. qdbus6 diperlukan untuk membaca sesi Plasma. Modul yang ada saat ini menargetkan Plasma 6.8.x pada CachyOS dengan Wayland. Lihat README masing-masing modul untuk dependensi tambahan.

Shortcut lokal mengarah ke folder proyek. Jika memindahkan folder, jalankan `python3 control-center/menu.py remove` dahulu dari lokasi lama lalu `python3 control-center/menu.py install` dari lokasi baru. Menghapus shortcut hanya melepas entri menu.

## Pengaturan dan pembaruan

Pilih **Top Bar → Settings** untuk mengatur kaca tiap bagian panel. Atur opasitas kalender dan baki sistem secara terpisah bila teks sulit dibaca. Klik kanan jam untuk mencoba tampilan secara langsung. Klik di luar editor atau tekan Esc untuk membatalkan. Pilih **Dock → Settings** untuk mengubah radius sudut, warna aksen dan indikator jendela.

[Pengaturan Dock](control-center/docs/settings-en.png) · [Pengaturan Top Bar](control-center/docs/settings-id.png)

Jika Top Bar dan Launcher aktif di layar yang sama, klik logo di panel atas atau tombol grid di dock untuk membuka menu yang sama. Shift+klik membuka Kickoff. Klik kanan aplikasi untuk [mengelola favorit dan pin](heydear-launcher/docs/context.png). Opsi pencopotan di menu ini berlaku untuk aplikasi yang dipilih. Periksa nama paket sebelum melanjutkan di Konsole.

Untuk memperbarui, jalankan `git pull --ff-only`, buka ulang Control Center dan pilih **Update** pada modul yang tersedia. Setelah semua pembaruan selesai, pilih **Overview → Reload Plasma…** atau **Ringkasan → Muat ulang Plasma…** satu kali. Tombol ini membutuhkan Konsole, koneksi ke Plasma dan setidaknya satu modul aktif. Setelah konfirmasi, pengaturan panel dicadangkan dan Plasma Shell dimulai ulang. Panel menghilang sebentar dan aplikasi tetap terbuka. Kamu juga bisa menunggu sampai login berikutnya.

## Menyalakan, mematikan dan memasang ulang

Overview mendeteksi paket lokal yang sebelumnya dipasang terpisah. Setiap kartu menampilkan sakelar **On / Off** bila penghubung widget siap. Gunakan Space saat sakelar mendapat fokus. Perubahan mengikuti konfirmasi Plasma. Jika **Saved configuration** muncul, nilai terakhir dari disk hanya bisa dilihat. Tutup Edit Mode, buka aplikasi dari menu KDE lalu klik **Refresh**.

| Modul | Hasil saat Off |
|---|---|
| Top Bar | Panel dan tray KDE muncul kembali. Tinggi panel mengikuti cadangan awal jika tersedia. |
| Launcher | Klik logo Top Bar atau grid di dock membuka Kickoff. |
| Dock | Tampilan panel dan indikator tugas kembali mengikuti KDE. |

**Off** mempertahankan paket dan pengaturan widget. Klik sakelar lagi untuk kembali ke tampilan HeyDEar.

1. Pilih modul di sidebar atau klik panah kanan pada kartunya di Overview. Di bagian **Manage module**, klik **Uninstall**, tinjau perubahan, lalu konfirmasi.
2. Sesudah selesai, pilih **Close**. Kartu modul sekarang menawarkan **Install**.
3. Klik **Install** untuk meninjau pemeriksaan. **Restore my previous appearance settings** muncul bila ada preferensi kaca Top Bar atau Dock yang disimpan saat mencopot lewat aplikasi. Kosongkan centang untuk memakai nilai awal.
4. Klik **Install** di dialog. Setelah selesai, pilih **Close**. Modul yang berhasil terhubung langsung dalam keadaan **On**.

Sumber pemasangan berada di folder proyek tiap modul. Biarkan folder tersebut di tempatnya. Preferensi kaca yang disimpan oleh Control Center ada di `${XDG_STATE_HOME:-$HOME/.local/state}/heydear/`. Installer tetap membuat cadangan sendiri. Tidak ada restart Plasma otomatis.

## Mengelola modul

Pilih modul di sisi kiri atau klik panah kanan pada kartunya. Tekan F5 untuk memperbarui status dan Alt+Kiri untuk kembali ke Overview.

| Modul | Pengaturan dan pratinjau |
|---|---|
| Top Bar | **Settings** membuka editor kaca langsung di Control Center. **Preview** tersedia tanpa tombol Simpan saat modul belum aktif. |
| Launcher | **Preview** membuka menu interaktif. Memilih aplikasi bisa menjalankannya. Modul ini belum memiliki editor tersendiri. |
| Dock | **Settings** menampilkan editor dan pratinjau pin KDE di halaman Dock. |

Pilih **Language → Bahasa Indonesia** di bagian bawah sidebar untuk mengganti bahasa. Pilihan ini juga berlaku untuk laporan **Periksa sistem** dan pengaturan modul. **Simpan** menerapkan pengaturan setelah pemeriksaan ulang. Jika konfigurasi berubah dari tempat lain, segarkan halaman sebelum mencoba lagi. **Batal** atau Alt+Kiri mengembalikan halaman detail tanpa menyimpan.

- **On** dalam sesi aktif berarti paket lokal ditemukan dan penghubung widget di panel yang sesuai melaporkan status terhubung. Ini tidak menguji hasil visual KWin.
- **Saved configuration** berarti D-Bus sesi tidak dapat dibaca. **Installed** menyatakan paket lokal tersedia. Buka dari menu dalam sesi Plasma dan tekan Refresh untuk mencoba lagi. Perubahan panel dan penyimpanan preferensi memerlukan koneksi sesi.
- **Check setup** menjalankan dry-run. **Back up** memakai skrip cadangan modul dan menampilkan lokasi berkas.
- **Install**, **Reconnect** dan **Update** menjalankan pemeriksaan sebelum menawarkan penerapan. Update membandingkan versi paket dengan sumber lokal. Ketiga modul mendukung Update dari versi yang dikenali dan belum dimodifikasi. Tidak ada restart otomatis. Plasma dapat memuat kode baru saat login berikutnya.
- **Uninstall** menampilkan tinjauan sebelum meneruskan permintaan ke skrip modul. Top Bar membaca cadangan awal untuk memulihkan panel. Launcher dan Dock melepas widget dari panel bawah dan mempertahankan paket yang telah diedit.

## Pemeriksaan

Jalankan `python3 -B control-center/check.py` untuk pemeriksaan Qt offscreen. Tambahkan `--capture` untuk memperbarui gambar Overview dan [detail Top Bar](control-center/docs/topbar.png). Screenshot mengambil versi dan nilai pengaturan aktual dari disk. Pemeriksaan navigasi, ukuran jendela, aturan status dan dry-run ketiga modul lulus. Entri menu lulus desktop-file-validate. Penerapan dan pelepasan melalui GUI pada sesi Wayland aktif belum diuji karena D-Bus tidak tersedia di lingkungan pengembangan.

Uji `python3 -B control-center/tests/cycle.py` memakai Node.js untuk meniru panel dan respons widget, serta KPackage asli pada direktori XDG sementara. Pengujian mencakup editor terintegrasi, pergantian bahasa, penyimpanan, dan penolakan perubahan saat konfigurasi sudah berubah. Ketiga modul lulus siklus tombol Off/On, uninstall saat Off, install kembali, pemulihan preferensi kaca dan pencopotan saat On. Uji ini tidak memeriksa tampilan compositor atau respons widget asli di Wayland.

Uji `python3 -B control-center/tests/modular.py` menjalankan Control Center kosong dan Launcher secara mandiri di direktori sementara. Uji ini mencakup pembatalan, perubahan sesi, cadangan gagal, dan folder yang tidak valid. Panggilan systemctl disimulasikan.

[Lisensi GPL-3.0](LICENSE)
